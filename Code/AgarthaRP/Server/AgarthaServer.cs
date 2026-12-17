using System;
using System.Collections.Generic;
using System.Linq;
using Sandbox;
using AgarthaRP.Core;

namespace AgarthaRP.Server;

/// <summary>À placer une seule fois dans la scène de jeu, aux côtés du NetworkHelper existant.</summary>
public sealed class AgarthaServer : Component, Component.INetworkListener
{
    [Property] public bool AllowListenHostForDevelopment { get; set; }
    [Property] public int SalaryIntervalSeconds { get; set; } = 120;

    internal static AgarthaServer Instance { get; private set; }

    private sealed class Session
    {
        public Connection Connection { get; init; }
        public ulong SteamId { get; init; }
        public double NextSalary { get; set; }
        public double NextProfileRequest { get; set; }
        public double NextJobRequest { get; set; }
    }

    private readonly Dictionary<Guid, Session> sessions = new();
    private RpLedger ledger;
    private bool unavailable;
    private double nextMaintenance;
    private int SalaryInterval => Math.Clamp(SalaryIntervalSeconds, 30, 3600);
    private bool IsAuthoritative => Networking.IsHost &&
        (Networking.IsDedicatedServer || AllowListenHostForDevelopment);

    protected override void OnStart()
    {
        if (!IsAuthoritative || !Initialize()) return;
        // Réconciliation si le composant est activé après le début du lobby.
        foreach (var connection in Connection.All)
            if (connection.IsActive) OnActive(connection);
    }

    private bool Initialize()
    {
        if (!IsAuthoritative || unavailable) return false;
        if (ledger is not null) return true;
        if (Instance is not null && Instance != this)
        {
            Fail(new InvalidOperationException("Plusieurs composants AgarthaServer dans la scène."));
            return false;
        }
        try
        {
            ledger = new RpLedger(new SboxRpStore(!Networking.IsDedicatedServer));
            Instance = this;
            Log.Info("AgarthaRP : registre RP chargé.");
            return true;
        }
        catch (Exception ex) { Fail(ex); return false; }
    }

    public void OnActive(Connection connection)
    {
        if (!Initialize() || connection is null || !connection.IsActive) return;
        var id = connection.SteamId.ValueUnsigned;
        if (id == 0 || sessions.ContainsKey(connection.Id) ||
            sessions.Values.Any(session => session.SteamId == id))
            return;

        try
        {
            ledger.Register(id);
            sessions.Add(connection.Id, new Session
            {
                Connection = connection,
                SteamId = id,
                NextSalary = RealTime.NowDouble + SalaryInterval
            });
        }
        catch (Exception ex) { Fail(ex); }
    }

    public void OnDisconnected(Connection connection)
    {
        if (Networking.IsHost && connection is not null) sessions.Remove(connection.Id);
    }

    protected override void OnUpdate()
    {
        if (!IsAuthoritative || unavailable || ledger is null) return;
        var now = RealTime.NowDouble;
        if (now < nextMaintenance) return;
        nextMaintenance = now + 1;

        foreach (var key in sessions.Where(pair => !pair.Value.Connection.IsActive).Select(pair => pair.Key).ToArray())
            sessions.Remove(key);

        var due = sessions.Values.Where(session => now >= session.NextSalary).ToArray();
        if (due.Length == 0) return;
        try
        {
            ledger.PaySalaries(due.Select(session => session.SteamId));
            // Pas de rattrapage hors ligne ou de boucle de paiement après une pause.
            foreach (var session in due) session.NextSalary = now + SalaryInterval;
        }
        catch (Exception ex) { Fail(ex); }
    }

    private bool TrySession(Connection connection, out Session session)
    {
        session = null;
        return IsAuthoritative && !unavailable && ledger is not null &&
            connection is not null && connection.IsActive &&
            sessions.TryGetValue(connection.Id, out session) &&
            session.SteamId == connection.SteamId.ValueUnsigned;
    }

    // Aucun identifiant joueur provenant du client : seul le Connection authentifié est utilisé.
    internal bool TryRead(Connection connection, out PlayerProfile profile)
    {
        profile = null;
        if (!TrySession(connection, out var session)) return false;
        var now = RealTime.NowDouble;
        if (now < session.NextProfileRequest) return false;
        session.NextProfileRequest = now + 1;
        profile = ledger.Read(session.SteamId);
        return profile is not null;
    }

    internal bool TrySelectJob(Connection connection, string jobId, out PlayerProfile profile, out string message)
    {
        profile = null;
        message = "";
        if (!TrySession(connection, out var session)) return false;
        var now = RealTime.NowDouble;
        if (now < session.NextJobRequest) return false;
        // Limite aussi les demandes refusées, indépendamment du taux de rafraîchissement du HUD.
        session.NextJobRequest = now + 2;
        try
        {
            if (jobId is null || jobId.Length > 32)
                message = "Métier invalide.";
            else if (ledger.SelectPublicJob(session.SteamId, jobId, out message))
            {
                session.NextSalary = now + SalaryInterval;
                session.NextJobRequest = now + 15;
            }
            profile = ledger.Read(session.SteamId);
            return profile is not null;
        }
        catch (Exception ex) { Fail(ex); return false; }
    }

    private void Fail(Exception ex)
    {
        unavailable = true;
        Log.Error("AgarthaRP : service RP arrêté, vérifier les sauvegardes. " + ex.Message);
    }

    protected override void OnDestroy()
    {
        if (Instance == this) Instance = null;
        sessions.Clear();
    }
}
