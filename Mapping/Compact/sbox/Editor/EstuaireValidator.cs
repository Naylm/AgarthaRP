using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.Json;
using Editor;
using Sandbox;

/// <summary>
/// Validateur de la carte Estuaire, exécuté dans l'éditeur sur la scène réellement chargée.
/// Contrôles (règles de Melvin, 19/12/2026) :
///  1. objets flottants (bas à plus de 2 u au-dessus du sol réel) et anormalement enterrés ;
///  2. chevauchements d'emprises : bâtiment/bâtiment, arbre/bâtiment (tronc à moins de 3 m d'une façade,
///     feuillage au-dessus d'un toit), clôture/bâtiment ;
///  3. végétation posée sur l'eau ou sur une route ;
///  4. bâtiments sans accès à une rue ou à un trottoir.
/// Lancement : menu Editor > Estuaire > Valider la carte, ou en créant le fichier « estuaire_validate.request »
/// à la racine du projet (le validateur le détecte, s'exécute et le supprime).
/// Résultat : estuaire_validation.txt (résumé) et estuaire_validation.csv (toutes les anomalies) à la racine du projet.
/// Les emprises des bâtiments générés, l'eau, les routes et les trottoirs viennent de estuaire_validation_data.json
/// (coordonnées du plan, en mètres), écrit par le générateur.
/// </summary>
public static class EstuaireValidator
{
	const float U = 39.37f;
	static int frame;

	[Menu( "Editor", "Estuaire/Valider la carte" )]
	public static void RunFromMenu() => Run();

	[EditorEvent.Frame]
	public static void Poll()
	{
		if ( views.Count > 0 )
		{
			try { CaptureStep( Project.Current?.GetRootPath() ); }
			catch ( Exception e ) { views.Clear(); Log.Warning( $"Captures Estuaire : {e.Message}" ); }
			return;
		}
		if ( ++frame % 120 != 0 ) return;
		try
		{
			var root = Project.Current?.GetRootPath();
			if ( root is null ) return;
			var req = Path.Combine( root, "estuaire_validate.request" );
			if ( !File.Exists( req ) ) return;
			var lines = File.ReadAllLines( req );
			File.Delete( req );
			if ( lines.Length > 0 && lines[0].StartsWith( "probe" ) ) Probe( root, lines.Skip( 1 ).ToArray() );
			else if ( lines.Length > 0 && lines[0].StartsWith( "reload" ) ) Reload( root );
			else if ( lines.Length > 0 && lines[0].StartsWith( "bounds" ) ) Bounds( root );
			else if ( lines.Length > 0 && lines[0].StartsWith( "capture" ) ) Capture( lines.Skip( 1 ).ToArray() );
			else Run();
		}
		catch ( Exception e ) { Log.Warning( $"Validateur Estuaire : {e.Message}" ); }
	}

	// ---------- géométrie 2D (plan, mètres) ----------
	record struct P( float X, float Y );
	sealed class Poly { public List<P> Ext = new(); public List<List<P>> Holes = new(); public float X0, Y0, X1, Y1; }
	sealed class Bld { public string Name, Kind; public P[] C; public float Top; public P? Door; public float X0, Y0, X1, Y1; public GameObject Go; }

