/// <summary>
/// Remplace les vitrages générés d'Estuaire (matériaux glass_*) par le verre officiel
/// du catalogue s&box (facepunch.glass_a), transparent avec reflets.
/// </summary>
public sealed class EstuaireGlass : Component, Component.ExecuteInEditor
{
	protected override void OnEnabled() => Apply();

	protected override void OnUpdate()
	{
		// Le modèle du secteur peut finir de charger après l'activation.
		if ( !applied ) Apply();
	}

	bool applied;

	void Apply()
	{
		var renderer = GetComponent<ModelRenderer>();
		if ( renderer is null || !renderer.Model.IsValid() ) return;

		var glass = Cloud.Material( "facepunch.glass_a" );
		if ( glass is null ) return;

		var materials = renderer.Materials;
		for ( int i = 0; i < materials.Count; i++ )
		{
			var original = materials.GetOriginal( i );
			if ( original is null ) continue;
			var path = original.ResourcePath ?? original.Name ?? "";
			if ( path.Contains( "/glass_" ) || path.Contains( "glass_" ) )
				materials.SetOverride( i, glass );
		}

		applied = true;
	}
}
