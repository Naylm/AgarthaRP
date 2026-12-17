using System;
using System.Collections.Generic;

namespace AgarthaRP.Core;

/// <summary>Source de vérité du serveur. À appeler exclusivement côté hôte.</summary>
public sealed class RpLedger
{
    public const int StartingWallet = 500;
    public const int MaximumBalance = 100_000_000;
    private readonly IRpStore store;
    private RpState state;
    private bool writeFaulted;

    public RpLedger(IRpStore store)
    {
        this.store = store ?? throw new ArgumentNullException(nameof(store));
        var loaded = store.Load() ?? RpState.Empty();
        loaded.Validate();
        state = loaded.Copy();
    }

    public bool WriteFaulted => writeFaulted;
    public long Revision => state.Revision;

    public PlayerProfile Read(ulong steamId)
        => state.Players.TryGetValue(steamId, out var profile) ? profile.Copy() : null;

    public PlayerProfile Register(ulong steamId)
    {
        if (steamId == 0) throw new ArgumentException("SteamID invalide.", nameof(steamId));
        if (state.Players.TryGetValue(steamId, out var existing)) return existing.Copy();
        var next = state.Copy();
        var profile = new PlayerProfile { SteamId = steamId, JobId = JobCatalog.DefaultJob, Wallet = StartingWallet };
        next.Players.Add(steamId, profile);
        Commit(next, new RpEvent { Kind = "join", PlayerId = steamId, Amount = StartingWallet });
        return profile.Copy();
    }

    public bool SelectPublicJob(ulong steamId, string jobId, out string message)
    {
        if (!state.Players.TryGetValue(steamId, out var current))
        { message = "Profil indisponible."; return false; }
        var job = JobCatalog.Find(jobId);
        if (job is null || !job.IsPublic)
        { message = "Métier indisponible ou réservé."; return false; }
        if (current.JobId == job.Id)
        { message = "Vous exercez déjà ce métier."; return false; }
        var next = state.Copy();
        next.Players[steamId].JobId = job.Id;
        Commit(next, new RpEvent { Kind = "job", PlayerId = steamId, Detail = job.Id });
        message = "Nouveau métier : " + job.Name;
        return true;
    }

    // Le montant provient du catalogue serveur, jamais du client.
    // Les doublons d'identifiant dans un lot ne déclenchent qu'un salaire.
    public int PaySalaries(IEnumerable<ulong> eligiblePlayers)
    {
        if (eligiblePlayers is null) throw new ArgumentNullException(nameof(eligiblePlayers));
        var next = state.Copy();
        var seen = new HashSet<ulong>();
        var events = new List<RpEvent>();
        foreach (var id in eligiblePlayers)
        {
            if (!seen.Add(id) || !next.Players.TryGetValue(id, out var profile)) continue;
            var salary = JobCatalog.Find(profile.JobId).Salary;
            var paid = Math.Min(salary, MaximumBalance - profile.Wallet);
            if (paid == 0) continue;
            profile.Wallet += paid;
            events.Add(new RpEvent { Kind = "salary", PlayerId = id, Amount = paid, Detail = profile.JobId });
        }
        if (events.Count > 0) Commit(next, events.ToArray());
        return events.Count;
    }

    // Prévu pour une future interaction validée par le serveur ; aucun RPC de transfert n'est exposé.
    public bool TryTransfer(ulong from, ulong to, int amount, out string message)
    {
        if (amount <= 0 || from == to ||
            !state.Players.TryGetValue(from, out var sender) ||
            !state.Players.TryGetValue(to, out var recipient))
        { message = "Transfert invalide."; return false; }
        if (sender.Wallet < amount || amount > MaximumBalance - recipient.Wallet)
        { message = "Solde insuffisant ou plafond atteint."; return false; }
        var next = state.Copy();
        next.Players[from].Wallet -= amount;
        next.Players[to].Wallet += amount;
        Commit(next, new RpEvent { Kind = "transfer", PlayerId = from, OtherPlayerId = to, Amount = amount });
        message = "Transfert effectué.";
        return true;
    }

    private void Commit(RpState next, params RpEvent[] events)
    {
        if (writeFaulted) throw new InvalidOperationException("Écritures bloquées après une erreur de stockage.");
        next.Revision = checked(state.Revision + 1);
        foreach (var entry in events)
        {
            entry.Revision = next.Revision;
            next.Journal.Add(entry);
        }
        if (next.Journal.Count > RpState.JournalLimit)
            next.Journal.RemoveRange(0, next.Journal.Count - RpState.JournalLimit);
        next.Validate();
        try { store.Save(next.Copy()); }
        catch
        {
            // Le résultat disque est potentiellement ambigu : interdire tout autre changement.
            writeFaulted = true;
            throw;
        }
        // L'état en mémoire n'avance qu'après confirmation de la sauvegarde.
        state = next;
    }
}
