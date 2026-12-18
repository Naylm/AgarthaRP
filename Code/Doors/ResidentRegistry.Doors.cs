using System;

public sealed partial class ResidentRegistry
{
	public ulong AccountId => steam;
	public Resident ActiveResident => Networking.IsHost ? account?.Current : null;

	/// <summary>Achète la porte pour le personnage actif. Le débit et le titre sont écrits dans la même révision du registre.</summary>
	public string BuyDoor( RpDoor door )
	{
		if ( !Networking.IsHost || account is null || !door.IsValid() ) return "Achat indisponible.";
		if ( door.Kind != RpDoor.DoorKind.Achetable ) return "Cette porte est publique.";
		if ( !door.HasValidKey ) return "Cette porte est mal configurée (clé de titre trop longue).";
		if ( steam == 0 || account.Current is not { } current ) return "Crée d’abord un personnage au guichet de l’état civil.";
		if ( !DoorDeeds.Available ) return "Le cadastre est indisponible. Préviens un administrateur.";
		if ( door.IsOwned || DoorDeeds.Find( door.Key ) is not null ) return "Cette porte appartient déjà à quelqu’un.";
		var limit = RpSettings.Current.DoorsPerResident;
		if ( current.Doors.Length >= limit ) return $"Ce personnage possède déjà {limit} porte(s).";
		var gear = Components.Get<PlayerGear>();
		if ( gear?.HasFreeSlot != true ) return "Libère une case de l’inventaire pour recevoir la clé.";
		var price = Math.Max( 0, door.Price );
		if ( current.Cash < price ) return $"Il te faut {price} cr en espèces.";

		var updated = current.Record( $"Achat · {door.Label}", -price, 0 ) with
		{
			Doors = current.Doors.Append( new DoorDeed( door.Key, price, DateTime.UtcNow ) ).ToArray()
		};
		if ( !Save( account.Update( updated ) ) ) return "Achat impossible à enregistrer. Ton argent n’a pas bougé.";
		Job.RefreshCash( updated.Cash );
		DoorDeeds.Set( steam, updated );
		door.ApplyTitle( DoorDeeds.Find( door.Key ) );
		gear.SyncDoorKeys();
		return $"Clé de {door.Label} reçue · -{price} cr. R devant la porte pour déverrouiller.";
	}

	/// <summary>Revend la porte. Le remboursement et la suppression du titre sont écrits ensemble.</summary>
	public string SellDoor( RpDoor door )
	{
		if ( !Networking.IsHost || account is null || !door.IsValid() ) return "Revente indisponible.";
		if ( account.Current is not { } current || !door.IsHeldBy( this )
			|| current.Doors.FirstOrDefault( d => d.Key == door.Key ) is not { } deed )
			return "Seul le personnage propriétaire peut revendre cette porte.";
		var refund = door.ResalePrice( deed.Price );
		if ( refund > int.MaxValue - current.Cash ) return "Revente impossible : solde d’espèces trop élevé.";

		var updated = current.Record( $"Revente · {door.Label}", refund, 0 ) with
		{
			Doors = current.Doors.Where( d => d.Key != door.Key ).ToArray()
		};
		if ( !Save( account.Update( updated ) ) ) return "Revente impossible à enregistrer. La porte reste à toi.";
		Job.RefreshCash( updated.Cash );
		DoorDeeds.Set( steam, updated );
		door.ApplyTitle( null );
		Components.Get<PlayerGear>()?.SyncDoorKeys();
		return $"{door.Label} revendue · +{refund} cr.";
	}
}
