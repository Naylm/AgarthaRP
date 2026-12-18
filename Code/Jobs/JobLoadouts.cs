public enum GearUse { Roleplay, Flashlight, Radio }

public sealed record KitItem( string Id, string Name, string Description, GearUse Use = GearUse.Roleplay,
	System.Func<Model> ModelAsset = null, float Size = 8 );

public sealed record JobLoadout( string Uniform, string[] Clothes, KitItem[] Items );

public static class JobLoadouts
{
	private const string Jeans = "trousers/jeans/jeans.clothing";
	private const string DarkJeans = "trousers/jeans/jeans_black.clothing";
	private const string Cargo = "trousers/cargopants/binman_trousers.clothing";
	private const string BrownCargo = "trousers/cargopants/brown_cargo_pants.clothing";
	private const string Smart = "trousers/smarttrousers/trousers.smart.clothing";
	private const string Sneakers = "shoes/sneakers/sneakers.clothing";
	private const string Boots = "shoes/boots/black_boots.clothing";
	private const string WhitePolo = "shirt/polo_shirt/polo_shirt_white.clothing";
	private const string Tee = "shirt/tshirt/tshirt.clothing";
	private const string HardHat = "hat/hard_hat/hard_hat.clothing";
	private const string BlackCap = "hat/baseball_cap/baseball_cap_black.clothing";
	private const string PoliceVest = "models/clothing/vest/police_vest/police_vest.clothing";

	public static KitItem Lamp { get; } = new( "lampe", "Lampe torche", "Éclaire devant toi. F ou clic gauche pour basculer.",
		GearUse.Flashlight, () => Cloud.Model( "facepunch.w_flashlight" ), 10 );
	private static readonly KitItem Radio = new( "radio", "Radio de service", "Clique pour signaler ta disponibilité aux collègues équipés.",
		GearUse.Radio );
	public static KitItem DeliveryParcel { get; } = new( "colis_livraison", "Colis à livrer", "Remets ce colis au comptoir indiqué.",
		ModelAsset: () => Cloud.Model( "facepunch.cardboard_box" ), Size: 14 );
	private static readonly KitItem Tools = new( "outils", "Caisse à outils", "Équipement de travail pour les interventions RP.",
		ModelAsset: () => Cloud.Model( "facepunch.toolchesttopbox" ), Size: 14 );
	private static readonly KitItem Extinguisher = new( "extincteur", "Extincteur", "Équipement RP de lutte contre l’incendie.",
		ModelAsset: () => Cloud.Model( "facepunch.fireextinguisher" ), Size: 16 );
	private static readonly KitItem FirstAid = new( "soins", "Trousse de soins", "Accessoire médical pour les interventions RP." );
	private static readonly KitItem Notebook = new( "carnet", "Carnet", "Accessoire RP pour prendre des notes." );
	private static readonly KitItem Phone = new( "telephone", "Téléphone", "Accessoire personnel RP." );
	private static readonly KitItem Badge = new( "carte_service", "Carte de service", "Accessoire d’identification de la police." );
	private static readonly KitItem Documents = new( "documents", "Porte-documents", "Accessoire RP pour les dossiers et contrats." );
	private static readonly KitItem Bag = new( "sac", "Sac de transport", "Accessoire RP pour transporter des affaires." );
	private static readonly KitItem Clipboard = new( "bordereau", "Bordereau", "Accessoire RP pour consigner une prise en charge." );
	private static readonly KitItem Keys = new( "cles", "Porte-clés", "Accessoire RP de conducteur." );
	private static readonly KitItem Order = new( "commandes", "Carnet de commandes", "Accessoire RP pour le service et les commandes." );
	private static readonly KitItem TowStrap = new( "sangle", "Sangle de remorquage", "Accessoire RP de dépannage." );

