using Sandbox;
using AgarthaRP.Core;
using AgarthaRP.Server;

namespace AgarthaRP.Player;

/// <summary>À placer sur la racine du prefab joueur, dont le propriétaire réseau est le joueur.</summary>
public sealed class AgarthaPlayerLink : Component
{
    // État de présentation local : jamais utilisé par le serveur pour calculer un solde.
    public bool ProfileReady { get; private set; }
    public int Wallet { get; private set; }
    public string JobId { get; private set; } = "";
    public string Message { get; private set; } = "";

    private double nextRefresh;

    public bool IsLocalPlayer => !Networking.IsDedicatedServer && !IsProxy &&
        Connection.Local is not null && Network.Active && Network.OwnerId == Connection.Local.Id;

    protected override void OnUpdate()
    {
        if (!IsLocalPlayer) return;
        var now = RealTime.NowDouble;
        if (now < nextRefresh) return;
        nextRefresh = now + 3;
        RequestProfile();
    }

    private Connection ValidCaller()
    {
        if (!Networking.IsHost || !Network.Active) return null;
        // En test listen-server, l'appel local n'a pas toujours de caller RPC distant.
        var caller = Rpc.Caller ?? (!Networking.IsDedicatedServer ? Connection.Local : null);
        return caller is not null && caller.IsActive && caller.Id == Network.OwnerId ? caller : null;
    }

    [Rpc.Host(NetFlags.OwnerOnly)]
    public void RequestProfile()
    {
        var caller = ValidCaller();
        var server = AgarthaServer.Instance;
        if (caller is null || server is null || server.Scene != Scene) return;
        if (server.TryRead(caller, out var profile))
            ReceiveProfile(profile.Wallet, profile.JobId, "");
    }

    [Rpc.Host(NetFlags.OwnerOnly)]
    public void RequestJob(string jobId)
    {
        var caller = ValidCaller();
        var server = AgarthaServer.Instance;
        if (caller is null || server is null || server.Scene != Scene) return;
        if (server.TrySelectJob(caller, jobId, out var profile, out var message))
            ReceiveProfile(profile.Wallet, profile.JobId, message);
    }

    // Le solde n'est pas une propriété Sync globale : seul le propriétaire reçoit sa réponse.
    [Rpc.Owner(NetFlags.HostOnly)]
    private void ReceiveProfile(int wallet, string jobId, string message)
    {
        if (!IsLocalPlayer || wallet < 0 || wallet > RpLedger.MaximumBalance ||
            JobCatalog.Find(jobId) is null) return;
        Wallet = wallet;
        JobId = jobId;
        if (!string.IsNullOrEmpty(message)) Message = message;
        ProfileReady = true;
    }
}
