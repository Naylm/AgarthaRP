using System;

/// <summary>
/// Décor d'Estuaire tiré du catalogue s&box (paquets cloud Facepunch et communauté).
/// Le générateur ne connaît ni la taille ni le pivot des modèles du catalogue : ce composant
/// les ajuste une fois le modèle chargé, à partir de ses bornes :
/// - posé au sol (bas du modèle sur BasePosition) ;
/// - mis à la hauteur réelle voulue (TargetHeight, en mètres) ;
/// - grand côté dans l'axe de BaseYaw (LongAlong), ou bras tourné vers BaseYaw (ArmToward, lampadaires).
/// </summary>
public sealed class EstuaireCloudProp : Component, Component.ExecuteInEditor
{
	[Property] public string Kind { get; set; }
	[Property] public Vector3 BasePosition { get; set; }
	[Property] public float BaseYaw { get; set; }
	[Property] public float BaseScale { get; set; } = 1f;
	[Property] public float TargetHeight { get; set; }
	[Property] public bool ArmToward { get; set; }
	[Property] public bool LongAlong { get; set; }
	/// <summary>Largeur et épaisseur voulues (m) : le modèle est alors étiré pour remplir exactement
	/// ce gabarit (encadrements de portes ajustés à l'ouverture), grand côté dans l'axe de BaseYaw.</summary>
	[Property] public float TargetWidth { get; set; }
	[Property] public float TargetDepth { get; set; }

	bool applied;
	int groundTries;

	/// <summary>Objets accrochés aux murs : jamais recalés au sol.</summary>
	static bool WallMounted( string k ) => k is "wall_letter_box_body" or "gdfrsign" or "old_window" or "azka_traffic_light"
		|| (k?.StartsWith( "windowframe" ) ?? false) || (k?.Contains( "door_frame" ) ?? false) || (k?.StartsWith( "doorframe" ) ?? false);

	/// <summary>Pose le bas de l'objet sur la surface réelle de la carte (trottoir, pelouse, place) :
	/// le générateur ne connaît que la hauteur théorique et certains objets flottaient ou s'enfonçaient.</summary>
	void Ground()
	{
		if ( TargetWidth > 0 || WallMounted( Kind ) ) { groundTries = 999; return; }
		if ( groundTries++ > 120 ) return;
		var p = WorldPosition;
		var tr = Scene.Trace.Ray( p + Vector3.Up * 60f, p - Vector3.Up * 60f ).WithTag( "world" ).IgnoreGameObjectHierarchy( GameObject ).Run();
		if ( !tr.Hit ) return;
		WorldPosition = p.WithZ( tr.EndPosition.z );
		groundTries = 999;
	}

	protected override void OnEnabled()
	{
		applied = false;
		groundTries = 0;
		Apply();
	}

	protected override void OnUpdate()
	{
		if ( !applied ) Apply();
		else if ( groundTries < 999 ) Ground();
	}

	void Apply()
	{
		var model = Resolve( Kind );
		if ( model is null ) return;

		var renderer = GetComponent<ModelRenderer>();
		if ( renderer is not null && renderer.Model != model ) renderer.Model = model;
		var collider = GetComponent<ModelCollider>();
		if ( collider is not null && collider.Model != model ) collider.Model = model;

		if ( !model.IsValid() || model.IsError ) return;
		var b = model.Bounds;
		var size = b.Size;
		if ( size.z <= 0.01f ) return;

		if ( TargetWidth > 0 )
		{
			bool alongY = size.y > size.x;
			float sl = alongY ? size.y : size.x;
			float ss = System.MathF.Max( alongY ? size.x : size.y, 0.01f );
			float sw = TargetWidth * 39.37f / sl;
			float sh = TargetHeight > 0 ? TargetHeight * 39.37f / size.z : sw;
			float sd = TargetDepth > 0 ? TargetDepth * 39.37f / ss : sw;
			var sc = alongY ? new Vector3( sd, sw, sh ) : new Vector3( sw, sd, sh );
			var rot = Rotation.FromYaw( BaseYaw - (alongY ? 90f : 0f) );
			var centre = b.Center;
			var offset = new Vector3( centre.x * sc.x, centre.y * sc.y, b.Mins.z * sc.z );
			LocalRotation = rot;
			LocalScale = sc;
			LocalPosition = BasePosition - rot * offset;
			applied = true;
			return;
		}

		float scale = BaseScale <= 0 ? 1f : BaseScale;
		if ( TargetHeight > 0 )
			scale = System.Math.Clamp( TargetHeight * 39.37f / size.z, 0.25f, 4f );

		float yaw = BaseYaw;
		if ( LongAlong && size.y > size.x ) yaw -= 90f;
		if ( ArmToward )
		{
			var c = b.Center;
			var horizontal = new Vector2( c.x, c.y );
			if ( horizontal.Length > 0.15f * System.MathF.Max( size.x, size.y ) )
				yaw -= System.MathF.Atan2( c.y, c.x ) * 180f / System.MathF.PI;
		}

		LocalRotation = Rotation.FromYaw( yaw );
		LocalScale = scale;
		LocalPosition = BasePosition - Vector3.Up * (b.Mins.z * scale);
		applied = true;
	}