	static bool InRing( List<P> r, P p )
	{
		bool c = false;
		for ( int i = 0, j = r.Count - 1; i < r.Count; j = i++ )
			if ( (r[i].Y > p.Y) != (r[j].Y > p.Y) && p.X < (r[j].X - r[i].X) * (p.Y - r[i].Y) / (r[j].Y - r[i].Y) + r[i].X ) c = !c;
		return c;
	}
	static bool InPoly( Poly q, P p ) => p.X >= q.X0 && p.X <= q.X1 && p.Y >= q.Y0 && p.Y <= q.Y1 && InRing( q.Ext, p ) && !q.Holes.Any( h => InRing( h, p ) );
	static float SegDist( P p, P a, P b )
	{
		float dx = b.X - a.X, dy = b.Y - a.Y, l = dx * dx + dy * dy;
		float t = l > 0 ? Math.Clamp( ((p.X - a.X) * dx + (p.Y - a.Y) * dy) / l, 0, 1 ) : 0;
		float ex = a.X + t * dx - p.X, ey = a.Y + t * dy - p.Y;
		return MathF.Sqrt( ex * ex + ey * ey );
	}
	static float RingDist( IList<P> r, P p )
	{
		float m = float.MaxValue;
		for ( int i = 0, j = r.Count - 1; i < r.Count; j = i++ ) m = Math.Min( m, SegDist( p, r[j], r[i] ) );
		return m;
	}
	static float PolyDist( List<Poly> ps, P p, float max )
	{
		float best = float.MaxValue;
		foreach ( var q in ps )
		{
			if ( p.X < q.X0 - max || p.X > q.X1 + max || p.Y < q.Y0 - max || p.Y > q.Y1 + max ) continue;
			if ( InPoly( q, p ) ) return 0;
			best = Math.Min( best, RingDist( q.Ext, p ) );
			foreach ( var h in q.Holes ) best = Math.Min( best, RingDist( h, p ) );
		}
		return best;
	}
	static bool ConvexOverlap( P[] a, P[] b, float shrink )
	{
		foreach ( var poly in new[] { a, b } )
			for ( int i = 0; i < poly.Length; i++ )
			{
				var p1 = poly[i]; var p2 = poly[(i + 1) % poly.Length];
				float nx = p2.Y - p1.Y, ny = p1.X - p2.X, l = MathF.Sqrt( nx * nx + ny * ny );
				if ( l < 1e-5f ) continue;
				nx /= l; ny /= l;
				float amin = a.Min( q => q.X * nx + q.Y * ny ), amax = a.Max( q => q.X * nx + q.Y * ny );
				float bmin = b.Min( q => q.X * nx + q.Y * ny ), bmax = b.Max( q => q.X * nx + q.Y * ny );
				if ( amax - shrink <= bmin || bmax - shrink <= amin ) return false;
			}
		return true;
	}
	static float ConvexDist( P[] c, P p )
	{
		if ( InRing( c.ToList(), p ) ) return 0;
		return RingDist( c, p );
	}

	static List<Poly> ReadPolys( JsonElement arr )
	{
		var list = new List<Poly>();
		foreach ( var e in arr.EnumerateArray() )
		{
			var q = new Poly();
			foreach ( var v in e.GetProperty( "ext" ).EnumerateArray() ) q.Ext.Add( new P( v[0].GetSingle(), v[1].GetSingle() ) );
			foreach ( var h in e.GetProperty( "holes" ).EnumerateArray() ) q.Holes.Add( h.EnumerateArray().Select( v => new P( v[0].GetSingle(), v[1].GetSingle() ) ).ToList() );
			q.X0 = q.Ext.Min( v => v.X ); q.X1 = q.Ext.Max( v => v.X ); q.Y0 = q.Ext.Min( v => v.Y ); q.Y1 = q.Ext.Max( v => v.Y );
			list.Add( q );
		}
		return list;
	}

	static bool IsVegetation( string k ) => k is not null && (IsTree( k ) || k.Contains( "bush" ) || k.Contains( "shrub" ) || k.Contains( "flower" )
		|| k.Contains( "grass" ) || k.Contains( "fern" ) || k.Contains( "oak" ) || k.Contains( "pine" ) || k.Contains( "birch" ) || k.Contains( "beech" )
		|| k.Contains( "plant" ) || k.Contains( "leaves" ) || k.Contains( "ivy" ) || k.Contains( "weed" ));
	static bool IsTree( string k ) => k is not null && (k.StartsWith( "tree_" ) || k.Contains( "_tree" ) || k.StartsWith( "vista_oak" ));
	static bool IsCatalogueBuilding( string k ) => k is not null && (k.StartsWith( "suburb_block" ) || k.StartsWith( "terrace_houses" )
		|| k.StartsWith( "vista_farm_building" ) || k == "vista_farm_silo" || k == "nvbistro" || k == "construct_flats_vista_01" || k == "suburb_shed");
	static bool IsFence( string k ) => k is not null && (k.Contains( "fence" ) || k.StartsWith( "suburb_wall" ) || k.StartsWith( "suburb_hedge" ) || k.Contains( "farm_wall" ));
	static bool WallMounted( string k ) => k is "wall_letter_box_body" or "gdfrsign" or "old_window" or "azka_traffic_light"
		|| (k?.StartsWith( "windowframe" ) ?? false) || (k?.Contains( "door_frame" ) ?? false) || (k?.StartsWith( "doorframe" ) ?? false);

