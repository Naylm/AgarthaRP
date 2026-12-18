/// <summary>
/// Clés de porte : un objet d’inventaire par porte achetée, identifié par « cle:&lt;clé du titre&gt; ».
/// La clé ouvre le verrou de sa porte. Le titre de propriété, lui, reste dans la fiche du personnage
/// et sert à la revente.
/// </summary>
public static class DoorKeys
{
	public const string Prefix = "cle:";

	[SkipHotload]
	private static readonly Dictionary<string, KitItem> cache = new();

	public static string ItemId( string deedKey ) => Prefix + deedKey;
	public static bool IsKey( string itemId ) => itemId?.StartsWith( Prefix ) == true;
	public static string DeedKeyOf( string itemId ) => IsKey( itemId ) ? itemId[Prefix.Length..] : null;

	/// <summary>Objet d’inventaire de la clé. Le nom vient de la porte de la scène active.</summary>
	public static KitItem Item( string itemId )
	{
		if ( !IsKey( itemId ) ) return null;
		if ( cache.TryGetValue( itemId, out var item ) ) return item;
		var deedKey = DeedKeyOf( itemId );
		var door = Game.ActiveScene?.GetAllComponents<RpDoor>().FirstOrDefault( d => d.IsLeader && d.Key == deedKey );
		var label = door?.Label ?? "porte inconnue";
		item = new KitItem( itemId, $"Clé · {label}", $"Ouvre et ferme le verrou de {label}. R devant la porte." );
		if ( door is not null ) cache[itemId] = item;
		return item;
	}
}
