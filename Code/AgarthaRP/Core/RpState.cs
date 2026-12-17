using System;
using System.Collections.Generic;

namespace AgarthaRP.Core;

public sealed class PlayerProfile
{
    public ulong SteamId { get; set; }
    public string JobId { get; set; } = "";
    public int Wallet { get; set; }

    internal PlayerProfile Copy() => new() { SteamId = SteamId, JobId = JobId, Wallet = Wallet };
}

public sealed class RpEvent
{
    public long Revision { get; set; }
    public string Kind { get; set; } = "";
    public ulong PlayerId { get; set; }
    public ulong OtherPlayerId { get; set; }
    public int Amount { get; set; }
    public string Detail { get; set; } = "";

    internal RpEvent Copy() => new()
    {
        Revision = Revision, Kind = Kind, PlayerId = PlayerId, OtherPlayerId = OtherPlayerId,
        Amount = Amount, Detail = Detail
    };
}

public sealed class RpState
{
    public const int CurrentSchema = 1;
    public const int JournalLimit = 256;
    public int SchemaVersion { get; set; }
    public long Revision { get; set; }
    public Dictionary<ulong, PlayerProfile> Players { get; set; } = new();
    public List<RpEvent> Journal { get; set; } = new();

    public static RpState Empty() => new() { SchemaVersion = CurrentSchema };

    public void Validate()
    {
        if (SchemaVersion != CurrentSchema || Revision < 0 || Players is null || Journal is null)
            throw new InvalidOperationException("État RP invalide ou version non prise en charge.");
        foreach (var entry in Players)
        {
            var player = entry.Value;
            if (entry.Key == 0 || player is null || player.SteamId != entry.Key ||
                player.Wallet < 0 || player.Wallet > RpLedger.MaximumBalance ||
                JobCatalog.Find(player.JobId) is null)
                throw new InvalidOperationException("Profil RP invalide.");
        }
        if (Journal.Count > JournalLimit)
            throw new InvalidOperationException("Journal RP trop volumineux.");
        foreach (var entry in Journal)
            if (entry is null || entry.Revision <= 0 || entry.Revision > Revision ||
                entry.PlayerId == 0 || !Players.ContainsKey(entry.PlayerId) ||
                string.IsNullOrEmpty(entry.Kind) || entry.Amount < 0)
                throw new InvalidOperationException("Entrée de journal invalide.");
    }

    public RpState Copy()
    {
        var clone = new RpState { SchemaVersion = SchemaVersion, Revision = Revision };
        foreach (var entry in Players)
            clone.Players.Add(entry.Key, entry.Value.Copy());
        foreach (var entry in Journal)
            clone.Journal.Add(entry.Copy());
        return clone;
    }
}

public interface IRpStore
{
    // Null seulement si aucune sauvegarde n'existe. Une sauvegarde invalide doit lever une erreur.
    RpState Load();
    // Toute erreur d'écriture doit lever une exception.
    void Save(RpState state);
}
