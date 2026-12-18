using System;

public sealed record AccountEntry( DateTime At, string Reason, int CashChange, int BankChange );

public sealed record Resident( Guid Id, string First, string Last, string Outfit, string JobId, int Cash, DateTime Registered )
{
	public int Bank { get; init; }
	public bool Parcel { get; init; }
	public bool ToCafe { get; init; }
	public AccountEntry[] History { get; init; } = [];

	public const int HistoryLimit = 100;

	/// <summary>Renvoie une copie avec le mouvement appliqué ; l'original n'est jamais modifié.</summary>
	public Resident Record( string reason, int cash, int bank ) => this with
	{
		Cash = checked(Cash + cash), Bank = checked(Bank + bank),
		History = History.TakeLast( HistoryLimit - 1 ).Append( new AccountEntry( DateTime.UtcNow, reason, cash, bank ) ).ToArray()
	};

	public bool IsValid => Id != Guid.Empty && Cash is >= 0 and <= Money.MaximumBalance && Bank is >= 0 and <= Money.MaximumBalance
		&& History is not null && ValidName( First ) && ValidName( Last );

	public static bool ValidName( string name ) => name is { Length: >= 2 and <= 24 }
		&& char.IsLetter( name[0] ) && char.IsLetter( name[^1] )
		&& name.All( c => char.IsLetter( c ) || c is ' ' or '-' or '\'' or '’' )
		&& !name.Zip( name.Skip( 1 ), (a,b) => !char.IsLetter( a ) && !char.IsLetter( b ) ).Any( repeat => repeat );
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

	public const int MaximumPeople = 6;

	/// <summary>Contrôle une copie lue sur disque. Les révisions paires vont dans la copie 0, les impaires dans la copie 1.</summary>
	public bool IsValidCopy( int copy ) => Schema == 1 && Revision > 0 && Revision % 2 == copy
		&& People is { Length: > 0 and <= MaximumPeople } && People.All( p => p?.IsValid == true )
		&& People.Select( p => p.Id ).Distinct().Count() == People.Length && Current is not null;
}
