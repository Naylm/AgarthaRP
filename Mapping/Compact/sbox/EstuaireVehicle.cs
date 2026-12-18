using System.Linq;

/// <summary>
/// Voiture conduisible d'Estuaire (prototype, conduite locale).
/// E près de la voiture pour monter ou descendre, ZQSD pour rouler, Maj pour accélérer plus fort.
/// La voiture suit le sol par un lancer de rayon et s'arrête contre les murs et les obstacles.
/// Le modèle est posé par EstuaireCloudProp ; ce composant prend le relais une fois le modèle chargé.
/// </summary>
public sealed class EstuaireVehicle : Component
{
	[Property] public string Label { get; set; } = "Voiture";
	/// <summary>Vitesse maximale en km/h.</summary>
	[Property] public float MaxSpeedKmh { get; set; } = 70f;
	[Property] public float UseDistance { get; set; } = 300f;
	/// <summary>Inverse l'avant et l'arrière si le modèle est tourné à l'envers.</summary>
	[Property] public bool FlipForward { get; set; }

	/// <summary>Synchronisé en réseau : une voiture prise par un joueur n'est plus proposée aux autres.</summary>
	[Sync] public bool Occupied { get; set; }

	PlayerController driver;
	readonly System.Collections.Generic.List<Component> hidden = new();

	void Restore()
	{
		foreach ( var c in hidden )
			if ( c.IsValid() ) c.Enabled = true;
		hidden.Clear();
	}
	float speed;
	float groundOffset = float.NaN;
	float halfLength = 90f;
	bool longOnY;

	const float InchesPerMetre = 39.37f;

	Vector3 Forward
	{
		get
		{
			var f = longOnY ? WorldRotation.Right : WorldRotation.Forward;
			f = f.WithZ( 0 ).Normal;
			return FlipForward ? -f : f;
		}
	}

	protected override void OnUpdate()
	{
		if ( driver is null )
		{
			if ( Occupied ) return;
			var passenger = TryFindPassenger();
			if ( passenger is null ) return;
			Hint( $"E : prendre le volant ({Label})" );
			if ( Input.Pressed( "use" ) && Measure() )
				Enter( passenger );
			return;
		}

		if ( Input.Pressed( "use" ) )
		{
			Exit();
			return;
		}

		Drive();
		Hint( $"{Label} · {System.MathF.Abs( speed ) / InchesPerMetre * 3.6f:0} km/h · avancer/reculer, tourner, Maj pour accélérer, E pour descendre" );
		if ( driver.IsValid() )
			driver.GameObject.WorldPosition = WorldPosition;
		FollowCamera();
	}

	bool Measure()
	{
		var renderer = GetComponent<ModelRenderer>();
		var model = renderer?.Model;
		if ( model is null || !model.IsValid() || model.IsError )
			return false;

		var size = model.Bounds.Size * WorldScale;
		longOnY = size.y > size.x;
		halfLength = (longOnY ? size.y : size.x) * 0.5f;

		var ground = GroundHeight( WorldPosition );
		if ( ground is null )
			return false;

		groundOffset = WorldPosition.z - ground.Value;
		return true;
	}

	/// <summary>Centre de la carrosserie au sol : point de pose d'EstuaireCloudProp tant que la voiture
	/// n'a pas roulé, sinon centre des bornes du modèle.</summary>
	Vector3 Centre()
	{
		if ( !moved && GetComponent<EstuaireCloudProp>() is { } prop && GameObject.Parent is { } parent )
			return parent.WorldTransform.PointToWorld( prop.BasePosition );
		var renderer = GetComponent<ModelRenderer>();
		return renderer is not null ? renderer.Bounds.Center : WorldPosition;
	}

	bool moved;

	PlayerController TryFindPassenger()
	{
		var local = Scene.GetAllComponents<PlayerController>().FirstOrDefault( x => !x.IsProxy && x.Enabled );
		if ( local is null )
			return null;

		// Distance au centre de la carrosserie (et non au pivot du modèle, parfois à une extrémité).
		var distance = (local.WorldPosition - Centre()).WithZ( 0 ).Length;
		if ( distance > UseDistance + halfLength )
			return null;

		// Seule la voiture libre la plus proche répond à la touche.
		var nearest = Scene.GetAllComponents<EstuaireVehicle>()
			.Where( v => !v.Occupied )
			.OrderBy( v => v.Centre().WithZ( 0 ).Distance( local.WorldPosition.WithZ( 0 ) ) )
			.FirstOrDefault();

		return nearest == this ? local : null;
	}

	void Enter( PlayerController player )
	{
		driver = player;
		speed = 0f;
		// Le conducteur devient propriétaire réseau : sa position est envoyée aux autres joueurs.
		if ( GameObject.Network.Active )
			GameObject.Network.TakeOwnership();
		Occupied = true;
		// Le joueur reste actif (sinon le moteur ne lui transmet plus les touches),
		// mais son contrôleur, sa physique et son corps sont coupés le temps du trajet.
		hidden.Clear();
		foreach ( var c in driver.GameObject.Components.GetAll<Component>( FindMode.EnabledInSelfAndDescendants ) )
		{
			if ( c is PlayerController || c is Rigidbody || c is Collider || c is ModelRenderer )
			{
				c.Enabled = false;
				hidden.Add( c );
			}
		}
		Log.Info( $"{Label} : conducteur à bord (décalage sol {groundOffset:0} u, demi-longueur {halfLength:0} u)" );
	}

