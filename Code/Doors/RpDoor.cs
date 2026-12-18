using System;

/// <summary>
/// Porte de roleplay. Le GameObject porteur sert de charnière : son modèle et son collider
/// sont placés en enfant, décalés pour que la rotation se fasse autour du bord de la porte.
/// Règles inspirées de DarkRP 2 (MIT), voir NOTICE-DarkRP.md.
/// </summary>
public sealed class RpDoor : Component
{
	public enum DoorKind
	{
		Publique,
		Achetable
	}

	[Property] public DoorKind Kind { get; set; } = DoorKind.Achetable;
	[Property] public string DoorName { get; set; }
	/// <summary>Clé stable du titre de propriété. Vide : l’identifiant du GameObject dans la scène.</summary>
	[Property] public string DeedKey { get; set; }
	[Property, Range( 0, 100000 )] public int Price { get; set; } = 500;
	[Property, Range( -180, 180 )] public float OpenAngle { get; set; } = 90f;
	/// <summary>Position de la poignée, dans le repère de la charnière.</summary>
	[Property] public Vector3 HandleOffset { get; set; } = new( 0, 40, 48 );

	[Sync( SyncFlags.FromHost )] public bool IsOpen { get; private set; }
	[Sync( SyncFlags.FromHost )] public bool IsLocked { get; private set; }
	[Sync( SyncFlags.FromHost )] public Guid OwnerResident { get; private set; }
	[Sync( SyncFlags.FromHost )] public string OwnerName { get; private set; }

	private ulong ownerAccount;
	private Rotation closedRotation;
	private float openness;

	public string Key => string.IsNullOrWhiteSpace( DeedKey ) ? GameObject.Id.ToString() : DeedKey.Trim();
	/// <summary>Le registre refuse les clés vides ou de plus de 64 caractères.</summary>
	public bool HasValidKey => Key.Length <= 64;
	public string Label => string.IsNullOrWhiteSpace( DoorName ) ? "Porte" : DoorName;
	public bool IsOwned => OwnerResident != Guid.Empty;
	public bool CanBeBought => Kind == DoorKind.Achetable && !IsOwned;
	public int ResalePrice( int paid ) => (int)Math.Min( int.MaxValue, (long)Math.Max( 0, paid ) * RpSettings.Current.DoorResalePercent / 100 );
	public Vector3 HandlePosition => WorldTransform.PointToWorld( HandleOffset );

	/// <summary>Vérification côté hôte : personnage actif et compte Steam du titre.</summary>
	public bool IsHeldBy( ResidentRegistry registry ) => Networking.IsHost && IsOwned && registry.IsValid()
		&& registry.ActiveId == OwnerResident && registry.AccountId == ownerAccount;

	protected override void OnStart()
	{
		closedRotation = LocalRotation;
		if ( Networking.IsHost )
			ApplyTitle( Kind == DoorKind.Achetable ? DoorDeeds.Find( Key ) : null );
	}

	public void ApplyTitle( DoorTitle title )
	{
		if ( !Networking.IsHost ) return;
		ownerAccount = title?.Account ?? 0;
		OwnerResident = title?.Resident ?? Guid.Empty;
		OwnerName = title?.OwnerName;
		// Une porte qui change de main ou qui redémarre avec un propriétaire est refermée à clé.
		IsLocked = title is not null;
		if ( IsLocked ) IsOpen = false;
	}

	public bool SetOpen( bool open )
	{
		if ( !Networking.IsHost || (open && IsLocked) ) return false;
		IsOpen = open;
		return true;
	}

	public void SetLocked( bool locked )
	{
		if ( !Networking.IsHost || Kind == DoorKind.Publique ) return;
		IsLocked = locked;
		if ( locked ) IsOpen = false;
	}

	protected override void OnUpdate()
	{
		// La transformation est répliquée depuis l’hôte.
		if ( !Networking.IsHost ) return;
		var target = IsOpen ? 1f : 0f;
		if ( openness == target ) return;
		var step = Time.Delta * 2.5f;
		openness = target > openness ? Math.Min( target, openness + step ) : Math.Max( target, openness - step );
		var eased = openness * openness * (3f - 2f * openness);
		LocalRotation = closedRotation * Rotation.FromYaw( OpenAngle * eased );
	}
}
