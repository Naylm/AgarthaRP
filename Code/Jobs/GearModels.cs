using System;

public static class GearModels
{
	private enum Shape { Case, Cylinder, Ring }
	private readonly record struct Part( string Name, Shape Shape, Vector3 Position, Vector3 Size, string Tint, Angles Angles );
	private static readonly Dictionary<Shape, Model> ShapeModels = new();
	private const string Charcoal = "#252c30";
	private const string Graphite = "#394750";
	private const string Steel = "#b2bfc2";
	private const string Paper = "#e9e4d7";
	private const string Ink = "#667986";

	public static string InventoryColor( KitItem item ) => DoorKeys.IsKey( item?.Id ) ? "#c9a24a" : item?.Id switch
	{
		"radio" or "commandes" => "#83ca9c",
		"soins" or "extincteur" or "outils" => "#f08c96",
		"carnet" or "documents" or "colis_livraison" => "#d5aa80",
		"telephone" or "carte_service" => "#8acbf5",
		"bordereau" => "#e0d4ae",
		"cles" or "lampe" or "sangle" => "#f2c56f",
		"sac" => "#aac19f",
		_ => "#536961"
	};

	public static bool Build( GameObject mount, KitItem item )
	{
		if ( item.ModelAsset is not null )
		{
			var model = item.ModelAsset();
			if ( model is null || model.IsError )
				return false;

			var part = new GameObject( mount, true, item.Name );
			var bounds = model.Bounds;
			var size = bounds.Size;
			var scale = item.Size / Math.Max( 1, Math.Max( size.x, Math.Max( size.y, size.z ) ) );
			part.LocalScale = Vector3.One * scale;
			part.LocalPosition = -bounds.Center * scale;
			part.Components.Create<ModelRenderer>().Model = model;
			return true;
		}

		var parts = DoorKeys.IsKey( item.Id ) ? DoorKeyParts : PartsFor( item.Id );
		foreach ( var part in parts )
		{
			var child = new GameObject( mount, true, part.Name );
			child.LocalPosition = part.Position;
			child.LocalRotation = Rotation.From( part.Angles );
			child.LocalScale = part.Size;
			var renderer = child.Components.Create<ModelRenderer>();
			renderer.Model = MeshFor( part.Shape );
			renderer.Tint = Color.Parse( part.Tint ) ?? Color.White;
		}
		return parts.Length > 0;
	}

	[SkipHotload]
	private static readonly Part[] DoorKeyParts =
	[
		Ring( "Anneau", 1.6f, 0, 0, 1.3f, 1.3f, 0.4f, Steel ),
		Case( "Tête de clé", 0.5f, 0, 0, 1.2f, 1.0f, 0.22f, "#c9a24a" ),
		Case( "Tige", -1.0f, 0, 0, 2.2f, 0.32f, 0.16f, "#c9a24a" ),
		Case( "Dents", -1.6f, -0.3f, 0, 0.9f, 0.35f, 0.16f, "#c9a24a" )
	];