	[SkipHotload]
	private static readonly Dictionary<string, JobLoadout> Uniforms = new()
	{
		["citoyen"] = new( "Polo et jean", [ WhitePolo, Jeans, Sneakers ], [ Phone, Lamp ] ),
		["sans_emploi"] = new( "Sweat et baskets", [ "jacket/hoodie/hoodie.clothing", DarkJeans, Sneakers ], [ Phone, Notebook ] ),
		["livreur"] = new( "Doudoune orange et casquette", [ WhitePolo, "jacket/puffer_jacket/puffer_jacket_orange.clothing", BrownCargo, Sneakers, BlackCap ], [ Clipboard, Lamp ] ),
		["taxi"] = new( "Gilet de chauffeur et casquette plate", [ "shirt/waistcoat_and_shirt/waistcoat_and_shirt.clothing", Smart, Boots, "hat/flatcap/flatcap.clothing" ], [ Keys, Radio, Phone ] ),
		["police"] = new( "Gilet de police et casquette de service", [ WhitePolo, PoliceVest, DarkJeans, Boots, "hat/police_hat/police_hat.clothing" ], [ Badge, Radio, Lamp ] ),
		["medecin"] = new( "Blouse blanche et lunettes", [ WhitePolo, "jacket/labcoat/labcoat.clothing", Smart, Sneakers, "glasses/nerdy_glasses/nerdy_glasses.clothing" ], [ FirstAid, Radio, Clipboard ] ),
		["infirmier"] = new( "Polo, jean et gants médicaux", [ "shirt/polo_shirt/polo_shirt.clothing", Jeans, "shoes/sneakers/blue_sneakers.clothing", "gloves/rubber_gloves/rubber_gloves.clothing" ], [ FirstAid, Clipboard, Radio ] ),
		["pompier"] = new( "Veste d’intervention et casque", [ Tee, "jacket/raincoat/raincoat.clothing", BrownCargo, Boots, HardHat ], [ Extinguisher, Radio, Lamp ] ),
		["depanneur"] = new( "Tenue de terrain et casque", [ Tee, "jacket/puffer_jacket/puffer_jacket_blue.clothing", Cargo, Boots, HardHat ], [ TowStrap, Tools, Radio, Lamp ] ),
		["gangster"] = new( "Blouson en cuir et bonnet rouge", [ Tee, "jacket/brown_leather_jacket/black_leather_jacket.clothing", DarkJeans, Boots, "hat/beanie/beanie_red.clothing" ], [ Phone, Bag, Radio ] ),
		["voleur"] = new( "Sweat noir et jean souple", [ "jacket/hoodie/hoodie_black.clothing", "trousers/loosejeans/loose_jeans.clothing", Sneakers, BlackCap ], [ Bag, Lamp, Phone ] ),
		["braqueur"] = new( "Blouson sombre et cagoule", [ Tee, "jacket/bomber_jacket/bomber_jacket.clothing", DarkJeans, Boots, "hat/balaclava/balaclava.clothing" ], [ Bag, Radio, Lamp ] ),
		["trafiquant"] = new( "Coupe-vent et bonnet vert", [ Tee, "jacket/wind_breaker/wind_breaker.clothing", BrownCargo, Sneakers, "hat/beanie/beanie_green.clothing" ], [ Bag, Notebook, Phone ] ),
		["chef_gang"] = new( "Cuir brun et casquette plate", [ Tee, "jacket/brown_leather_jacket/brown_leather_jacket.clothing", Smart, Boots, "hat/flatcap/flatcap.clothing" ], [ Radio, Documents, Phone ] ),
		["mecanicien"] = new( "Combinaison d’atelier bleue", [ "shirt/jumpsuit/blue_jumpsuit.clothing", Boots, BlackCap ], [ Tools, Lamp, Clipboard ] ),
		["restaurateur"] = new( "Veste de cuisine et toque", [ "shirt/chef_shirt/chef_shirt.clothing", "vest/chefs_apron/chefs_apron.clothing", Smart, Boots, "hat/chefs_hat/chefs_hat.clothing" ], [ Order, Clipboard ] ),
		["commercant"] = new( "Chemise de boutique et jean", [ "shirt/flannel_shirt/flannel_shirt.clothing", DarkJeans, Sneakers ], [ Order, Notebook, Phone ] ),
		["patron"] = new( "Gilet habillé et lunettes", [ "shirt/waistcoat_and_shirt/waistcoat_and_shirt.clothing", Smart, Boots, "glasses/nerdy_glasses/nerdy_glasses.clothing" ], [ Documents, Order, Phone ] )
	};

	[SkipHotload]
	private static readonly JobLoadout Cadet = Uniforms["police"] with
	{
		Uniform = "Gilet de police et casquette de cadet",
		Clothes = [ WhitePolo, PoliceVest, DarkJeans, Boots, "hat/baseball_cap/baseball_cap_blue_white.clothing" ]
	};

	[SkipHotload]
	private static readonly Dictionary<string, KitItem> Items = Uniforms.Values.SelectMany( kit => kit.Items )
		.Append( DeliveryParcel ).DistinctBy( item => item.Id ).ToDictionary( item => item.Id );

	public static KitItem FindItem( string id ) => id is null ? null : DoorKeys.IsKey( id ) ? DoorKeys.Item( id ) : Items.GetValueOrDefault( id );

	public static JobLoadout For( string jobId, string gradeId = null ) =>
		jobId == "police" && gradeId == "cadet" ? Cadet
			: Uniforms.GetValueOrDefault( jobId ?? JobConfig.DefaultJob, Uniforms[JobConfig.DefaultJob] );

	public static string ClothingPath( string path ) => path.StartsWith( "models/" ) ? path : $"models/citizen_clothes/{path}";
}
