/// <summary>
/// Décor d'Estuaire tiré du catalogue officiel s&box (paquets cloud Facepunch, CC0 ou libres d'usage).
/// Le générateur de carte pose un GameObject par élément avec seulement le nom du modèle (Kind) ;
/// ce composant charge le modèle cloud correspondant dans le ModelRenderer et le ModelCollider.
/// </summary>
public sealed class EstuaireCloudProp : Component, Component.ExecuteInEditor
{
	[Property] public string Kind { get; set; }

	private string loadedKind;

	protected override void OnEnabled()
	{
		Apply();
	}

	protected override void OnUpdate()
	{
		if ( loadedKind != Kind )
			Apply();
	}

	private void Apply()
	{
		loadedKind = Kind;
		var model = Resolve( Kind );
		if ( model is null )
			return;

		if ( Components.Get<ModelRenderer>() is { } renderer )
			renderer.Model = model;
		if ( Components.Get<ModelCollider>() is { } collider )
			collider.Model = model;
	}

	public static Model Resolve( string kind ) => kind switch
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
		_ => null
	};
}
