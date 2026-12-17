using System;
using Sandbox;
using AgarthaRP.Core;

namespace AgarthaRP.Server;

/// <summary>Stockage de préproduction à deux générations. Une corruption bloque le démarrage.</summary>
internal sealed class SboxRpStore : IRpStore
{
    private readonly string prefix;

    public SboxRpStore(bool listenHost)
        => prefix = listenHost ? "agartha-dev-rp" : "agartha-rp";

    private string Slot(int index) => prefix + "-" + index + ".json";

    private RpState ReadSlot(int index)
    {
        if (!FileSystem.Data.FileExists(Slot(index))) return null;
        var state = FileSystem.Data.ReadJson<RpState>(Slot(index));
        if (state is null) throw new InvalidOperationException("Sauvegarde RP illisible : " + Slot(index));
        state.Validate();
        if (state.Revision % 2 != index || state.Revision == 0)
            throw new InvalidOperationException("Génération RP incohérente : " + Slot(index));
        return state;
    }

    public RpState Load()
    {
        var first = ReadSlot(0);
        var second = ReadSlot(1);
        if (first is not null && second is not null)
        {
            if (Math.Abs(first.Revision - second.Revision) != 1)
                throw new InvalidOperationException("Générations RP non consécutives.");
            return first.Revision > second.Revision ? first : second;
        }
        var only = first ?? second;
        if (only is not null && only.Revision != 1)
            throw new InvalidOperationException("Une génération RP manque. Restauration manuelle requise.");
        return only;
    }

    public void Save(RpState state)
    {
        state.Validate();
        // Détecte aussi un autre écrivain ou une manipulation en cours de jeu.
        if (state.Revision != (Load()?.Revision ?? 0) + 1)
            throw new InvalidOperationException("Conflit de révision RP.");
        var slot = (int)(state.Revision % 2);
        FileSystem.Data.WriteJson(Slot(slot), state);
        var verified = ReadSlot(slot);
        if (verified is null || verified.Revision != state.Revision)
            throw new InvalidOperationException("Échec de vérification de sauvegarde RP.");
    }
}
