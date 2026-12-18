public sealed partial class RpPlayer
{
	public enum DoorRequest
	{
		Toggle,
		Key,
		Sell
	}

	private const float DoorReach = 72f;
	private const float ConfirmSeconds = 4f;
	private string pendingDoor;
	private DoorRequest pendingRequest;
	private TimeSince sincePending;

	public ResidentRegistry Registry => Components.Get<ResidentRegistry>();

	public RpDoor NearbyDoor => Scene.GetAllComponents<RpDoor>()
		.Where( door => door.IsLeader )
		.Select( door => (door, distance: (door.HandlePosition - WorldPosition).WithZ( 0 ).Length,
			height: System.Math.Abs( door.HandlePosition.z - WorldPosition.z )) )
		.Where( x => x.distance <= DoorReach && x.height <= 110f )
		.OrderBy( x => x.distance )
		.Select( x => x.door )
		.FirstOrDefault();

	/// <summary>Vrai quand une porte est à portée et plus proche que le guichet voisin : E s’adresse alors à la porte.</summary>
	public bool PrefersDoor
	{
		get
		{
			if ( NearbyDoor is not { } door ) return false;
			if ( NearbyStation is not { } station ) return true;
			var self = WorldPosition.WithZ( 0 );
			return (door.HandlePosition.WithZ( 0 ) - self).Length < (station.WorldPosition.WithZ( 0 ) - self).Length;
		}
	}

	/// <summary>Texte d’aide affiché par le HUD local.</summary>
	public string DoorPrompt
	{
		get
		{
			if ( NearbyDoor is not { } door ) return null;
			var action = door.IsOpen ? "fermer" : "ouvrir";
			if ( door.Kind == RpDoor.DoorKind.Publique ) return $"E · {action} · {door.Label}";
			if ( door.CanBeBought ) return $"E · {action} · R · acheter {door.Price} cr · {door.Label}";
			if ( door.OpensWith( Gear ) )
				return $"E · {action} · R · {(door.IsLocked ? "déverrouiller" : "verrouiller")}"
					+ (Registry?.ActiveId == door.OwnerResident ? " · Maj+R · revendre" : "") + $" · {door.Label}";
			return door.IsLocked ? $"{door.Label} · verrouillée · {door.OwnerName}" : $"E · {action} · {door.Label} · {door.OwnerName}";
		}
	}

	private void UpdateDoorInput()
	{
		var use = Input.Pressed( "use" );
		if ( !use && !Input.Pressed( "reload" ) || NearbyDoor is null ) return;
		UseDoor( use ? DoorRequest.Toggle : Input.Down( "run" ) ? DoorRequest.Sell : DoorRequest.Key );
	}

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void UseDoor( DoorRequest request )
	{
		if ( Rpc.Caller != GameObject.Network.Owner || timeSinceInteraction < 0.4f || Employment?.Ready != true ) return;
		timeSinceInteraction = 0;
		if ( NearbyDoor is not { } door ) return;
		var registry = Registry;
		var hasKey = door.OpensWith( Gear );
		var titled = door.IsHeldBy( registry );

		switch ( request )
		{
			case DoorRequest.Toggle:
				if ( !door.SetOpen( !door.IsOpen ) )
					Notice = $"{door.Label} est verrouillée.";
				break;
			case DoorRequest.Key when door.Kind == RpDoor.DoorKind.Publique:
				Notice = "Porte publique : pas de serrure.";
				break;
			case DoorRequest.Key when door.CanBeBought:
				if ( Confirm( door, request, $"Appuie encore sur R pour acheter {door.Label} · {door.Price} cr." ) )
					Notice = registry?.BuyDoor( door ) ?? "Achat indisponible.";
				break;
			case DoorRequest.Key when hasKey:
				door.SetLocked( !door.IsLocked );
				Notice = door.IsLocked ? $"{door.Label} verrouillée." : $"{door.Label} déverrouillée.";
				break;
			case DoorRequest.Sell when titled:
				var deed = registry.ActiveResident?.Doors.FirstOrDefault( d => d.Key == door.Key );
				var refund = door.ResalePrice( deed?.Price ?? 0 );
				if ( Confirm( door, request, $"Appuie encore sur Maj+R pour revendre {door.Label} · +{refund} cr." ) )
					Notice = registry.SellDoor( door );
				break;
			default:
				Notice = door.IsOwned ? $"{door.Label} appartient à {door.OwnerName}." : "Cette porte n’est pas à vendre.";
				break;
		}
	}

	/// <summary>Achat et revente demandent deux appuis sur la même porte en moins de quatre secondes.</summary>
	private bool Confirm( RpDoor door, DoorRequest request, string question )
	{
		if ( pendingDoor == door.Key && pendingRequest == request && sincePending < ConfirmSeconds )
		{
			pendingDoor = null;
			return true;
		}
		pendingDoor = door.Key;
		pendingRequest = request;
		sincePending = 0;
		Notice = question;
		return false;
	}
}
