using System.Text.Json;

var scenarios = new (string Name, Action Run)[]
{
    ("Crédit valide et montants invalides refusés", TestCredit),
    ("Plafond des soldes", TestBalanceCap),
    ("Dépôt et retrait au guichet", TestCounter),
    ("Mouvement sans effet de bord sur l'état d'origine", TestImmutableRecord),
    ("Historique borné aux 100 dernières opérations", TestHistory),
    ("Dépassement arithmétique détecté", TestOverflow),
    ("Validation des noms de personnage", TestNames),
    ("Sauvegarde corrompue refusée", TestCorruptedCopies),
    ("Aller-retour JSON du registre", TestJsonRoundTrip),
    ("Catalogue des métiers cohérent", TestJobCatalog)
};

var failed = 0;
foreach (var scenario in scenarios)
{
    try { scenario.Run(); Console.WriteLine("[PASS] " + scenario.Name); }
    catch (Exception ex) { failed++; Console.Error.WriteLine("[FAIL] " + scenario.Name + ": " + ex.Message); }
}
Console.WriteLine($"{scenarios.Length - failed}/{scenarios.Length} scénarios réussis.");
return failed == 0 ? 0 : 1;

static void Require(bool condition, string message)
{
    if (!condition) throw new Exception(message);
}

static Resident Person(string first = "Éloïse", string last = "Saint-Clair", int cash = 100, int bank = 0) =>
    new(Guid.NewGuid(), first, last, "polo", JobConfig.DefaultJob, cash, DateTime.UtcNow) { Bank = bank };

static ResidentAccount Account(long revision, params Resident[] people) =>
    new(1, revision, people.Length > 0 ? people[0].Id : Guid.Empty, people);

static void TestCredit()
{
    Require(Money.CanCredit(100, 45), "Crédit valide refusé.");
    Require(!Money.CanCredit(100, 0), "Crédit nul accepté.");
    Require(!Money.CanCredit(100, -10), "Crédit négatif accepté.");
    Require(!Money.CanCredit(-1, 10), "Solde négatif crédité.");
}

static void TestBalanceCap()
{
    const int max = Money.MaximumBalance;
    Require(Money.CanCredit(max - 10, 10), "Crédit jusqu'au plafond refusé.");
    Require(!Money.CanCredit(max - 10, 11), "Plafond dépassé.");
    Require(!Money.CanCredit(max, 1), "Crédit au-delà du plafond accepté.");
    Require(!Money.CanCredit(max + 1, 1), "Solde hors plafond crédité.");
    Require(!Money.CanCredit(0, int.MaxValue), "Montant géant accepté.");
    Require(!Person(cash: max + 1).IsValid, "Espèces hors plafond acceptées.");
    Require(!Person(bank: max + 1).IsValid, "Compte hors plafond accepté.");
}

static void TestCounter()
{
    Require(Money.CanMove(80, 0, 80), "Dépôt de la totalité refusé.");
    Require(!Money.CanMove(80, 0, 81), "Fonds insuffisants acceptés.");
    Require(!Money.CanMove(80, 0, 0) && !Money.CanMove(80, 0, -5), "Montant nul ou négatif accepté.");
    Require(!Money.CanMove(80, Money.MaximumBalance - 10, 11), "Plafond de destination dépassé.");

    // Scénario de TESTING.md : 427 en espèces, dépôt 80 puis retrait 20 → 367 / 60.
    var person = Person(cash: 427);
    person = person.Record("Dépôt", -80, 80).Record("Retrait", 20, -20);
    Require(person.Cash == 367 && person.Bank == 60, "Soldes après guichet incorrects.");
    Require(person.Cash + person.Bank == 427, "Argent créé ou détruit au guichet.");
}

static void TestImmutableRecord()
{
    var original = Person(cash: 100);
    var account = Account(1, original);
    var updated = account.Update(original.Record("Salaire", 40, 0));
    Require(original.Cash == 100 && original.History.Length == 0, "Le personnage d'origine a été modifié.");
    Require(account.Current.Cash == 100, "Le registre d'origine a été modifié.");
    Require(updated.Current.Cash == 140 && updated.Current.History.Single().Reason == "Salaire", "Mouvement non appliqué.");
    Require(updated.Revision == account.Revision, "Update ne doit pas avancer la révision (rôle de ResidentStore.Commit).");
}

static void TestHistory()
{
    var person = Person(cash: 0);
    for (var i = 1; i <= Resident.HistoryLimit + 25; i++)
        person = person.Record("Salaire " + i, 1, 0);
    Require(person.History.Length == Resident.HistoryLimit, "Historique non borné.");
    Require(person.History[^1].Reason == $"Salaire {Resident.HistoryLimit + 25}", "Dernière opération perdue.");
    Require(person.History[0].Reason == "Salaire 26", "Mauvaises opérations conservées.");
    Require(person.Cash == Resident.HistoryLimit + 25, "Solde incohérent avec les opérations.");
}

