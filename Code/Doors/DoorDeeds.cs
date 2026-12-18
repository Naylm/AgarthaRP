using System;

/// <summary>Titre de propriété d’une porte, enregistré dans la fiche du personnage.</summary>
public sealed record DoorDeed( string Key, int Price, DateTime At )
{
	public static bool ValidList( DoorDeed[] deeds ) => deeds is not null
		&& deeds.All( d => d is not null && !string.IsNullOrWhiteSpace( d.Key ) && d.Key.Length <= 64 && d.Price >= 0 )
		&& deeds.Select( d => d.Key ).Distinct().Count() == deeds.Length;
}

/// <summary>Propriétaire connu d’une porte, connecté ou non.</summary>
public sealed record DoorTitle( ulong Account, Guid Resident, string OwnerName, DoorDeed Deed );

/// <summary>
/// Index des propriétés, côté hôte. La source de vérité reste la fiche du personnage :
/// l’achat débite les espèces et ajoute le titre dans la même écriture du registre.
/// Cet index est reconstruit à partir des fiches au premier usage, puis tenu à jour après chaque écriture.
/// </summary>
public static class DoorDeeds
{
	private static Dictionary<string, DoorTitle> titles;

	/// <summary>Faux si une fiche n’a pas pu être lue : les achats sont alors suspendus pour éviter une double vente.</summary>
	public static bool Available { get; private set; }

	public static void Reset() => titles = null;

	public static DoorTitle Find( string key )
	{
		Ensure();
		return key is not null && titles.TryGetValue( key, out var title ) ? title : null;
	}

	public static void Set( ulong account, Resident person )
	{
		Ensure();
		foreach ( var key in titles.Where( t => t.Value.Resident == person.Id ).Select( t => t.Key ).ToArray() )
			titles.Remove( key );
		foreach ( var deed in person.Doors )
			titles[deed.Key] = new DoorTitle( account, person.Id, $"{person.First} {person.Last}", deed );
	}

	private static void Ensure()
	{
		if ( titles is not null ) return;
		titles = new( StringComparer.Ordinal );
		Available = true;
		if ( !FileSystem.Data.DirectoryExists( ResidentStore.Folder ) ) return;

		var accounts = FileSystem.Data.FindFile( ResidentStore.Folder, "*.json" )
			.Select( name => name.Split( '.' )[0] )
			.Select( prefix => ulong.TryParse( prefix, out var id ) ? id : 0 )
			.Where( id => id != 0 )
			.Distinct();
		foreach ( var account in accounts )
		{
			ResidentAccount saved;
			try { saved = ResidentStore.Load( account ); }
			catch ( Exception error )
			{
				Available = false;
				Log.Warning( $"Portes RP · registre {account} illisible, achats suspendus · {error.Message}" );
				continue;
			}
			foreach ( var person in saved.People )
			foreach ( var deed in person.Doors )
			{
				if ( titles.TryGetValue( deed.Key, out var other ) )
				{
					Log.Warning( $"Portes RP · porte {deed.Key} revendiquée deux fois, le titre le plus ancien est conservé." );
					if ( other.Deed.At <= deed.At ) continue;
				}
				titles[deed.Key] = new DoorTitle( account, person.Id, $"{person.First} {person.Last}", deed );
			}
		}
	}
}