	void Exit()
	{
		var side = Vector3.Cross( Forward, Vector3.Up ).Normal;
		var spot = WorldPosition + side * 110f;
		var ground = GroundHeight( spot );
		if ( ground is not null )
			spot = spot.WithZ( ground.Value + 4f );

		driver.GameObject.WorldPosition = spot;
		Restore();
		driver = null;
		speed = 0f;
		Occupied = false;
		if ( GameObject.Network.Active )
			GameObject.Network.DropOwnership();
	}

	void Drive()
	{
		var move = Input.AnalogMove;
		var maxSpeed = MaxSpeedKmh / 3.6f * InchesPerMetre;
		var throttle = move.x;
		var steerInput = move.y;
		if ( System.MathF.Abs( throttle ) < 0.05f )
			throttle = (Input.Down( "Forward" ) ? 1f : 0f) - (Input.Down( "Backward" ) ? 1f : 0f);
		if ( System.MathF.Abs( steerInput ) < 0.05f )
			steerInput = (Input.Down( "Left" ) ? 1f : 0f) - (Input.Down( "Right" ) ? 1f : 0f);
		var accel = Input.Down( "Run" ) ? 9f : 5f;

		if ( System.MathF.Abs( throttle ) > 0.05f )
		{
			// Freinage plus fort quand on inverse le sens.
			var braking = System.MathF.Sign( throttle ) != System.MathF.Sign( speed ) && System.MathF.Abs( speed ) > 10f;
			speed += throttle * (braking ? 14f : accel) * InchesPerMetre * Time.Delta;
		}
		else
		{
			var drag = 3f * InchesPerMetre * Time.Delta;
			speed = System.MathF.Abs( speed ) <= drag ? 0f : speed - System.MathF.Sign( speed ) * drag;
		}

		speed = System.Math.Clamp( speed, -maxSpeed * 0.3f, maxSpeed );

		// Direction : le volant tourne d'autant plus que la voiture roule, et à l'envers en marche arrière.
		var steer = -steerInput;
		var turnRate = steer * 70f * System.Math.Clamp( System.MathF.Abs( speed ) / (4f * InchesPerMetre), 0f, 1f ) * System.MathF.Sign( speed );
		WorldRotation = Rotation.FromYaw( turnRate * Time.Delta ) * WorldRotation;

		var step = Forward * speed * Time.Delta;
		if ( step.Length > 0.01f && Blocked( step ) )
		{
			Report( "obstacle devant" );
			speed = 0f;
			return;
		}

		var next = WorldPosition + step;
		var ground = GroundHeight( next );
		if ( ground is null )
		{
			Report( "pas de sol" );
			speed = 0f;
			return;
		}

		// Pas de montée de mur : au-delà d'une marche de 40 cm, la voiture s'arrête.
		var targetZ = ground.Value + groundOffset;
		if ( targetZ - WorldPosition.z > 0.4f * InchesPerMetre )
		{
			Report( $"marche trop haute ({targetZ - WorldPosition.z:0} u)" );
			speed = 0f;
			return;
		}

		WorldPosition = next.WithZ( targetZ );
		moved = true;
	}

	void Hint( string text )
	{
		var size = Screen.Size;
		Scene.DebugOverlay.ScreenText( new Vector2( size.x * 0.5f, size.y * 0.82f ), text, 22, TextFlag.Center, Color.White );
	}

	RealTimeSince lastReport;
	void Report( string why )
	{
		if ( lastReport < 5f ) return;
		lastReport = 0;
		Log.Info( $"{Label} : arrêt, {why}" );
	}

	bool Blocked( Vector3 step )
	{
		var dir = step.Normal;
		var from = WorldPosition.WithZ( WorldPosition.z - groundOffset + 30f );
		var tr = Scene.Trace.Ray( from, from + dir * (halfLength + step.Length + 10f) )
			.IgnoreGameObjectHierarchy( GameObject )
			.Run();
		if ( tr.Hit && tr.Normal.z < 0.6f )
		{
			Report( $"obstacle {tr.GameObject?.Name} à {tr.Distance:0} u" );
			return true;
		}
		return false;
	}

	float? GroundHeight( Vector3 at )
	{
		var tr = Scene.Trace.Ray( at + Vector3.Up * 80f, at + Vector3.Down * 400f )
			.IgnoreGameObjectHierarchy( GameObject )
			.Run();
		return tr.Hit ? tr.HitPosition.z : null;
	}

	void FollowCamera()
	{
		var camera = Scene.Camera;
		if ( camera is null )
			return;

		var target = WorldPosition.WithZ( WorldPosition.z - groundOffset ) + Vector3.Up * 60f;
		var eye = target - Forward * (halfLength + 260f) + Vector3.Up * 110f;
		camera.WorldPosition = camera.WorldPosition.LerpTo( eye, System.MathF.Min( 1f, Time.Delta * 6f ) );
		camera.WorldRotation = Rotation.LookAt( target - camera.WorldPosition, Vector3.Up );
	}

	protected override void OnDisabled()
	{
		// À l'arrêt de la partie, le joueur peut déjà être détruit.
		Restore();
		driver = null;
	}
}