static void TestOverflow()
{
    var person = Person(cash: int.MaxValue - 1);
    try { person.Record("Salaire", 2, 0); }
    catch (OverflowException) { return; }
    throw new Exception("Le dépassement n'a pas été détecté.");
}

static void TestNames()
{
    foreach (var ok in new[] { "Éloïse", "Saint-Clair", "O’Neil", "D'Arc", "Le Goff", "Jo" })
        Require(Resident.ValidName(ok), "Nom valide refusé : " + ok);
    foreach (var bad in new[] { null, "", "A", "<x>", "Jean--Paul", "-Léon", "Léon-", "Léon2", new string('a', 25) })
        Require(!Resident.ValidName(bad), "Nom invalide accepté : " + bad);
}

static void TestCorruptedCopies()
{
    var person = Person();
    Require(Account(2, person).IsValidCopy(0) && Account(3, person).IsValidCopy(1), "Copie valide refusée.");
    Require(!Account(3, person).IsValidCopy(0), "Révision impaire acceptée dans la copie 0.");
    Require(!Account(0, person).IsValidCopy(0), "Révision nulle acceptée.");
    Require(!(Account(2, person) with { Schema = 2 }).IsValidCopy(0), "Schéma inconnu accepté.");
    Require(!Account(2).IsValidCopy(0), "Registre vide accepté.");
    Require(!(Account(2, person) with { Active = Guid.NewGuid() }).IsValidCopy(0), "Personnage actif absent accepté.");
    Require(!Account(2, person, person).IsValidCopy(0), "Identifiants en double acceptés.");
    Require(!Account(2, person, null).IsValidCopy(0), "Personnage nul accepté.");
    Require(!Account(2, Person(cash: -1)).IsValidCopy(0), "Espèces négatives acceptées.");
    Require(!Account(2, Person(bank: -1)).IsValidCopy(0), "Compte négatif accepté.");
    Require(!Account(2, Person(first: "<x>")).IsValidCopy(0), "Nom invalide accepté.");
    Require(!Account(2, person with { History = null }).IsValidCopy(0), "Historique nul accepté.");
    Require(!Account(2, person with { Id = Guid.Empty }).IsValidCopy(0), "Identifiant vide accepté.");
    var seven = Enumerable.Range(0, ResidentAccount.MaximumPeople + 1).Select(_ => Person()).ToArray();
    Require(!Account(2, seven).IsValidCopy(0), "Trop de personnages acceptés.");
}

static void TestJsonRoundTrip()
{
    var person = Person(cash: 347, bank: 60).Record("Dépôt", -10, 10);
    var json = JsonSerializer.Serialize(Account(4, person, Person("Léon", "Martin")));
    Require(!json.Contains("\"Current\""), "Current ne doit pas être sauvegardé.");
    var loaded = JsonSerializer.Deserialize<ResidentAccount>(json);
    Require(loaded.IsValidCopy(0), "Registre relu invalide.");
    Require(loaded.Current.Cash == 337 && loaded.Current.Bank == 70 && loaded.Current.History.Length == 1, "Soldes perdus à la relecture.");
}

static void TestJobCatalog()
{
    var jobs = JobConfig.Jobs;
    Require(jobs.Select(j => j.Id).Distinct().Count() == jobs.Count, "Identifiants de métier en double.");
    foreach (var id in new[] { JobConfig.DefaultJob, JobConfig.CourierJob })
        Require(JobConfig.Find(id) is { RequiresApproval: false }, "Métier de base absent ou réservé : " + id);
    Require(JobConfig.Find("inconnu") is null, "Métier inconnu trouvé.");
    Require(JobConfig.Find("police") is { RequiresApproval: true }, "La police doit exiger une habilitation.");
    foreach (var job in jobs)
    {
        Require(job.Grades is { Length: > 0 } && job.Slots >= 0, "Métier mal défini : " + job.Id);
        Require(job.Grades.Select(g => g.Id).Distinct().Count() == job.Grades.Length, "Grades en double : " + job.Id);
        // Le salaire vient du catalogue serveur ; il doit rester créditable sans toucher le plafond.
        Require(job.Grades.All(g => g.Salary >= 0 && g.Salary < Money.MaximumBalance), "Salaire invalide : " + job.Id);
    }
    Require(JobConfig.StartBalance >= 0 && JobConfig.PaydaySeconds > 0, "Réglages de paie invalides.");
}