	/// <summary>Recharge estuaire.scene depuis le disque dans la session active, si elle n'a pas de modifications non enregistrées.</summary>
	static void Reload( string root )
	{
		var s = SceneEditorSession.Active;
		string msg;
		if ( s?.Scene is null ) msg = "aucune session";
		else if ( s.HasUnsavedChanges ) msg = "modifications non enregistrees : rechargement annule";
		else
		{
			s.Scene.LoadFromFile( "scenes/estuaire.scene" );
			msg = $"recharge ok : {s.Scene.GetAllObjects( true ).Count()} objets";
		}
		File.WriteAllText( Path.Combine( root, "estuaire_reload.txt" ), msg );
	}

	/// <summary>Dimensions des modèles du catalogue (en mètres, échelle 1) : rayon de couronne et hauteur, pour le générateur.</summary>
	static void Bounds( string root )
	{
		var scene = SceneEditorSession.Active?.Scene;
		if ( scene is null ) return;
		var sb = new StringBuilder( "kind;minx;miny;minz;maxx;maxy;maxz\n" );
		var inv = System.Globalization.CultureInfo.InvariantCulture;
		foreach ( var g in scene.GetAllComponents<EstuaireCloudProp>().GroupBy( p => p.Kind ) )
		{
			var m = g.First().GetComponent<ModelRenderer>()?.Model;
			if ( m is null || m.IsError ) continue;
			var b = m.Bounds;
			sb.AppendLine( string.Join( ";", new[] { g.Key, (b.Mins.x / U).ToString( "F2", inv ), (b.Mins.y / U).ToString( "F2", inv ), (b.Mins.z / U).ToString( "F2", inv ),
				(b.Maxs.x / U).ToString( "F2", inv ), (b.Maxs.y / U).ToString( "F2", inv ), (b.Maxs.z / U).ToString( "F2", inv ) } ) );
		}
		File.WriteAllText( Path.Combine( root, "estuaire_bounds.csv" ), sb.ToString() );
	}

	/// <summary>Sonde : pour chaque point du plan (x y en mètres), liste les surfaces touchées par un rayon vertical.</summary>
	static void Probe( string root, string[] pts )
	{
		var scene = SceneEditorSession.Active?.Scene;
		var anchor = scene?.GetAllObjects( true ).FirstOrDefault( g => g.Name.StartsWith( "Ancrage Estuaire" ) );
		if ( anchor is null ) return;
		var sb = new StringBuilder();
		sb.AppendLine( $"anchor pos {anchor.WorldPosition} rot {anchor.WorldRotation.Angles()} scale {anchor.WorldScale}" );
		foreach ( var l in pts )
		{
			var a = l.Split( ' ', StringSplitOptions.RemoveEmptyEntries );
			if ( a.Length < 2 ) continue;
			float x = float.Parse( a[0], System.Globalization.CultureInfo.InvariantCulture ), y = float.Parse( a[1], System.Globalization.CultureInfo.InvariantCulture );
			var top = anchor.WorldTransform.PointToWorld( new Vector3( x * U, y * U, 4000 ) );
			var bot = anchor.WorldTransform.PointToWorld( new Vector3( x * U, y * U, -1000 ) );
			sb.AppendLine( $"point {x} {y} -> monde {top.x:F0} {top.y:F0}" );
			foreach ( var tr in scene.Trace.Ray( top, bot ).RunAll() )
				sb.AppendLine( $"   hit z={tr.EndPosition.z / U:F2} m  obj={tr.GameObject?.Name}" );
			var r = scene.Trace.Ray( top, bot ).UseRenderMeshes( true ).UsePhysicsWorld( false ).Run();
			sb.AppendLine( $"   rendu z={r.EndPosition.z / U:F2} m obj={r.GameObject?.Name} hit={r.Hit}" );
		}
		File.WriteAllText( Path.Combine( root, "estuaire_probe.txt" ), sb.ToString() );
	}