	static Model Resolve( string kind ) => kind switch
	{
		"tree_oak_big_a" => Cloud.Model( "facepunch.tree_oak_big_a" ),
		"tree_oak_big_b" => Cloud.Model( "facepunch.tree_oak_big_b" ),
		"tree_oak_medium_a" => Cloud.Model( "facepunch.tree_oak_medium_a" ),
		"tree_oak_small_a" => Cloud.Model( "facepunch.tree_oak_small_a" ),
		"oak_tree_3" => Cloud.Model( "facepunch.oak_tree_3" ),
		"beech_bush_large" => Cloud.Model( "facepunch.beech_bush_large" ),
		"beech_bush_medium" => Cloud.Model( "facepunch.beech_bush_medium" ),
		"beech_bush_small" => Cloud.Model( "facepunch.beech_bush_small" ),
		"beech_shrub_tall_medium" => Cloud.Model( "facepunch.beech_shrub_tall_medium" ),
		"beech_shrub_wide_medium" => Cloud.Model( "facepunch.beech_shrub_wide_medium" ),
		"pine_bush_regular_a" => Cloud.Model( "facepunch.pine_bush_regular_a" ),
		"pine_bush_regular_b" => Cloud.Model( "facepunch.pine_bush_regular_b" ),
		"pine_shrub_tall_a" => Cloud.Model( "facepunch.pine_shrub_tall_a" ),
		"pine_shrub_tall_b" => Cloud.Model( "facepunch.pine_shrub_tall_b" ),
		"summer_flowers_01" => Cloud.Model( "facepunch.summer_flowers_01" ),
		"summer_flowers_02" => Cloud.Model( "facepunch.summer_flowers_02" ),
		"summer_flowers_03" => Cloud.Model( "facepunch.summer_flowers_03" ),
		"summer_flowers_04" => Cloud.Model( "facepunch.summer_flowers_04" ),
		"grass_clump_a" => Cloud.Model( "facepunch.grass_clump_a" ),
		"grass_clump_b" => Cloud.Model( "facepunch.grass_clump_b" ),
		"grass_clump_c" => Cloud.Model( "facepunch.grass_clump_c" ),
		"tallgrass_a" => Cloud.Model( "facepunch.tallgrass_a" ),
		"reed_a" => Cloud.Model( "facepunch.tallgrass_a" ),
		"reed_b" => Cloud.Model( "facepunch.tallgrass_b" ),
		"reed_c" => Cloud.Model( "facepunch.tallgrass_c" ),
		"tallgrass_b" => Cloud.Model( "facepunch.tallgrass_b" ),
		"tallgrass_c" => Cloud.Model( "facepunch.tallgrass_c" ),
		"planter_01" => Cloud.Model( "facepunch.planter_01" ),
		"street_lamp_tall" => Cloud.Model( "facepunch.street_lamp_tall" ),
		"street_lamp_short" => Cloud.Model( "facepunch.street_lamp_short" ),
		"old_bench" => Cloud.Model( "facepunch.old_bench" ),
		"eurorp_bin" => Cloud.Model( "eurorp.bin" ),
		"eurorp_bollard" => Cloud.Model( "eurorp.bollard" ),
		"eurorp_hydrant" => Cloud.Model( "eurorp.hydrant" ),
		"eurorp_manhole" => Cloud.Model( "eurorp.manhole" ),
		"eurorp_bus_stop" => Cloud.Model( "eurorp.bus_stop" ),
		"eurorp_speedcamera" => Cloud.Model( "eurorp.speedcamera" ),
		"azka_traffic_light" => Cloud.Model( "azka.traffic_light" ),
		"shippingcontainer" => Cloud.Model( "facepunch.shippingcontainer" ),
		"shippingcontainer02" => Cloud.Model( "facepunch.shippingcontainer02" ),
		"shippingcontainer03" => Cloud.Model( "facepunch.shippingcontainer03" ),
		"shippingcontainer04" => Cloud.Model( "facepunch.shippingcontainer04" ),
		"shippingcontainer05" => Cloud.Model( "facepunch.shippingcontainer05" ),
		"shippingcontainer06" => Cloud.Model( "facepunch.shippingcontainer06" ),
		"wooden_door_frame_single_01a" => Cloud.Model( "facepunch.wooden_door_frame_single_01a" ),
		"wooden_door_frame_single_02a" => Cloud.Model( "facepunch.wooden_door_frame_single_02a" ),
		"wooden_door_frame_double_01a" => Cloud.Model( "facepunch.wooden_door_frame_double_01a" ),
		"wooden_door_frame_double_02a" => Cloud.Model( "facepunch.wooden_door_frame_double_02a" ),
		"doorframe_double_metal_a" => Cloud.Model( "facepunch.doorframe_double_metal_a" ),
		"advertising_board" => Cloud.Model( "facepunch.advertising_board" ),
		"advertising_board_bank" => Cloud.Model( "facepunch.advertising_board_bank" ),
		"advertising_board_burger" => Cloud.Model( "facepunch.advertising_board_burger" ),
		"advertising_board_orange" => Cloud.Model( "facepunch.advertising_board_orange" ),
		"bench_table_01" => Cloud.Model( "facepunch.bench_table_01" ),
		"tablerounda" => Cloud.Model( "facepunch.tablerounda" ),
		"bike_rack" => Cloud.Model( "facepunch.bike_rack" ),
		"mountainbike" => Cloud.Model( "facepunch.mountainbike" ),
		"telephone_box" => Cloud.Model( "facepunch.telephone_box" ),
		"star_bin" => Cloud.Model( "facepunch.star_bin" ),
		"street_bin" => Cloud.Model( "facepunch.street_bin" ),
		"metal_wheely_bin" => Cloud.Model( "facepunch.metal_wheely_bin" ),
		"metalwheelybin02" => Cloud.Model( "facepunch.metalwheelybin02" ),
		"wheely_bin_vista" => Cloud.Model( "facepunch.wheely_bin_vista" ),
		"plantpotpotted" => Cloud.Model( "constablezeehond.plantpotpotted" ),
		"vendingmachine01" => Cloud.Model( "creation.vendingmachine01" ),
		"gdfrsign" => Cloud.Model( "delt.gdfrsign" ),
		"leaves_pile_a4" => Cloud.Model( "facepunch.leaves_pile_a4" ),
		"leaves_strt_a1" => Cloud.Model( "facepunch.leaves_strt_a1" ),
		"leaves_strt_a2" => Cloud.Model( "facepunch.leaves_strt_a2" ),
		"leaves_strt_a3" => Cloud.Model( "facepunch.leaves_strt_a3" ),
		"park_bin" => Cloud.Model( "facepunch.park_bin" ),
		"lit_bollard_base" => Cloud.Model( "facepunch.lit_bollard_base" ),
		"ticket_machine" => Cloud.Model( "facepunch.ticket_machine" ),
		"atm" => Cloud.Model( "facepunch.atm" ),
		"pallet" => Cloud.Model( "facepunch.pallet" ),
		"binbag_pile_a2" => Cloud.Model( "facepunch.binbag_pile_a2" ),
		"binbag_a3" => Cloud.Model( "facepunch.binbag_a3" ),
		"trash_pile_c_01" => Cloud.Model( "facepunch.trash_pile_c_01" ),
		"trash_pile_c_03" => Cloud.Model( "facepunch.trash_pile_c_03" ),
		"ivy_fresh_05a" => Cloud.Model( "facepunch.ivy_fresh_05a" ),
		"ivy_fresh_07a" => Cloud.Model( "facepunch.ivy_fresh_07a" ),
		"ivy_fresh_010a" => Cloud.Model( "facepunch.ivy_fresh_010a" ),
		"ivy_fresh_012a" => Cloud.Model( "facepunch.ivy_fresh_012a" ),
		"street_cabinet_small" => Cloud.Model( "facepunch.street_cabinet_small" ),
		"street_cabinet_medium" => Cloud.Model( "facepunch.street_cabinet_medium" ),
		"wall_letter_box_body" => Cloud.Model( "facepunch.wall_letter_box_body" ),
		"train_dv12" => Cloud.Model( "eurorp.train_dv12" ),
		"compactcara" => Cloud.Model( "rust.compactcara" ),
		"compactcarb" => Cloud.Model( "rust.compactcarb" ),
		"compactcarc" => Cloud.Model( "rust.compactcarc" ),
		"compactcard" => Cloud.Model( "rust.compactcard" ),
		"old_window" => Cloud.Model( "facepunch.old_window" ),
		"windowframe_metal_a" => Cloud.Model( "facepunch.windowframe_metal_a" ),
		"windowframe_metal_b" => Cloud.Model( "facepunch.windowframe_metal_b" ),
		"windowframe_metal_c" => Cloud.Model( "facepunch.windowframe_metal_c" ),
		"sedana" => Cloud.Model( "rust.sedana" ),
		"vista_car" => Cloud.Model( "facepunch.vista_car" ),
		"vista_pickup" => Cloud.Model( "facepunch.vista_pickup" ),
		"covered_car" => Cloud.Model( "polyhaven.covered_car" ),
		"vista_farm_building_01" => Cloud.Model( "facepunch.vista_farm_building_01" ),
		"vista_farm_building_01b" => Cloud.Model( "facepunch.vista_farm_building_01b" ),
		"vista_farm_building_02" => Cloud.Model( "facepunch.vista_farm_building_02" ),
		"vista_farm_building_03" => Cloud.Model( "facepunch.vista_farm_building_03" ),
		"vista_farm_building_04" => Cloud.Model( "facepunch.vista_farm_building_04" ),
		"vista_farm_building_04b" => Cloud.Model( "facepunch.vista_farm_building_04b" ),
		"vista_farm_building_05" => Cloud.Model( "facepunch.vista_farm_building_05" ),
		"vista_farm_building_05b" => Cloud.Model( "facepunch.vista_farm_building_05b" ),
		"vista_farm_silo" => Cloud.Model( "facepunch.vista_farm_silo" ),
		"suburb_block_2" => Cloud.Model( "facepunch.suburb_block_2" ),
		"suburb_block_3" => Cloud.Model( "facepunch.suburb_block_3" ),
		"suburb_block_4" => Cloud.Model( "facepunch.suburb_block_4" ),
		"suburb_block_5" => Cloud.Model( "facepunch.suburb_block_5" ),
		"suburb_block_6" => Cloud.Model( "facepunch.suburb_block_6" ),
		"suburb_block_7" => Cloud.Model( "facepunch.suburb_block_7" ),
		"terrace_houses_01" => Cloud.Model( "facepunch.terrace_houses_01" ),
		"terrace_houses_02" => Cloud.Model( "facepunch.terrace_houses_02" ),
		"terrace_houses_03" => Cloud.Model( "facepunch.terrace_houses_03" ),
		"terrace_houses_04" => Cloud.Model( "facepunch.terrace_houses_04" ),
		"terrace_houses_05" => Cloud.Model( "facepunch.terrace_houses_05" ),
		"nvbistro" => Cloud.Model( "metalheart.nvbistro" ),
		_ => null
	};
}
