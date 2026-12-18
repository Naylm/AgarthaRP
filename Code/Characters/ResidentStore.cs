using System;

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
			if ( entry?.IsValidCopy( i ) != true )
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

	public static bool ValidName( string name ) => Resident.ValidName( name );
}
