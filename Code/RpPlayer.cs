using static RpStation.StationKind;

public sealed partial class RpPlayer : Component
{
	private const float InteractionDistance = 104f;
	private const int DeliveryPay = 45;
	private TimeSince timeSinceInteraction = 1;

	[Sync( SyncFlags.FromHost )] public bool DeliverToCafe { get; private set; }
	[Sync( SyncFlags.FromHost )] public string Notice { get; private set; }

	public PlayerJob Employment => Components.Get<PlayerJob>();
	public PlayerGear Gear => Components.Get<PlayerGear>();
	public bool HasParcel => Gear?.HasDeliveryParcel == true;
	public int Balance => Employment?.Balance ?? JobConfig.StartBalance;
	public bool IsCourier => Employment?.JobId == JobConfig.CourierJob;
	public void RestoreRoute( bool toCafe )
	{
		if ( Networking.IsHost ) DeliverToCafe = toCafe;
	}
	public string Role => Employment?.Job.Name ?? "Citoyen";
	public string Objective
	{
		get
		{
			if ( !IsCourier )
				return "J · métiers et personnages";

			var destination = !HasParcel ? Marche : DeliverToCafe ? Cafe : Garage;
			var station = Scene.GetAllComponents<RpStation>().FirstOrDefault( point => point.Kind == destination );
			if ( station is null )
				return "Tournée indisponible sur cette carte";

			var distance = System.Math.Round( Vector3.DistanceBetween( station.WorldPosition, WorldPosition ) * 0.0254f );
			return $"{station.Label} · {(HasParcel ? "Remise" : "Retrait")} · {distance:0} m";
		}
	}

	public RpStation NearbyStation => Scene.GetAllComponents<RpStation>()
		.Where( station => Vector3.DistanceBetween( station.WorldPosition, WorldPosition ) <= InteractionDistance )
		.OrderBy( station => Vector3.DistanceBetween( station.WorldPosition, WorldPosition ) )
		.FirstOrDefault();

	protected override void OnUpdate()
	{
		if ( IsProxy || Employment?.MenuOpen == true ) return;
		if ( Input.Pressed( "reload" ) || PrefersDoor )
		{
			UpdateDoorInput();
			return;
		}
		if ( NearbyStation is not { } point || !Input.Pressed( "use" ) ) return;
		if ( point.Kind == EtatCivil )
			Scene.GetAllComponents<QuartierHud>().FirstOrDefault()?.OpenRegistry();
		else
			Interact();
	}

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void Interact()
	{
		if ( Rpc.Caller != GameObject.Network.Owner || timeSinceInteraction < 0.4f )
			return;

		timeSinceInteraction = 0;
		var station = NearbyStation;
		if ( station is null )
			return;
		switch ( station.Kind )
		{
			case Mairie:
				if ( Employment?.ChangeJob( IsCourier ? JobConfig.DefaultJob : JobConfig.CourierJob ) == true )
					Notice = IsCourier ? "Le marché prépare ton premier colis." : "Tu as quitté le métier de livreur.";
				else if ( Employment is { } job )
					Notice = job.Feedback;
				break;
			case Marche:
				if ( !IsCourier || HasParcel )
				{
					Notice = HasParcel ? "Tu transportes déjà un colis." : "Choisis le métier de livreur avec J ou F4.";
					return;
				}
				Notice = Gear?.TryTakeDeliveryParcel() == true
					? (DeliverToCafe ? "Colis dans l’inventaire. Direction le café." : "Colis dans l’inventaire. Direction le garage.")
					: "Aucune place disponible pour le colis.";
				break;
			case Garage:
			case Cafe:
				if ( !HasParcel || station.Kind != (DeliverToCafe ? Cafe : Garage) )
				{
					Notice = HasParcel ? "Ce colis est destiné à un autre commerce." : "Aucune livraison en cours.";
					return;
				}
				if ( Gear?.TryDeliverParcel( DeliveryPay ) != true )
				{
					Notice = "Paiement indisponible. Réessaie dans un instant.";
					return;
				}
				DeliverToCafe = !DeliverToCafe;
				Notice = $"Livraison validée. +{DeliveryPay} crédits.";
				break;
		}
	}
}
