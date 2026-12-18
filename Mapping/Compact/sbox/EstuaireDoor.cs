/// <summary>
/// Battant de porte d'Estuaire. Le pivot du modèle est sur la charnière.
/// Le battant principal d'une entrée écoute la touche « use » (E) et ouvre ou ferme
/// tous les battants qui partagent le même numéro d'entrée.
/// </summary>
public sealed class EstuaireDoor : Component
{
	[Property] public int Entry { get; set; }
	[Property] public bool Primary { get; set; }
	[Property] public float OpenAngle { get; set; } = 90f;
	[Property] public float Speed { get; set; } = 5f;
	[Property] public float UseDistance { get; set; } = 120f;

	public bool IsOpen { get; private set; }

	private Rotation closedRotation;
	private float currentAngle;

	protected override void OnStart()
	{
		closedRotation = LocalRotation;
	}

	protected override void OnUpdate()
	{
		if ( Primary && Input.Pressed( "use" ) && IsClosestToCamera() )
			Toggle();

		var target = IsOpen ? OpenAngle : 0f;
		var step = System.Math.Min( 1f, Time.Delta * Speed );
		currentAngle += (target - currentAngle) * step;
		LocalRotation = closedRotation * Rotation.FromYaw( currentAngle );
	}

	private bool IsClosestToCamera()
	{
		var camera = Scene.Camera;
		if ( camera is null )
			return false;

		var eye = camera.WorldPosition;
		var forward = camera.WorldRotation.Forward;
		EstuaireDoor best = null;
		var bestDistance = UseDistance;

		foreach ( var door in Scene.GetAllComponents<EstuaireDoor>() )
		{
			if ( !door.Primary )
				continue;

			var toDoor = door.WorldPosition + Vector3.Up * 48f - eye;
			var distance = toDoor.Length;
			if ( distance > bestDistance || distance < 1f )
				continue;

			if ( Vector3.Dot( forward, toDoor / distance ) < 0.35f )
				continue;

			best = door;
			bestDistance = distance;
		}

		return best == this;
	}

	[Rpc.Broadcast]
	public void Toggle()
	{
		var open = !IsOpen;
		foreach ( var door in Scene.GetAllComponents<EstuaireDoor>() )
		{
			if ( door.Entry == Entry )
				door.IsOpen = open;
		}
	}
}
