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

	bool applied;

	protected override void OnEnabled()
	{
		applied = false;
		Apply();
	}

	protected override void OnUpdate()
	{
		if ( !applied ) Apply();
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

		float scale = BaseScale <= 0 ? 1f : BaseScale;
		if ( TargetHeight > 0 )
			scale = (TargetHeight * 39.37f / size.z).Clamp( 0.25f, 4f );

		float yaw = BaseYaw;
		if ( LongAlong && size.y > size.x ) yaw -= 90f;
		if ( ArmToward )
		{
			var c = b.Center;
			var horizontal = new Vector2( c.x, c.y );
			if ( horizontal.Length > 0.15f * MathF.Max( size.x, size.y ) )
				yaw -= MathF.Atan2( c.y, c.x ) * 180f / MathF.PI;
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
		_ => null
	};
}
