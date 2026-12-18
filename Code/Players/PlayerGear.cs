public sealed partial class PlayerGear : Component
{
	public const int Capacity = 6;
	[Sync( SyncFlags.FromHost )] public NetList<string> ItemIds { get; private set; } = new();
	[Sync( SyncFlags.FromHost )] public string EquippedItemId { get; private set; }
	[Sync( SyncFlags.FromHost )] public bool LampOn { get; private set; }

	public PlayerJob Employment => Components.Get<PlayerJob>();
	public JobLoadout Loadout => JobLoadouts.For( Employment?.JobId, Employment?.GradeId );
	public KitItem ActiveItem => ItemIds.Contains( EquippedItemId ) ? JobLoadouts.FindItem( EquippedItemId ) : null;
	public bool HasDeliveryParcel => ItemIds.Contains( JobLoadouts.DeliveryParcel.Id );
	public string RadioMessage { get; private set; }
	public bool RadioRecent => RadioMessage is not null && timeSinceMessage < 8;

	private string dressedJob;
	private string dressedGrade;
	private string dressedOutfit;
	private KitItem shownItem;
	private GameObject heldProp;
	private SpotLight light;
	private TimeSince timeSinceRadio = 10;
	private TimeSince timeSinceMessage = 20;
	private TimeSince timeSinceLamp = 1;

	protected override void OnUpdate()
	{
		if ( Application.IsDedicatedServer || Employment is not { Ready: true } job )
			return;

		var controller = Components.Get<PlayerController>();
		if ( !controller.IsValid() )
			return;

		UpdateOutfit( controller, job );
		UpdateVisuals( controller );

		if ( IsProxy || job.MenuOpen )
			return;
		for ( int i = 0; i < Capacity; i++ )
		{
			if ( Input.Pressed( $"Slot{i + 1}" ) )
			{
				SelectSlot( i, ItemAt( i )?.Id );
				return;
			}
		}

		var wheel = Input.MouseWheel.y;
		if ( wheel < 0 || Input.Pressed( "SlotNext" ) )
		{
			CycleSlots( 1 );
			return;
		}
		if ( wheel > 0 || Input.Pressed( "SlotPrev" ) )
		{
			CycleSlots( -1 );
			return;
		}

		if ( Input.Pressed( "flashlight" ) )
			ToggleLamp( job.JobId );
		else if ( Input.Pressed( "attack1" ) )
		{
			if ( ActiveItem?.Use == GearUse.Flashlight )
				ToggleLamp( job.JobId );
			else if ( ActiveItem?.Use == GearUse.Radio )
				SendRadio( job.JobId );
		}
	}

	public KitItem ItemAt( int slot ) => slot >= 0 && slot < ItemIds.Count
		? JobLoadouts.FindItem( ItemIds[slot] ) : null;

	private void CycleSlots( int direction )
	{
		var count = ItemIds.Count;
		if ( count == 0 )
			return;

		var current = ItemIds.IndexOf( EquippedItemId );
		var next = current < 0 ? (direction > 0 ? 0 : count - 1) : (current + direction + count) % count;
		SelectSlot( next, ItemIds[next], toggle: false );
	}

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void SelectSlot( int slot, string expectedItemId, bool toggle = true )
	{
		if ( !IsOwnerRequest( Employment?.JobId ) || slot < 0 || slot >= Capacity )
			return;

		var itemId = ItemAt( slot )?.Id;
		if ( itemId != expectedItemId )
			return;
		var selected = toggle && EquippedItemId == itemId ? null : itemId;
		if ( selected == EquippedItemId )
			return;

		LampOn = false;
		EquippedItemId = selected;
	}

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void ToggleLamp( string jobId )
	{
		if ( !IsOwnerRequest( jobId ) || timeSinceLamp < 0.2f )
			return;
		var lamp = JobLoadouts.Lamp;
		if ( !ItemIds.Contains( lamp.Id ) )
			return;

		timeSinceLamp = 0;
		EquippedItemId = lamp.Id;
		LampOn = !LampOn;
	}

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void SendRadio( string jobId )
	{
		if ( !IsOwnerRequest( jobId ) || ActiveItem?.Use != GearUse.Radio || timeSinceRadio < 4 )
			return;

		timeSinceRadio = 0;
		var sender = Employment;
		foreach ( var recipient in Scene.GetAllComponents<PlayerGear>() )
		{
			if ( recipient.Employment is { Ready: true } listener && listener.Job.Faction == sender.Job.Faction
				&& recipient.ItemIds.Any( id => JobLoadouts.FindItem( id )?.Use == GearUse.Radio ) )
				recipient.ReceiveRadio( $"{sender.Grade.Name} · Disponible." );
		}
	}

	[Rpc.Owner( NetFlags.HostOnly )]
	public void ReceiveRadio( string message )
	{
		RadioMessage = message;
		timeSinceMessage = 0;
	}

	public void AssignJobKit( JobDefinition job, JobGrade grade )
	{
		if ( !Networking.IsHost )
			return;
		EquippedItemId = null;
		LampOn = false;
		ItemIds.Clear();
		ItemIds.AddRange( JobLoadouts.For( job.Id, grade.Id ).Items.Select( item => item.Id ) );
		SyncDoorKeys();
	}

	public bool TryTakeDeliveryParcel()
	{
		if ( !Networking.IsHost || Employment is not { Ready: true } job || job.JobId != JobConfig.CourierJob
			|| HasDeliveryParcel || ItemIds.Count >= Capacity )
			return false;

		if ( Components.Get<ResidentRegistry>()?.StartDelivery() != true ) return false;
		ItemIds.Add( JobLoadouts.DeliveryParcel.Id );
		return true;
	}

	public bool TryDeliverParcel( int pay )
	{
		var parcelId = JobLoadouts.DeliveryParcel.Id;
		if ( !Networking.IsHost || !HasDeliveryParcel || Employment?.TryCredit( pay, true ) != true )
			return false;

		ItemIds.Remove( parcelId );
		if ( EquippedItemId == parcelId )
			EquippedItemId = null;
		return true;
	}

	private bool IsOwnerRequest( string jobId ) => Networking.IsHost
		&& Rpc.Caller == GameObject.Network.Owner
		&& Employment is { Ready: true } job && job.JobId == jobId;

	private void UpdateOutfit( PlayerController controller, PlayerJob job )
	{
		var body = controller.Renderer;
		var outfitId = Components.Get<ResidentRegistry>()?.Outfit;
		if ( !body.IsValid() || (dressedJob == job.JobId && dressedGrade == job.GradeId && dressedOutfit == outfitId) )
			return;

		if ( dressedJob is not null && dressedJob != job.JobId )
			RadioMessage = null;

		var outfit = new ClothingContainer();
		var clothes = job.JobId == JobConfig.DefaultJob && outfitId == "veste"
			? JobLoadouts.For( "sans_emploi" ).Clothes : Loadout.Clothes;
		foreach ( var path in clothes )
		{
			var clothing = ResourceLibrary.Get<Clothing>( JobLoadouts.ClothingPath( path ) );
			if ( clothing is not null )
				outfit.Add( clothing );
			else
				Log.Warning( $"Tenue RP, vêtement introuvable · {path}" );
		}

		var dresser = Dresser.GetOrCreate( body );
		dresser.Apply( outfit );
		dressedJob = job.JobId;
		dressedOutfit = outfitId;
		dressedGrade = job.GradeId;
	}

	private void UpdateVisuals( PlayerController controller )
	{
		var item = ActiveItem;
		if ( shownItem != item )
		{
			if ( heldProp.IsValid() )
				heldProp.Destroy();
			heldProp = null;
			if ( item is not null )
			{
				var mount = CreateVisual( item.Name );
				if ( GearModels.Build( mount, item ) )
					heldProp = mount;
				else
				{
					Log.Warning( $"Équipement RP, modèle introuvable · {item.Id}" );
					mount.Destroy();
				}
			}
			shownItem = item;
		}

		var eye = controller.EyeTransform;
		if ( heldProp.IsValid() )
		{
			var firstPerson = !IsProxy && !controller.ThirdPerson;
			if ( firstPerson )
			{
				heldProp.Enabled = true;
				heldProp.WorldPosition = eye.Position + eye.Rotation.Forward * 23 + eye.Rotation.Right * 10 + eye.Rotation.Down * 9;
				heldProp.WorldRotation = eye.Rotation;
			}
			else if ( controller.Renderer is { } body && body.TryGetBoneTransform( "hold_R", out var grip ) )
			{
				heldProp.Enabled = true;
				heldProp.WorldPosition = grip.Position;
				heldProp.WorldRotation = grip.Rotation;
			}
			else
			{
				heldProp.Enabled = false;
			}
		}

		if ( LampOn && item?.Use == GearUse.Flashlight )
		{
			if ( !light.IsValid() )
			{
				light = CreateVisual( "Lampe du kit" ).Components.Create<SpotLight>();
				light.LightColor = new Color( 1.65f, 1.56f, 1.37f );
				light.Radius = 640;
				light.ConeInner = 13;
				light.ConeOuter = 32;
				light.Shadows = true;
			}
			light.WorldPosition = eye.Position + eye.Rotation.Forward * 12;
			light.WorldRotation = eye.Rotation;
			light.Enabled = true;
		}
		else if ( light.IsValid() )
		{
			light.Enabled = false;
		}
	}

	private GameObject CreateVisual( string name ) => new GameObject( GameObject, true, name ) { NetworkMode = NetworkMode.Never };
}
