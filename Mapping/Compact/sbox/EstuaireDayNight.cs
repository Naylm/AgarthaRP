using System;
using System.Linq;

/// <summary>
/// Cycle jour/nuit d'Estuaire : fait tourner le soleil, baisse la lumière du soleil et du ciel
/// la nuit, et allume les lampadaires (objets tagués « light ») au crépuscule.
/// Une journée complète dure DayLengthMinutes minutes réelles.
/// </summary>
public sealed class EstuaireDayNight : Component
{
	[Property] public float DayLengthMinutes { get; set; } = 48f;
	[Property] public float StartHour { get; set; } = 10f;
	[Property] public bool Running { get; set; } = true;
	[Property] public float Hour { get; set; }

	DirectionalLight sun;
	SkyBox2D sky;
	Color dayColor, daySky, skyTint;
	bool lampsOn = true;
	bool started;

	protected override void OnStart()
	{
		Hour = StartHour;
	}

	protected override void OnUpdate()
	{
		if ( sun is null )
		{
			sun = Scene.GetAllComponents<DirectionalLight>().FirstOrDefault();
			if ( sun is null ) return;
			dayColor = sun.LightColor;
			daySky = sun.SkyColor;
			sky = Scene.GetAllComponents<SkyBox2D>().FirstOrDefault();
			if ( sky is not null ) skyTint = sky.Tint;
		}

		if ( Running && DayLengthMinutes > 0.1f )
			Hour = (Hour + Time.Delta * 24f / (DayLengthMinutes * 60f)) % 24f;

		// 0 à 6 h, 1 à 18 h : hauteur du soleil en sinus, négative la nuit.
		float t = (Hour - 6f) / 12f;
		float elevation = MathF.Sin( t * MathF.PI );
		float pitch = Math.Clamp( elevation, 0.06f, 1f ) * 68f;
		sun.WorldRotation = Rotation.From( pitch, 200f + 140f * t, 0f );

		float k = Math.Clamp( elevation * 1.6f, 0.04f, 1f );
		var warm = elevation < 0.35f ? new Color( 1f, 0.72f, 0.5f ) : Color.White;
		sun.LightColor = new Color( dayColor.r * k * warm.r, dayColor.g * k * warm.g, dayColor.b * k * warm.b, 1f );
		float ks = Math.Clamp( elevation * 1.4f + 0.12f, 0.12f, 1f );
		sun.SkyColor = new Color( daySky.r * ks, daySky.g * ks, daySky.b * ks, 1f );

		if ( sky is not null ) sky.Tint = new Color( skyTint.r * ks, skyTint.g * ks, skyTint.b * ks, 1f );

		bool wantLamps = elevation < 0.18f;
		if ( !started || wantLamps != lampsOn )
		{
			started = true;
			lampsOn = wantLamps;
			foreach ( var lamp in Scene.GetAllComponents<PointLight>() )
				if ( lamp.GameObject.Tags.Has( "light" ) ) lamp.Enabled = wantLamps;
		}
	}
}
