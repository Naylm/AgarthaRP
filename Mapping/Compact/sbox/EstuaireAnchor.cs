using System;

/// <summary>
/// Recale tout ce que le générateur place dans la scène (portes, végétation, mobilier, points
/// d'arrivée, points métiers) sur la géométrie importée des secteurs.
/// L'import FBX peut tourner ou retourner les axes ; ce composant compare les bornes attendues
/// d'un secteur (calculées dans Blender) aux bornes réelles du modèle importé, choisit la rotation
/// (et éventuel miroir) qui les fait coïncider et l'applique à ce GameObject parent.
/// </summary>
public sealed class EstuaireAnchor : Component, Component.ExecuteInEditor
{
	[Property] public string ReferenceModel { get; set; } = "models/estuaire/R11.vmdl";
	[Property] public Vector3 ExpectedMins { get; set; }
	[Property] public Vector3 ExpectedMaxs { get; set; }
	[Property] public string Result { get; set; }

	bool applied;

	protected override void OnEnabled()
	{
		applied = false;
		Calibrate();
	}

	protected override void OnUpdate()
	{
		if ( !applied ) Calibrate();
	}

	void Calibrate()
	{
		var model = Model.Load( ReferenceModel );
		if ( model is null || !model.IsValid() || model.IsError ) return;

		var actual = model.Bounds;
		if ( actual.Size.Length < 1f ) return;

		float bestError = float.MaxValue;
		float bestYaw = 0;
		bool bestMirror = false;

		foreach ( var mirror in new[] { false, true } )
		{
			for ( int k = 0; k < 4; k++ )
			{
				float yaw = k * 90f;
				var rot = Rotation.FromYaw( yaw );
				float minX = float.MaxValue, minY = float.MaxValue, minZ = float.MaxValue;
				float maxX = float.MinValue, maxY = float.MinValue, maxZ = float.MinValue;
				for ( int c = 0; c < 8; c++ )
				{
					var p = new Vector3(
						(c & 1) == 0 ? ExpectedMins.x : ExpectedMaxs.x,
						(c & 2) == 0 ? ExpectedMins.y : ExpectedMaxs.y,
						(c & 4) == 0 ? ExpectedMins.z : ExpectedMaxs.z );
					if ( mirror ) p = new Vector3( p.x, -p.y, p.z );
					p = rot * p;
					minX = System.Math.Min( minX, p.x ); minY = System.Math.Min( minY, p.y ); minZ = System.Math.Min( minZ, p.z );
					maxX = System.Math.Max( maxX, p.x ); maxY = System.Math.Max( maxY, p.y ); maxZ = System.Math.Max( maxZ, p.z );
				}

				float error = (new Vector3( minX, minY, minZ ) - actual.Mins).Length + (new Vector3( maxX, maxY, maxZ ) - actual.Maxs).Length;
				if ( error < bestError )
				{
					bestError = error;
					bestYaw = yaw;
					bestMirror = mirror;
				}
			}
		}

		LocalRotation = Rotation.FromYaw( bestYaw );
		LocalScale = bestMirror ? new Vector3( 1, -1, 1 ) : Vector3.One;
		Result = $"rotation {bestYaw}°, miroir {(bestMirror ? "oui" : "non")}, écart {bestError:0} u";
		Log.Info( $"Estuaire : recalage {Result} (bornes importées {actual.Mins} / {actual.Maxs})" );
		applied = true;
	}
}
