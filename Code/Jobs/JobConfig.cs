using static JobPermission;

public static class JobConfig
{
	public const string DefaultJob = "citoyen";
	public const string CourierJob = "livreur";
	public const int StartBalance = 100;
	public const int PaydaySeconds = 300;

	public static IReadOnlyList<JobDefinition> Jobs { get; } = new JobDefinition[]
	{
		Public( DefaultJob, "Citoyen", "Citoyens", "Vis librement dans le quartier.", 0, 40 ),
		Public( "sans_emploi", "Sans emploi", "Citoyens", "Quitte ton poste actuel.", 0, 0 ),
		Public( CourierJob, "Livreur", "Citoyens", "Effectue des tournées entre les commerces.", 0, 90 ),
		Public( "taxi", "Chauffeur de taxi", "Citoyens", "Organise les déplacements en ville.", 4, 110 ),

		new( "police", "Policier", "Police", "Maintiens l’ordre public et applique les lois de la ville.", 8,
			new JobGrade[]
			{
				new( "cadet", "Cadet", 150, FactionRadio ),
				new( "policier", "Policier", 180, FactionRadio | Arrest | Fine ),
				new( "brigadier", "Brigadier", 205, FactionRadio | Arrest | Fine | RequestWarrant ),
				new( "lieutenant", "Lieutenant", 225, FactionRadio | Arrest | Fine | RequestWarrant | ApproveWarrant ),
				new( "commissaire", "Commissaire", 250, FactionRadio | Arrest | Fine | RequestWarrant | ApproveWarrant | ManageFaction )
			}, true, "Uniforme et radio de police" ),

		Public( "medecin", "Médecin", "Services publics", "Prends en charge les patients.", 3, 170, Treat, true, "Trousse médicale" ),
		Public( "infirmier", "Infirmier", "Services publics", "Assiste l’équipe médicale et les patients.", 4, 130, Treat, false, "Trousse de soins" ),
		Public( "pompier", "Pompier", "Services publics", "Interviens en secours dans le quartier.", 4, 145, Rescue, true, "Tenue d’intervention" ),
		Public( "depanneur", "Dépanneur", "Services publics", "Prends en charge les dépannages.", 3, 115, Repair ),

		Public( "gangster", "Gangster", "Criminels", "Incarne un membre d’un gang.", 6, 60 ),
		Public( "voleur", "Voleur", "Criminels", "Incarne un personnage qui vit de petits larcins.", 4, 55 ),
		Public( "braqueur", "Braqueur", "Criminels", "Incarne un membre d’une équipe de braqueurs.", 4, 60 ),
		Public( "trafiquant", "Trafiquant", "Criminels", "Incarne un intermédiaire du marché clandestin.", 3, 65 ),
		Public( "chef_gang", "Chef de gang", "Criminels", "Dirige une faction criminelle.", 1, 85, ManageFaction, true ),

		Public( "mecanicien", "Mécanicien", "Entreprises", "Entretiens les véhicules du quartier.", 4, 130, Repair ),
		Public( "restaurateur", "Restaurateur", "Entreprises", "Gère le service d’un restaurant.", 3, 115, Trade ),
		Public( "commercant", "Commerçant", "Entreprises", "Vends des produits aux habitants.", 4, 115, Trade ),
		Public( "patron", "Patron", "Entreprises", "Dirige une entreprise locale.", 2, 160, Trade | ManageFaction, true )
	};

	public static JobDefinition Find( string id ) => Jobs.FirstOrDefault( job => job.Id == id );

	private static JobDefinition Public( string id, string name, string faction, string description, int slots, int salary,
		JobPermission permissions = None, bool restricted = false, string equipment = "" )
	{
		return new JobDefinition( id, name, faction, description, slots,
			new[] { new JobGrade( "titulaire", name, salary, permissions ) }, restricted, equipment );
	}
}