	private static Part[] PartsFor( string id ) => id switch
	{
		"radio" =>
		[
			Case( "Boîtier", 0, 0, 0, 1.65f, 2.6f, 5.2f, Charcoal ),
			Case( "Dalle d’affichage", 0.83f, 0, 1.17f, 0.12f, 1.85f, 0.87f, "#87b58d" ),
			Case( "Grille du haut-parleur", 0.86f, 0, -0.75f, 0.15f, 1.77f, 1.25f, Graphite ),
			Case( "Bouton latéral", 0.25f, 1.34f, 0.55f, 0.64f, 0.16f, 1.26f, "#b48a50" ),
			Round( "Antenne", 0, -0.88f, 3.94f, 0.44f, 0.44f, 2.95f, Charcoal ),
			Round( "Molette", 0, 0.77f, 2.76f, 0.63f, 0.63f, 0.60f, Graphite )
		],
		"soins" =>
		[
			Case( "Mallette souple", 0, 0, 0, 8.7f, 5.5f, 2.8f, "#a83246" ),
			Case( "Couture périphérique", 0, 0, 0.35f, 8.8f, 5.6f, 0.17f, Charcoal ),
			Case( "Poignée", 0, -3.1f, 0, 3.3f, 0.79f, 0.59f, Charcoal ),
			Case( "Bande horizontale", 0, 0, 1.42f, 2.8f, 0.73f, 0.06f, Paper ),
			Case( "Bande verticale", 0, 0, 1.42f, 0.73f, 2.8f, 0.06f, Paper )
		],
		"carnet" => Book( "#8b5a40", false ),
		"commandes" => Book( "#33644d", true ),
		"telephone" =>
		[
			Case( "Châssis", 0, 0, 0, 5.7f, 2.76f, 0.40f, Charcoal ),
			Case( "Écran", 0.08f, 0, 0.21f, 5.12f, 2.44f, 0.07f, "#47718a" ),
			Case( "Barre d’état", 2.16f, 0, 0.253f, 0.24f, 1.58f, 0.026f, "#9bb6c3" ),
			Case( "Bloc caméra", -1.96f, 0.71f, -0.23f, 0.87f, 0.86f, 0.14f, Graphite ),
			Round( "Objectif", -1.95f, 0.71f, -0.32f, 0.44f, 0.44f, 0.08f, "#131e2a" )
		],
		"carte_service" =>
		[
			Case( "Porte-carte rigide", 0, 0, 0, 3.7f, 2.6f, 0.23f, "#244c69" ),
			Case( "Carte officielle", 0, 0, 0.12f, 3.23f, 2.12f, 0.04f, Paper ),
			Case( "Photo", 0, -0.53f, 0.15f, 1.32f, 0.72f, 0.024f, "#7d9bac" ),
			Case( "Bande d’identification", 0.76f, 0.49f, 0.15f, 0.28f, 0.85f, 0.024f, "#294d68" ),
			Ring( "Attache du porte-carte", 1.94f, 0, 0, 0.48f, 0.48f, 0.36f, Steel )
		],
		"documents" =>
		[
			Case( "Boîtier en cuir", 0, 0, 0, 10.2f, 7.2f, 2.35f, "#705139" ),
			Case( "Tranche du rabat", 0, 0, 0.65f, 10.3f, 7.25f, 0.20f, "#483828" ),
			Case( "Poignée", 0, -4.05f, 0.18f, 4.1f, 1.03f, 0.56f, Charcoal ),
			Case( "Fermoir gauche", -2.57f, -3.65f, 0.57f, 0.84f, 0.25f, 0.75f, "#b89b58" ),
			Case( "Fermoir droit", 2.57f, -3.65f, 0.57f, 0.84f, 0.25f, 0.75f, "#b89b58" )
		],
		"sac" =>
		[
			Case( "Corps du sac", 0, 0, 0, 12.5f, 6.7f, 5.2f, "#424c43" ),
			Round( "Bout gauche", -6.1f, 0, 0, 6.3f, 4.9f, 0.75f, "#343d37", 90 ),
			Round( "Bout droit", 6.1f, 0, 0, 6.3f, 4.9f, 0.75f, "#343d37", 90 ),
			Case( "Fermeture", 0, 0, 2.56f, 10.8f, 0.4f, 0.13f, Charcoal ),
			Case( "Poignée", 0, 0, 3.2f, 4.6f, 0.68f, 0.6f, Charcoal ),
			Case( "Attache gauche", -2.2f, 0, 2.85f, 0.45f, 0.68f, 0.62f, Charcoal ),
			Case( "Attache droite", 2.2f, 0, 2.85f, 0.45f, 0.68f, 0.62f, Charcoal )
		],
		"bordereau" =>
		[
			Case( "Planchette", 0, 0, 0, 9.0f, 5.8f, 0.38f, "#886b49" ),
			Case( "Feuille de tournée", 0.03f, 0, 0.22f, 8.22f, 5.02f, 0.06f, Paper ),
			Case( "Pince métallique", 3.43f, 0, 0.37f, 0.95f, 2.70f, 0.27f, Steel ),
			Case( "Titre du formulaire", 2.32f, -0.32f, 0.26f, 0.21f, 3.92f, 0.025f, "#49677e" ),
			Case( "Ligne de formulaire", 1.18f, 0, 0.26f, 0.075f, 4.12f, 0.025f, Ink ),
			Case( "Ligne de formulaire", 0.20f, 0, 0.26f, 0.075f, 4.12f, 0.025f, Ink ),
			Case( "Ligne de formulaire", -0.80f, 0, 0.26f, 0.075f, 4.12f, 0.025f, Ink ),
			Case( "Ligne de formulaire", -1.80f, 0, 0.26f, 0.075f, 4.12f, 0.025f, Ink ),
			Case( "Bande du code colis", -3.02f, 0.76f, 0.26f, 0.43f, 2.58f, 0.025f, Graphite )
		],
		"cles" =>
		[
			Ring( "Anneau", 1.14f, 0, 0, 1.24f, 1.24f, 0.55f, Steel ),
			Case( "Coque de télécommande", -0.25f, 0.37f, 0.06f, 2.58f, 1.25f, 0.46f, Charcoal, 18 ),
			Case( "Bouton de verrouillage", -0.22f, 0.40f, 0.31f, 0.58f, 0.58f, 0.07f, Graphite, 18 ),
			Case( "Panneton", -0.59f, -0.53f, -0.07f, 2.18f, 0.50f, 0.17f, Steel, -18 ),
			Case( "Dents de clé", -1.48f, -0.61f, -0.07f, 0.49f, 0.31f, 0.17f, Steel, -18 )
		],
		"sangle" =>
		[
			Ring( "Rouleau textile", 0, 0, 0, 5.2f, 5.2f, 5.0f, "#cb7429" ),
			Ring( "Spire extérieure", 0, 0, 0.46f, 5.12f, 5.12f, 1.38f, "#e29c3b" ),
			Ring( "Spire inférieure", 0, 0, -0.46f, 5.12f, 5.12f, 1.38f, "#9d502a" ),
			Case( "Extrémité de sangle", 0, -2.45f, 0.35f, 3.8f, 0.45f, 0.39f, "#e29c3b", -17 ),
			Ring( "Boucle métallique", -2.60f, -2.45f, 0.43f, 1.64f, 1.25f, 0.68f, Steel )
		],
		_ => []
	};

