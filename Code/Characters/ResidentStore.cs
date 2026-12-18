using System;

public sealed record AccountEntry( DateTime At, string Reason, int CashChange, int BankChange );

public sealed record Resident( Guid Id, string First, string Last, string Outfit, string JobId, int Cash, DateTime Registered )
{
	public int Bank { get; init; }
	public bool Parcel { get; init; }
	public bool ToCafe { get; init; }
	public AccountEntry[] History { get; init; } = [];
	public DoorDeed[] Doors { get; init; } = [];

	public Resident Record( string reason, int cash, int bank ) => this with
	{
		Cash = checked(Cash + cash), Bank = checked(Bank + bank),
		History = History.TakeLast( 99 ).Append( new AccountEntry( DateTime.UtcNow, reason, cash, bank ) ).ToArray()
	};
}
public sealed record ResidentAccount( int Schema, long Revision, Guid Active, Resident[] People )
{
	[System.Text.Json.Serialization.JsonIgnore]
	public Resident Current => People.FirstOrDefault( p => p.Id == Active );
	public static ResidentAccount Empty => new( 1, 0, Guid.Empty, [] );

	public ResidentAccount Update( Resident person ) => this with
	{
		People = People.Select( existing => existing.Id == person.Id ? person : existing ).ToArray()
	};
}

public static class ResidentStore
{
	public const string Folder = "darkrp-residents";
	private static string PathFor( ulong account, int copy ) => $"{Folder}/{account}.{copy}.json";

	public static ResidentAccount Load( ulong account )
	{
		if ( account == 0 ) return ResidentAccount.Empty;
		ResidentAccount best = null;
		bool exists = false;
		for ( int i = 0; i < 2; i++ )
		{
			var path = PathFor( account, i );
			if ( !FileSystem.Data.FileExists( path ) ) continue;
			exists = true;
			ResidentAccount entry;
			try { entry = FileSystem.Data.ReadJson<ResidentAccount>( path ); }
			catch ( Exception error )
			{
				Log.Warning( $"Registre RP · copie illisible {i} · {error.Message}" );
				continue;
			}
			if ( entry?.Schema > 1 ) throw new InvalidOperationException( "Version du registre plus récente que le serveur." );
			if ( entry?.Schema != 1 || entry.Revision <= 0 || entry.Revision % 2 != i || entry.People is not { Length: > 0 and <= 6 }
				|| entry.People.Any( p => p is null || p.Id == Guid.Empty || p.Cash < 0 || p.Bank < 0 || p.History is null || !DoorDeed.ValidList( p.Doors ) || !ValidName( p.First ) || !ValidName( p.Last ) )
				|| entry.People.Select( p => p.Id ).Distinct().Count() != entry.People.Length || entry.Current is null )
			{
				Log.Warning( $"Registre RP · copie {i} invalide." );
				continue;
			}
			if ( best is null || entry.Revision > best.Revision ) best = entry;
		}
		if ( best is null && exists ) throw new InvalidOperationException( "Aucune copie exploitable du registre." );
		return best ?? ResidentAccount.Empty;
	}

	public static ResidentAccount Commit( ulong account, ResidentAccount next )
	{
		var saved = next with { Revision = checked(next.Revision + 1) };
		if ( account != 0 )
		{
			if ( Load( account ).Revision != next.Revision )
				throw new InvalidOperationException( "Le registre a changé depuis sa lecture." );
			FileSystem.Data.CreateDirectory( Folder );
			var path = PathFor( account, (int)(saved.Revision % 2) );
			FileSystem.Data.WriteJson( path, saved );
			if ( FileSystem.Data.ReadJson<ResidentAccount>( path )?.Revision != saved.Revision )
				throw new InvalidOperationException( "Impossible de confirmer la sauvegarde du registre." );
		}
		return saved;
	}

	public static bool ValidName( string name ) => name is { Length: >= 2 and <= 24 }
		&& char.IsLetter( name[0] ) && char.IsLetter( name[^1] )
		&& name.All( c => char.IsLetter( c ) || c is ' ' or '-' or '\'' or '’' )
		&& !name.Zip( name.Skip( 1 ), (a,b) => !char.IsLetter( a ) && !char.IsLetter( b ) ).Any( repeat => repeat );
}
