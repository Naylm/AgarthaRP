public sealed partial class PlayerGear
{
	public bool HasKey( string deedKey ) => deedKey is not null && ItemIds.Contains( DoorKeys.ItemId( deedKey ) );
	public bool HasFreeSlot => ItemIds.Count < Capacity;

	/// <summary>Côté hôte : met dans l’inventaire une clé par porte du personnage actif, et retire les autres.</summary>
	public void SyncDoorKeys()
	{
		if ( !Networking.IsHost ) return;
		var wanted = Components.Get<ResidentRegistry>()?.ActiveResident?.Doors
			.Select( deed => DoorKeys.ItemId( deed.Key ) ).ToArray() ?? [];
		foreach ( var id in ItemIds.Where( DoorKeys.IsKey ).Except( wanted ).ToArray() )
		{
			ItemIds.Remove( id );
			if ( EquippedItemId == id ) EquippedItemId = null;
		}
		foreach ( var id in wanted.Where( id => !ItemIds.Contains( id ) ) )
		{
			if ( !HasFreeSlot )
			{
				Log.Warning( $"Portes RP · inventaire plein, clé {id} non distribuée." );
				continue;
			}
			ItemIds.Add( id );
		}
	}
}