	// ---------- captures ----------
	static readonly Queue<string[]> views = new();
	static StringBuilder shotLog;
	static GameObject shotGo;
	static Bitmap shotBmp;
	static int shotStep;

	/// <summary>
	/// Captures de contrôle rendues par le moteur, sans toucher à l'écran. Une ligne par vue :
	/// nom x y z cx cy cz [champ] [heure] (plan, en mètres). Fichiers : estuaire_captures/nom.png.
	/// Chaque vue s'étale sur plusieurs images : les lumières, l'occlusion et l'exposition ont le temps de se stabiliser.
	/// </summary>
	static void Capture( string[] lines )
	{
		foreach ( var l in lines )
		{
			var a = l.Split( ' ', StringSplitOptions.RemoveEmptyEntries );
			if ( a.Length >= 7 ) views.Enqueue( a );
		}
		shotLog = new StringBuilder();
		shotStep = 0;
	}

	static void CaptureStep( string root )
	{
		var scene = SceneEditorSession.Active?.Scene;
		var anchor = scene?.GetAllObjects( true ).FirstOrDefault( g => g.Name.StartsWith( "Ancrage Estuaire" ) );
		if ( anchor is null ) { views.Clear(); return; }
		var cycle = scene.GetAllComponents<EstuaireDayNight>().FirstOrDefault();
		var a = views.Peek();
		float F( int i ) => float.Parse( a[i], System.Globalization.CultureInfo.InvariantCulture );
		using ( scene.Push() )
		{
			if ( !shotGo.IsValid() )
			{
				shotGo = new GameObject( true, "Caméra de contrôle" ) { Flags = GameObjectFlags.NotSaved | GameObjectFlags.Hidden };
				var c = shotGo.AddComponent<CameraComponent>();
				c.IsMainCamera = false; c.ZNear = 4; c.ZFar = 150000; c.EnablePostProcessing = true;
				shotGo.AddComponent<AmbientOcclusion>().Radius = 96;
				shotGo.AddComponent<Tonemapping>();
				shotBmp = new Bitmap( 1600, 900 );
			}
			var cam = shotGo.GetComponent<CameraComponent>();
			if ( shotStep == 0 )
			{
				var from = anchor.WorldTransform.PointToWorld( new Vector3( F( 1 ), F( 2 ), F( 3 ) ) * U );
				var to = anchor.WorldTransform.PointToWorld( new Vector3( F( 4 ), F( 5 ), F( 6 ) ) * U );
				cam.FieldOfView = a.Length > 7 ? F( 7 ) : 70;
				shotGo.WorldPosition = from;
				shotGo.WorldRotation = Rotation.LookAt( to - from );
				cycle?.Apply( a.Length > 8 ? F( 8 ) : 11 );
			}
			if ( ++shotStep > 6 ) cam.RenderToBitmap( shotBmp );
			if ( shotStep < 30 ) return;
			var dir = Path.Combine( root, "estuaire_captures" );
			Directory.CreateDirectory( dir );
			File.WriteAllBytes( Path.Combine( dir, a[0] + ".png" ), shotBmp.ToPng() );
			shotLog.AppendLine( $"{a[0]} ok" );
			views.Dequeue(); shotStep = 0;
			if ( views.Count > 0 ) return;
			shotGo.Destroy(); shotGo = null;
			cycle?.Apply( 10 );
			File.WriteAllText( Path.Combine( root, "estuaire_captures.txt" ), shotLog.ToString() );
		}
	}