	private static Part[] Book( string cover, bool order ) =>
	[
		Case( "Couverture inférieure", 0, 0, -0.32f, 6.2f, 4.0f, 0.18f, cover ),
		Case( "Bloc de feuilles", 0, 0.07f, 0, 5.88f, 3.68f, 0.58f, Paper ),
		Case( "Couverture supérieure", 0, 0, 0.32f, 6.2f, 4.0f, 0.18f, cover ),
		Case( "Dos relié", 0, -1.90f, 0, 6.26f, 0.42f, 0.66f, cover ),
		Case( "Étiquette", order ? 1.20f : 0, 0.14f, 0.426f, 1.65f, 2.02f, 0.03f, Paper ),
		Case( "Liseré", order ? 1.20f : 0, 0.14f, 0.45f, 0.10f, 1.54f, 0.024f, Ink )
	];

	private static Part Case( string name, float x, float y, float z, float w, float d, float h, string tint, float yaw = 0 ) =>
		new( name, Shape.Case, new Vector3( x, y, z ), new Vector3( w, d, h ), tint, new Angles( 0, yaw, 0 ) );

	private static Part Round( string name, float x, float y, float z, float w, float d, float h, string tint, float pitch = 0 ) =>
		new( name, Shape.Cylinder, new Vector3( x, y, z ), new Vector3( w, d, h ), tint, new Angles( pitch, 0, 0 ) );

