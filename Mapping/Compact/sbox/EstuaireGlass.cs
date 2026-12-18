/// <summary>
/// Vitrages d'Estuaire : chaque secteur a un modèle à part qui ne contient que les vitres
/// (rez-de-chaussée ouverts et étages accessibles). On lui applique en entier le verre officiel
/// du catalogue s&box (facepunch.glass_a), transparent avec reflets.
/// </summary>
public sealed class EstuaireGlass : Component, Component.ExecuteInEditor
{
	protected override void OnEnabled() => Apply();

	protected override void OnUpdate()
	{
		if ( !applied ) Apply();
	}

	bool applied;

	void Apply()
	{
		var renderer = GetComponent<ModelRenderer>();
		if ( renderer is null ) return;

		var glass = Cloud.Material( "facepunch.glass_a" );
		if ( glass is null ) return;

		renderer.MaterialOverride = glass;
		applied = true;
	}
}
