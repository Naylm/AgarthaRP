using System;
using System.Linq;

/// <summary>
/// Cycle jour/nuit d'Estuaire : fait tourner le soleil, baisse la lumière du soleil et du ciel
/// la nuit, change de ciel HDRI (jour, couchant, nuit) et allume les lampadaires (objets tagués
/// « light ») au crépuscule. Une journée complète dure DayLengthMinutes minutes réelles.
/// </summary>
public sealed class EstuaireDayNight : Component
{
	[Property] public float DayLengthMinutes { get; set; } = 48f;
	[Property] public float StartHour { get; set; } = 10f;
	[Property] public bool Running { get; set; } = true;
	[Property] public float Hour { get; set; }

	/// <summary>Écart entre le cap du soleil et celui du ciel, pour que le soleil peint dans le HDRI tombe sur le vrai.</summary>
	[Property] public float SkyYawOffset { get; set; } = 36f;   // aligne le soleil peint du ciel avec les ombres (vérifié en jeu)
	[Property] public Material DaySky { get; set; }
	[Property] public Material DuskSky { get; set; }
	[Property] public Material NightSky { get; set; }

	DirectionalLight sun;
	SkyBox2D sky;
	VolumetricFogVolume mist;
	CubemapFog haze;
	AmbientLight ambient;
	System.Collections.Generic.List<PointLight> lamps;
	Color dayColor, daySky, skyTint, dayAmbient;
	System.Collections.Generic.List<GameObject> litWindows;
	float mistStrength;
	bool lampsOn = true;
	bool started;

	protected override void OnStart()
	{
		Hour = StartHour;
	}

	protected override void OnUpdate()
	{
		if ( !Find() ) return;
		if ( Running && DayLengthMinutes > 0.1f )
			Hour = (Hour + Time.Delta * 24f / (DayLengthMinutes * 60f)) % 24f;
		Apply( Hour );
	}

	bool Find()
	{
		if ( sun is not null ) return true;
		sun = Scene.GetAllComponents<DirectionalLight>().FirstOrDefault();
		if ( sun is null ) return false;
		dayColor = sun.LightColor;
		daySky = sun.SkyColor;
		sky = Scene.GetAllComponents<SkyBox2D>().FirstOrDefault();
		if ( sky is not null ) skyTint = sky.Tint;
		mist = Scene.GetAllComponents<VolumetricFogVolume>().FirstOrDefault();
		if ( mist is not null ) mistStrength = mist.Strength;
		haze = Scene.GetAllComponents<CubemapFog>().FirstOrDefault();
		ambient = Scene.GetAllComponents<AmbientLight>().FirstOrDefault();
		if ( ambient is not null ) dayAmbient = ambient.Color;
		// gardés en mémoire : une lampe éteinte ne sort plus dans GetAllComponents, elle ne se rallumerait jamais
		lamps = Scene.GetAllObjects( false ).Where( g => g.Tags.Has( "light" ) )
			.SelectMany( g => g.Components.GetAll<PointLight>( FindMode.EverythingInSelf ) ).Distinct().ToList();
		litWindows = Scene.GetAllObjects( false ).Where( g => g.Tags.Has( "fenetres_nuit" ) ).ToList();
		return true;
	}

	/// <summary>Met la scène à l'heure voulue (utilisé en jeu à chaque image, et par les captures de contrôle dans l'éditeur).</summary>
	public void Apply( float hour )
	{
		if ( !Find() ) return;

		// 0 à 6 h, 1 à 18 h : hauteur du soleil en sinus, négative la nuit.
		float t = (hour - 6f) / 12f;
		float elevation = MathF.Sin( t * MathF.PI );
		// La nuit (soleil couché), la même lumière devient la lune : cap fixe, 36° de haut, là où elle est peinte dans le ciel.
		bool night = elevation < -0.12f;
		float moon = System.Math.Clamp( (-elevation - 0.12f) / 0.2f, 0f, 1f );
		float yaw = night ? 150f : 200f + 140f * t;
		sun.WorldRotation = Rotation.From( night ? 36f : System.Math.Clamp( elevation, 0.06f, 1f ) * 68f, yaw, 0f );

		float k = System.Math.Clamp( elevation * 1.6f + 0.02f, 0f, 1f );
		float low = 1f - System.Math.Clamp( elevation / 0.45f, 0f, 1f );
		var warm = Color.Lerp( Color.White, new Color( 1f, 0.66f, 0.42f ), low );
		sun.LightColor = new Color( dayColor.r * k * warm.r, dayColor.g * k * warm.g, dayColor.b * k * warm.b, 1f );
		if ( night ) sun.LightColor = new Color( 0.050f * moon, 0.066f * moon, 0.105f * moon, 1f );
		float ks = System.Math.Clamp( elevation * 1.4f + 0.12f, 0.05f, 1f );
		if ( ambient is not null ) ambient.Color = new Color( dayAmbient.r * ks, dayAmbient.g * ks, dayAmbient.b * System.Math.Max( ks, 0.08f ), 1f );
		sun.SkyColor = new Color( daySky.r * ks, daySky.g * ks, daySky.b * ks, 1f );

		if ( sky is not null )
		{
			// Le couchant et la nuit HDRI sont exposés plus fort que le jour : on compense, et on assombrit un peu
			// autour de chaque changement de ciel pour qu'il ne se voie pas.
			var wanted = elevation < -0.12f ? NightSky : elevation < 0.30f ? DuskSky : DaySky;
			if ( wanted is not null && sky.SkyMaterial != wanted ) sky.SkyMaterial = wanted;
			float gain = night ? 1f : elevation < 0.30f ? System.Math.Clamp( 0.12f + (elevation + 0.12f) * 1.3f, 0.12f, 0.6f ) : 0.75f + 0.25f * ks;
			sky.Tint = new Color( skyTint.r * gain, skyTint.g * gain, skyTint.b * gain, 1f );
			sky.WorldRotation = Rotation.FromYaw( yaw + SkyYawOffset );
			// la brume lointaine prend la couleur du ciel affiché
			if ( haze is not null )
			{
				if ( wanted is not null && haze.Sky != wanted ) haze.Sky = wanted;
				haze.Tint = sky.Tint;
			}
		}

		// Brume du matin et du soir, presque rien à midi.
		if ( mist is not null ) mist.Strength = mistStrength * (1f + 2.5f * low * System.Math.Clamp( elevation * 6f + 1f, 0.1f, 1f ));

		bool wantLamps = elevation < 0.18f;
		if ( !started || wantLamps != lampsOn )
		{
			started = true;
			lampsOn = wantLamps;
			foreach ( var lamp in lamps )
				if ( lamp.IsValid() ) lamp.Enabled = wantLamps;
			foreach ( var w in litWindows )
				if ( w.IsValid() ) w.Enabled = wantLamps;
		}
	}
}
