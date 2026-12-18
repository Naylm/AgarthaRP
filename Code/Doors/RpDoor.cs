using System;

/// <summary>
/// Porte de roleplay. Le GameObject porteur est le battant, avec son pivot sur la charnière,
/// comme les battants générés pour Estuaire.
/// Une entrée à plusieurs battants partage un même numéro <see cref="Entry"/> : le battant
/// <see cref="Primary"/> porte le titre, le verrou et l’état ouvert, les autres le suivent.
/// Le GameObject doit être un objet réseau (NetworkMode Object) : l’hôte anime la porte
/// et la transformation est répliquée aux clients.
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
	/// <summary>Clé stable du titre de propriété. Vide : l’identifiant du GameObject. À fixer pour une scène régénérée.</summary>
	[Property] public string DeedKey { get; set; }
	[Property, Range( 0, 100000 )] public int Price { get; set; } = 500;
	[Property, Range( -180, 180 )] public float OpenAngle { get; set; } = 90f;
	[Property] public float Speed { get; set; } = 2.5f;
	/// <summary>Numéro d’entrée partagé par les battants d’une même porte. 0 : battant seul.</summary>
	[Property] public int Entry { get; set; }
	/// <summary>Battant qui porte le titre et reçoit les interactions de son entrée.</summary>
	[Property] public bool Primary { get; set; } = true;
	/// <summary>Point d’interaction dans le repère du battant. Zéro : centre de l’entrée, calculé depuis les modèles.</summary>
	[Property] public Vector3 HandleOffset { get; set; }

	[Sync( SyncFlags.FromHost )] public bool IsOpen { get; private set; }
	[Sync( SyncFlags.FromHost )] public bool IsLocked { get; private set; }
	[Sync( SyncFlags.FromHost )] public Guid OwnerResident { get; private set; }
	[Sync( SyncFlags.FromHost )] public string OwnerName { get; private set; }

	private ulong ownerAccount;
	private Rotation closedRotation;
	private float openness;
	private RpDoor leader;
	private Vector3? entranceCenter;

	public bool IsLeader => Entry == 0 || Primary;
	public RpDoor[] Leaves => Entry == 0 ? [this]
		: Scene.GetAllComponents<RpDoor>().Where( door => door.Entry == Entry ).ToArray();
	public string Key => string.IsNullOrWhiteSpace( DeedKey ) ? GameObject.Id.ToString() : DeedKey.Trim();
	/// <summary>Le registre refuse les clés vides ou de plus de 64 caractères.</summary>
	public bool HasValidKey => Key.Length <= 64;
	public string Label => string.IsNullOrWhiteSpace( DoorName ) ? "Porte" : DoorName;
	public bool IsOwned => OwnerResident != Guid.Empty;
	public bool CanBeBought => Kind == DoorKind.Achetable && !IsOwned;
	public int ResalePrice( int paid ) => (int)Math.Min( int.MaxValue, (long)Math.Max( 0, paid ) * RpSettings.Current.DoorResalePercent / 100 );

	public Vector3 HandlePosition
	{
		get
		{
			if ( HandleOffset != Vector3.Zero ) return WorldTransform.PointToWorld( HandleOffset );
			// Calculé une fois, au premier usage : le centre ne suit pas l’ouverture des battants.
			if ( entranceCenter is null )
			{
				var leaves = Leaves;
				var sum = Vector3.Zero;
				foreach ( var door in leaves ) sum += door.GameObject.GetBounds().Center;
				entranceCenter = sum / leaves.Length;
			}
			return entranceCenter.Value;
		}
	}

	/// <summary>Le verrou s’ouvre avec la clé de la porte, présente dans l’inventaire.</summary>
	public bool OpensWith( PlayerGear gear ) => IsOwned && gear.IsValid() && gear.HasKey( Key );

	/// <summary>Titulaire du titre, pour la revente. Côté hôte : personnage actif et compte Steam.</summary>
	public bool IsHeldBy( ResidentRegistry registry ) => Networking.IsHost && IsOwned && registry.IsValid()
		&& registry.ActiveId == OwnerResident && registry.AccountId == ownerAccount;

	protected override void OnStart()
	{
		closedRotation = LocalRotation;
		if ( !IsLeader )
		{
			leader = Scene.GetAllComponents<RpDoor>().FirstOrDefault( door => door.Entry == Entry && door.Primary );
			if ( leader is null )
			{
				Log.Warning( $"Portes RP · entrée {Entry} sans battant principal, {GameObject.Name} devient principal." );
				Primary = true;
			}
		}
		if ( !Networking.IsHost ) return;
		if ( GameObject.NetworkMode != NetworkMode.Object )
			Log.Warning( $"Portes RP · {GameObject.Name} n’est pas un objet réseau, les clients ne verront pas son ouverture." );
		if ( IsLeader )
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
		// La transformation est répliquée depuis l’hôte. Les battants secondaires suivent leur principal.
		if ( !Networking.IsHost ) return;
		var target = (leader.IsValid() ? leader.IsOpen : IsOpen) ? 1f : 0f;
		if ( openness == target ) return;
		var step = Time.Delta * Speed;
		openness = target > openness ? Math.Min( target, openness + step ) : Math.Max( target, openness - step );
		var eased = openness * openness * (3f - 2f * openness);
		LocalRotation = closedRotation * Rotation.FromYaw( OpenAngle * eased );
	}
}
