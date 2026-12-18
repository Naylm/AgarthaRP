public sealed class RpStation : Component
{
	public enum StationKind
	{
		Mairie,
		Marche,
		Garage,
		Cafe,
		EtatCivil
	}

	[Property] public StationKind Kind { get; set; }
	[Property] public string StationName { get; set; }

	public string Label => !string.IsNullOrWhiteSpace( StationName ) ? StationName : Kind switch
	{
		StationKind.Mairie => "Mairie",
		StationKind.Marche => "Marché",
		StationKind.Garage => "Garage",
		_ => "Café"
	};
}