	public static void Run()
	{
		var scene = SceneEditorSession.Active?.Scene;
		var root = Project.Current?.GetRootPath();
		if ( scene is null || root is null ) { Log.Warning( "Validateur Estuaire : aucune scène ouverte." ); return; }
		var anchor = scene.GetAllObjects( true ).FirstOrDefault( g => g.Name.StartsWith( "Ancrage Estuaire" ) );
		if ( anchor is null ) { Log.Warning( "Validateur Estuaire : ancrage introuvable (ce n'est pas la scène Estuaire ?)" ); return; }
		var dataPath = Path.Combine( root, "estuaire_validation_data.json" );
		if ( !File.Exists( dataPath ) ) { Log.Warning( $"Validateur Estuaire : {dataPath} manquant." ); return; }
		using var doc = JsonDocument.Parse( File.ReadAllText( dataPath ) );
		var water = ReadPolys( doc.RootElement.GetProperty( "water" ) );
		var roads = ReadPolys( doc.RootElement.GetProperty( "roads" ) );
		var walks = ReadPolys( doc.RootElement.GetProperty( "walks" ) );

		P Plan( Vector3 w ) { var l = anchor.WorldTransform.PointToLocal( w ); return new P( l.x / U, l.y / U ); }

		var blds = new List<Bld>();
		foreach ( var b in doc.RootElement.GetProperty( "buildings" ).EnumerateArray() )
		{
			float x = b.GetProperty( "x" ).GetSingle(), y = b.GetProperty( "y" ).GetSingle(), r = b.GetProperty( "rot" ).GetSingle();
			float hw = b.GetProperty( "w" ).GetSingle() / 2, hd = b.GetProperty( "d" ).GetSingle() / 2;
			float c = MathF.Cos( r ), s = MathF.Sin( r );
			var pts = new[] { (-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd) }.Select( t => new P( x + c * t.Item1 - s * t.Item2, y + s * t.Item1 + c * t.Item2 ) ).ToArray();
			P? door = b.TryGetProperty( "door", out var dd ) ? new P( dd[0].GetSingle(), dd[1].GetSingle() ) : null;
			blds.Add( new Bld { Name = b.GetProperty( "name" ).GetString(), Kind = b.GetProperty( "kind" ).GetString(), C = pts, Top = b.GetProperty( "z1" ).GetSingle(), Door = door } );
		}

		var props = scene.GetAllComponents<EstuaireCloudProp>().Where( p => p.GameObject.Enabled ).ToList();
		var rows = new List<string> { "categorie;objet;x_m;y_m;valeur;detail" };
		var counts = new SortedDictionary<string, int>();
		void Flag( string cat, string name, P at, float val, string detail )
		{
			counts[cat] = counts.GetValueOrDefault( cat ) + 1;
			rows.Add( $"{cat};{name};{at.X:F1};{at.Y:F1};{val:F2};{detail}" );
		}

		// bâtiments du catalogue : emprise orientée tirée des bornes du modèle
		foreach ( var p in props.Where( p => IsCatalogueBuilding( p.Kind ) ) )
		{
			var mr = p.GetComponent<ModelRenderer>();
			if ( mr?.Model is null || mr.Model.IsError ) continue;
			var lb = mr.Model.Bounds; var tf = p.GameObject.WorldTransform;
			var pts = new[] { (lb.Mins.x, lb.Mins.y), (lb.Maxs.x, lb.Mins.y), (lb.Maxs.x, lb.Maxs.y), (lb.Mins.x, lb.Maxs.y) }
				.Select( t => Plan( tf.PointToWorld( new Vector3( t.Item1, t.Item2, 0 ) ) ) ).ToArray();
			blds.Add( new Bld { Name = p.Kind, Kind = "catalogue", C = pts, Top = p.GameObject.GetBounds().Maxs.z / U, Go = p.GameObject } );
		}
		foreach ( var b in blds ) { b.X0 = b.C.Min( q => q.X ); b.X1 = b.C.Max( q => q.X ); b.Y0 = b.C.Min( q => q.Y ); b.Y1 = b.C.Max( q => q.Y ); }
		// grille 50 m pour les recherches de voisinage
		var grid = new Dictionary<(int, int), List<Bld>>();
		foreach ( var b in blds )
			for ( int i = (int)MathF.Floor( b.X0 / 50 ); i <= (int)MathF.Floor( b.X1 / 50 ); i++ )
				for ( int j = (int)MathF.Floor( b.Y0 / 50 ); j <= (int)MathF.Floor( b.Y1 / 50 ); j++ )
				{ if ( !grid.TryGetValue( (i, j), out var l ) ) grid[(i, j)] = l = new(); l.Add( b ); }
		IEnumerable<Bld> Near( float x0, float y0, float x1, float y1 )
		{
			var seen = new HashSet<Bld>();
			for ( int i = (int)MathF.Floor( x0 / 50 ); i <= (int)MathF.Floor( x1 / 50 ); i++ )
				for ( int j = (int)MathF.Floor( y0 / 50 ); j <= (int)MathF.Floor( y1 / 50 ); j++ )
					if ( grid.TryGetValue( (i, j), out var l ) ) foreach ( var b in l ) if ( seen.Add( b ) ) yield return b;
		}

		// 1. sol : flottants et enterrés
		foreach ( var p in props )
		{
			if ( WallMounted( p.Kind ) || p.TargetWidth > 0 ) continue;
			var go = p.GameObject; var pos = go.WorldPosition;
			var tr = scene.Trace.Ray( pos + Vector3.Up * 3000f, pos - Vector3.Up * 6000f ).WithTag( "world" ).IgnoreGameObjectHierarchy( go ).Run();
			var at = Plan( pos );
			if ( !tr.Hit ) { Flag( "sans_sol", p.Kind, at, 0, "aucun sol sous l'objet" ); continue; }
			float bottom = Math.Min( pos.z, go.GetBounds().Mins.z );
			float gap = bottom - tr.EndPosition.z;
			if ( gap > 2f ) Flag( "flottant", p.Kind, at, gap, $"{gap:F0} u au-dessus du sol" );
			float bury = tr.EndPosition.z - pos.z;
			float lim = IsCatalogueBuilding( p.Kind ) ? 24f : IsVegetation( p.Kind ) ? 40f : 12f;
			if ( bury > lim ) Flag( "enterre", p.Kind, at, bury, $"pied {bury:F0} u sous le sol" );
		}

		// 2. chevauchements
		for ( int i = 0; i < blds.Count; i++ )
			foreach ( var o in Near( blds[i].X0, blds[i].Y0, blds[i].X1, blds[i].Y1 ) )
			{
				int j = blds.IndexOf( o );
				if ( j <= i ) continue;
				if ( ConvexOverlap( blds[i].C, o.C, .15f ) ) Flag( "batiment_batiment", $"{blds[i].Name} / {o.Name}", blds[i].C[0], 0, "emprises qui se chevauchent" );
			}
		foreach ( var p in props )
		{
			var go = p.GameObject; var at = Plan( go.WorldPosition );
			if ( IsTree( p.Kind ) )
			{
				var wb = go.GetBounds();
				var a0 = Plan( wb.Mins ); var a1 = Plan( wb.Maxs );
				float fx0 = Math.Min( a0.X, a1.X ), fx1 = Math.Max( a0.X, a1.X ), fy0 = Math.Min( a0.Y, a1.Y ), fy1 = Math.Max( a0.Y, a1.Y );
				foreach ( var b in Near( at.X - 4, at.Y - 4, at.X + 4, at.Y + 4 ) )
				{
					float dist = ConvexDist( b.C, at );
					if ( dist < 3f ) { Flag( "arbre_facade", $"{p.Kind} / {b.Name}", at, dist, $"tronc à {dist:F1} m de la façade (min 3 m)" ); break; }
				}
				// couronne : cercle de 85 % de la demi-largeur du modèle (à l'échelle), centré sur le tronc
				var mr0 = p.GetComponent<ModelRenderer>();
				var mb = (mr0?.Model is null || mr0.Model.IsError) ? new BBox( Vector3.Zero, Vector3.Zero ) : mr0.Model.Bounds; float sc = go.WorldScale.x;
				float R = .85f * sc * new[] { -mb.Mins.x, mb.Maxs.x, -mb.Mins.y, mb.Maxs.y }.Max() / U;
				if ( R > 0 ) foreach ( var b in Near( at.X - R, at.Y - R, at.X + R, at.Y + R ) )
				{
					if ( wb.Maxs.z / U < b.Top - 1 ) continue;
					if ( ConvexDist( b.C, at ) < R ) { Flag( "feuillage_toit", $"{p.Kind} / {b.Name}", at, R, $"couronne de {R:F1} m au-dessus d'un toit" ); break; }
				}
			}
			if ( IsFence( p.Kind ) )
			{
				var mr = p.GetComponent<ModelRenderer>();
				if ( mr?.Model is null || mr.Model.IsError ) continue;
				var lb = mr.Model.Bounds; var tf = go.WorldTransform;
				var c = new[] { (lb.Mins.x, lb.Mins.y), (lb.Maxs.x, lb.Mins.y), (lb.Maxs.x, lb.Maxs.y), (lb.Mins.x, lb.Maxs.y) }
					.Select( t => Plan( tf.PointToWorld( new Vector3( t.Item1, t.Item2, 0 ) ) ) ).ToArray();
				foreach ( var b in Near( c.Min( q => q.X ), c.Min( q => q.Y ), c.Max( q => q.X ), c.Max( q => q.Y ) ) )
					if ( b.Go != go && ConvexOverlap( c, b.C, .1f ) ) { Flag( "cloture_batiment", $"{p.Kind} / {b.Name}", at, 0, "clôture dans un bâtiment" ); break; }
			}
			// 3. végétation sur l'eau ou sur une route
			if ( IsVegetation( p.Kind ) )
			{
				if ( water.Any( q => InPoly( q, at ) ) ) Flag( "vegetation_eau", p.Kind, at, 0, "posée sur l'eau" );
				else if ( roads.Any( q => InPoly( q, at ) ) ) Flag( "vegetation_route", p.Kind, at, 0, "posée sur une route" );
			}
		}
		// 4. accès
		foreach ( var b in blds )
		{
			float d;
			if ( b.Door is P dp ) d = Math.Min( PolyDist( roads, dp, 15 ), PolyDist( walks, dp, 15 ) );
			else d = b.C.Min( q => Math.Min( PolyDist( roads, q, 25 ), PolyDist( walks, q, 25 ) ) );
			float lim = b.Door is null ? 12f : 10f;
			if ( d > lim ) Flag( "sans_acces", b.Name, b.Door ?? b.C[0], d, $"à {(d > 1e6 ? ">25" : d.ToString( "F0" ))} m de la rue la plus proche" );
			if ( water.Any( q => InPoly( q, new P( (b.X0 + b.X1) / 2, (b.Y0 + b.Y1) / 2 ) ) ) ) Flag( "batiment_eau", b.Name, b.C[0], 0, "centre sur l'eau" );
		}

		var sb = new StringBuilder();
		sb.AppendLine( $"Validation Estuaire — {DateTime.Now:yyyy-MM-dd HH:mm:ss}" );
		sb.AppendLine( $"Objets contrôlés : {props.Count} objets du catalogue, {blds.Count} bâtiments" );
		int total = counts.Values.Sum();
		sb.AppendLine( $"TOTAL ANOMALIES : {total}" );
		foreach ( var kv in counts ) sb.AppendLine( $"  {kv.Key} : {kv.Value}" );
		sb.AppendLine();
		foreach ( var cat in counts.Keys )
		{
			sb.AppendLine( $"== {cat} (20 premiers) ==" );
			foreach ( var r in rows.Skip( 1 ).Where( r => r.StartsWith( cat + ";" ) ).Take( 20 ) ) sb.AppendLine( "  " + r );
		}
		File.WriteAllText( Path.Combine( root, "estuaire_validation.txt" ), sb.ToString() );
		File.WriteAllLines( Path.Combine( root, "estuaire_validation.csv" ), rows );
		Log.Info( $"Validateur Estuaire : {total} anomalies (détail dans estuaire_validation.txt)" );
	}
}