	private static Part Ring( string name, float x, float y, float z, float w, float d, float h, string tint ) =>
		new( name, Shape.Ring, new Vector3( x, y, z ), new Vector3( w, d, h ), tint, default );

	private static Model MeshFor( Shape shape )
	{
		if ( ShapeModels.TryGetValue( shape, out var cached ) && cached.IsValid && !cached.IsError )
			return cached;

		var buffer = new VertexBuffer();
		buffer.Init( true );
		if ( shape == Shape.Ring )
			AddRing( buffer );
		else
			AddCase( buffer, shape == Shape.Cylinder );

		var mesh = new Mesh { Material = Material.Load( "materials/dev/reflectivity_50b.vmat" ) };
		mesh.CreateBuffers( buffer, true );
		var model = Model.Builder.WithName( $"darkrp_gear_{shape}" ).AddMesh( mesh ).Create();
		ShapeModels[shape] = model;
		return model;
	}

	private static void AddCase( VertexBuffer buffer, bool cylinder )
	{
		Vector3[] corners =
		[
			new( .5f, .37f, 0 ), new( .37f, .5f, 0 ), new( -.37f, .5f, 0 ), new( -.5f, .37f, 0 ),
			new( -.5f, -.37f, 0 ), new( -.37f, -.5f, 0 ), new( .37f, -.5f, 0 ), new( .5f, -.37f, 0 )
		];
		var outline = cylinder
			? Enumerable.Range( 0, 20 ).Select( i => Circle( MathF.Tau * i / 20, .5f, 0 ) ).ToArray()
			: corners;
		var rings = new[] { (Scale: .88f, Z: -.5f), (Scale: 1f, Z: -.39f), (Scale: 1f, Z: .39f), (Scale: .88f, Z: .5f) };
		for ( int i = 0; i < outline.Length; i++ )
		{
			var a = outline[i];
			var b = outline[(i + 1) % outline.Length];
			for ( int j = 0; j < rings.Length - 1; j++ )
			{
				var low = rings[j];
				var high = rings[j + 1];
				buffer.AddQuad( (b * low.Scale).WithZ( low.Z ), (a * low.Scale).WithZ( low.Z ),
					(a * high.Scale).WithZ( high.Z ), (b * high.Scale).WithZ( high.Z ) );
			}
			AddTriangle( buffer, new Vector3( 0, 0, .5f ), (a * .88f).WithZ( .5f ), (b * .88f).WithZ( .5f ), Vector3.Up );
			AddTriangle( buffer, new Vector3( 0, 0, -.5f ), (b * .88f).WithZ( -.5f ), (a * .88f).WithZ( -.5f ), Vector3.Down );
		}
	}

	private static void AddRing( VertexBuffer buffer )
	{
		const int sides = 24;
		const int profile = 8;
		Vector3 Point( int side, int section )
		{
			var angle = MathF.Tau * section / profile;
			return Circle( MathF.Tau * side / sides, .42f + .08f * MathF.Cos( angle ), .18f * MathF.Sin( angle ) );
		}

		for ( int side = 0; side < sides; side++ )
		for ( int section = 0; section < profile; section++ )
			buffer.AddQuad( Point( side + 1, section ), Point( side, section ), Point( side, section + 1 ), Point( side + 1, section + 1 ) );
	}

	private static Vector3 Circle( float angle, float radius, float height ) =>
		new( MathF.Cos( angle ) * radius, MathF.Sin( angle ) * radius, height );

	private static void AddTriangle( VertexBuffer buffer, Vector3 a, Vector3 b, Vector3 c, Vector3 normal )
	{
		var tangent = Vector3.Forward;
		buffer.AddTriangle( new Vertex( a, normal, tangent, new Vector4( .5f, .5f, 0, 0 ) ),
			new Vertex( b, normal, tangent, new Vector4( b.x + .5f, b.y + .5f, 0, 0 ) ),
			new Vertex( c, normal, tangent, new Vector4( c.x + .5f, c.y + .5f, 0, 0 ) ) );
	}
}
