using AgarthaRP.Core;

var scenarios = new (string Name, Action Run)[]
{
    ("Création unique et restauration du profil", TestRegistration),
    ("Protection des métiers et salaire calculé côté serveur", TestJobs),
    ("Paiement en lot sans duplication", TestPayroll),
    ("Transfert équilibré et refus des montants invalides", TestTransfer),
    ("Plafond du portefeuille", TestBalanceCap),
    ("Sauvegarde échouée : état inchangé et écritures bloquées", TestFailedSave),
    ("Données corrompues : refus de démarrer", TestCorruptedState),
    ("Copie défensive des profils", TestDefensiveCopy),
    ("Journal limité et révisions monotones", TestJournal)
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
static void ExpectError(Action action)
{
    try { action(); }
    catch (InvalidOperationException) { return; }
    throw new Exception("L'action aurait dû échouer.");
}

static void TestRegistration()
{
    var store = new MemoryStore();
    var ledger = new RpLedger(store);
    var first = ledger.Register(11);
    Require(first.JobId == JobCatalog.DefaultJob && first.Wallet == RpLedger.StartingWallet, "Profil initial incorrect.");
    ledger.Register(11);
    Require(ledger.Revision == 1, "Double dotation initiale.");
    var restarted = new RpLedger(store);
    Require(restarted.Register(11).Wallet == RpLedger.StartingWallet && restarted.Revision == 1, "Persistance incorrecte.");
}
static void TestJobs()
{
    var ledger = new RpLedger(new MemoryStore());
    ledger.Register(11);
    Require(!ledger.SelectPublicJob(11, "police", out _), "Métier réservé accessible.");
    Require(!ledger.SelectPublicJob(11, "unknown", out _), "Métier inconnu accessible.");
    Require(!ledger.SelectPublicJob(22, "courier", out _), "Profil absent modifié.");
    Require(ledger.SelectPublicJob(11, "courier", out _), "Choix public refusé.");
    Require(!ledger.SelectPublicJob(11, "courier", out _), "Même métier modifié.");
    ledger.PaySalaries(new ulong[] { 11 });
    Require(ledger.Read(11).Wallet == RpLedger.StartingWallet + JobCatalog.Find("courier").Salary, "Salaire incorrect.");
}
static void TestPayroll()
{
    var ledger = new RpLedger(new MemoryStore());
    ledger.Register(11); ledger.Register(22);
    var before = ledger.Revision;
    Require(ledger.PaySalaries(new ulong[] { 11, 11, 22, 99 }) == 2, "Nombre de paiements incorrect.");
    Require(ledger.Revision == before + 1, "Paie non groupée.");
    Require(ledger.Read(11).Wallet == RpLedger.StartingWallet + JobCatalog.Find("citizen").Salary, "Paie dupliquée.");
    Require(ledger.Read(99) is null, "Profil fantôme créé.");
}
static void TestTransfer()
{
    var ledger = new RpLedger(new MemoryStore());
    ledger.Register(11); ledger.Register(22);
    Require(!ledger.TryTransfer(11, 22, -1, out _), "Montant négatif accepté.");
    Require(!ledger.TryTransfer(11, 22, 0, out _), "Montant nul accepté.");
    Require(!ledger.TryTransfer(11, 11, 1, out _), "Auto-transfert accepté.");
    Require(!ledger.TryTransfer(11, 99, 1, out _), "Destinataire inconnu accepté.");
    Require(!ledger.TryTransfer(11, 22, 501, out _), "Dépassement du solde accepté.");
    Require(ledger.TryTransfer(11, 22, 100, out _), "Transfert valide refusé.");
    Require(ledger.Read(11).Wallet == 400 && ledger.Read(22).Wallet == 600, "Conservation incorrecte.");
}
static void TestBalanceCap()
{
    var store = new MemoryStore();
    var state = RpState.Empty();
    state.Players.Add(11, new() { SteamId = 11, JobId = "citizen", Wallet = RpLedger.MaximumBalance - 1 });
    state.Players.Add(22, new() { SteamId = 22, JobId = "citizen", Wallet = 100 });
    store.Snapshot = state;
    var ledger = new RpLedger(store);
    Require(!ledger.TryTransfer(22, 11, 2, out _), "Plafond dépassé par transfert.");
    ledger.PaySalaries(new ulong[] { 11 });
    Require(ledger.Read(11).Wallet == RpLedger.MaximumBalance, "Salaire dépasse le plafond.");
    Require(ledger.PaySalaries(new ulong[] { 11 }) == 0, "Paie au-delà du plafond.");
}
static void TestFailedSave()
{
    var store = new MemoryStore();
    var ledger = new RpLedger(store);
    ledger.Register(11); ledger.Register(22);
    store.FailWrites = true;
    ExpectError(() => ledger.TryTransfer(11, 22, 25, out _));
    Require(ledger.Read(11).Wallet == 500 && ledger.Read(22).Wallet == 500, "État mémoire partiellement muté.");
    Require(ledger.WriteFaulted && ledger.Revision == 2, "Erreur de stockage non verrouillée.");
    store.FailWrites = false;
    ExpectError(() => ledger.PaySalaries(new ulong[] { 11 }));
    Require(new RpLedger(store).Read(11).Wallet == 500, "Sauvegarde antérieure perdue.");
}
static void TestCorruptedState()
{
    var store = new MemoryStore { Snapshot = new RpState { SchemaVersion = 999 } };
    ExpectError(() => new RpLedger(store));
    var state = RpState.Empty();
    state.Players.Add(11, new() { SteamId = 11, JobId = "citizen", Wallet = -1 });
    store.Snapshot = state;
    ExpectError(() => new RpLedger(store));
}
static void TestDefensiveCopy()
{
    var store = new MemoryStore();
    var ledger = new RpLedger(store);
    ledger.Register(11).Wallet = 999_999;
    ledger.Read(11).JobId = "police";
    Require(ledger.Read(11).Wallet == 500 && ledger.Read(11).JobId == "citizen", "Profil interne exposé.");
}
static void TestJournal()
{
    var store = new MemoryStore();
    var ledger = new RpLedger(store);
    ledger.Register(11);
    for (var i = 0; i < RpState.JournalLimit + 10; i++) ledger.PaySalaries(new ulong[] { 11 });
    var snapshot = store.Load();
    Require(snapshot.Journal.Count == RpState.JournalLimit, "Journal non borné.");
    Require(snapshot.Revision == RpState.JournalLimit + 11, "Révision invalide.");
    snapshot.Validate();
}

sealed class MemoryStore : IRpStore
{
    public RpState Snapshot { get; set; }
    public bool FailWrites { get; set; }

    public RpState Load() => Snapshot?.Copy();

    public void Save(RpState state)
    {
        if (FailWrites) throw new InvalidOperationException("Simulation d'une erreur disque.");
        Snapshot = state.Copy();
    }
}
