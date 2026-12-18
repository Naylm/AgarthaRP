using System;

public sealed partial class ResidentRegistry : Component
{
	[Sync( SyncFlags.FromHost )] public Guid ActiveId { get; private set; }
	[Sync( SyncFlags.FromHost )] public string FullName { get; private set; }
	[Sync( SyncFlags.FromHost )] public string Outfit { get; private set; }
	public string[] Names { get; private set; } = [];
	public string[] Ids { get; private set; } = [];
	public string Message { get; private set; }
	public int Limit { get; private set; }
	private ResidentAccount account;
	private ulong steam;
	private TimeSince sinceRequest = 2;
	private PlayerJob Job => Components.Get<PlayerJob>();

	public JobProfile Open( ulong id )
	{
		steam = id;
		account = ResidentStore.Load( steam );
		ApplyIdentity();
		var current = account.Current;
		return current is null ? JobManager.ReadProfile( steam ) : new( current.JobId, current.Cash );
	}

	public bool SaveJob( JobProfile profile, string reason = "Métier", bool delivered = false )
	{
		if ( !Networking.IsHost || account is null ) return false;
		if ( account.Current is not { } current ) return JobManager.SaveProfile( steam, profile );
		var updated = current.Record( reason, profile.Balance - current.Cash, 0 ) with { JobId = profile.JobId };
		if ( delivered ) updated = updated with { Parcel = false, ToCafe = !current.ToCafe };
		return Save( account.Update( updated ) );
	}

	public bool StartDelivery()
	{
		if ( !Networking.IsHost || account is null ) return false;
		if ( account.Current is not { } current ) return true;
		return !current.Parcel && Save( account.Update( current with { Parcel = true } ) );
	}

	public void RestoreDelivery()
	{
		if ( !Networking.IsHost ) return;
		var current = account?.Current;
		Components.Get<RpPlayer>().RestoreRoute( current?.ToCafe == true );
		var gear = Components.Get<PlayerGear>();
		if ( current?.Parcel == true && Job.JobId == JobConfig.CourierJob && !gear.HasDeliveryParcel )
			gear.ItemIds.Add( JobLoadouts.DeliveryParcel.Id );
	}

	public int BankShown { get; private set; }
	public string[] Statement { get; private set; } = [];
	public long StatementRevision { get; private set; }
	public bool AtCounter => Components.Get<RpPlayer>()?.NearbyStation?.Kind == RpStation.StationKind.EtatCivil;

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void MoveMoney( Guid expectedResident, long revision, int amount, bool deposit )
	{
		if ( !AcceptRequest() ) return;
		var current = account.Current;
		if ( !AtCounter || current is null || current.Id != expectedResident || revision != account.Revision )
		{ SendList( "Opération expirée. Présente-toi au guichet et vérifie ton solde." ); return; }
		int available = deposit ? current.Cash : current.Bank;
		int destination = deposit ? current.Bank : current.Cash;
		if ( amount <= 0 || amount > available || amount > int.MaxValue - destination )
		{ SendList( "Montant invalide ou fonds insuffisants." ); return; }
		int change = deposit ? amount : -amount;
		var updated = current.Record( deposit ? "Dépôt" : "Retrait", -change, change );
		if ( !Save( account.Update( updated ) ) ) { SendList( "Opération impossible à enregistrer." ); return; }
		Job.RefreshCash( updated.Cash );
		SendList( "Opération enregistrée." );
	}

	private bool Save( ResidentAccount next )
	{
		try { account = ResidentStore.Commit( steam, next ); return true; }
		catch ( Exception error ) { Log.Warning( $"Registre RP · écriture impossible · {error.Message}" ); return false; }
	}

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void RequestList()
	{
		if ( AcceptRequest() ) SendList( "" );
	}

	private bool AcceptRequest()
	{
		if ( !Networking.IsHost || Rpc.Caller != Network.Owner || Job?.Ready != true || account is null || sinceRequest < 0.3f ) return false;
		sinceRequest = 0;
		return true;
	}

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void CreateResident( string first, string last, string outfit )
	{
		if ( !AcceptRequest() ) return;
		first = first?.Trim();
		last = last?.Trim();
		if ( !ResidentStore.ValidName( first ) || !ResidentStore.ValidName( last ) || outfit is not ("polo" or "veste") )
		{ SendList( "Utilise de 2 à 24 lettres par nom, avec espace, trait d’union ou apostrophe." ); return; }
		if ( account.People.Length >= RpSettings.Current.CharacterSlots ) { SendList( "Tous tes emplacements sont occupés." ); return; }
		if ( account.People.Any( p => string.Equals( p.First, first, StringComparison.OrdinalIgnoreCase ) && string.Equals( p.Last, last, StringComparison.OrdinalIgnoreCase ) ) )
		{ SendList( "Ce nom existe déjà dans ton registre." ); return; }
		bool initial = account.People.Length == 0;
		var person = new Resident( Guid.NewGuid(), first, last, outfit, initial ? Job.JobId : JobConfig.DefaultJob,
			initial ? Job.Balance : JobConfig.StartBalance, DateTime.UtcNow ) { ToCafe = initial && Components.Get<RpPlayer>().DeliverToCafe };
		Activate( person, account with { People = account.People.Append( person ).ToArray() } );
	}

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void SelectResident( string id )
	{
		if ( !AcceptRequest() ) return;
		if ( !Guid.TryParse( id, out var guid ) || account.People.FirstOrDefault( p => p.Id == guid ) is not { } person )
		{ SendList( "Cette identité est indisponible." ); return; }
		if ( guid == ActiveId ) { SendList( "Cette identité est déjà active." ); return; }
		Activate( person, account );
	}

	private void Activate( Resident person, ResidentAccount next )
	{
		if ( Components.Get<RpPlayer>()?.HasParcel == true ) { SendList( "Remets ton colis avant de changer d’identité." ); return; }
		if ( !Save( next with { Active = person.Id } ) ) { SendList( "Écriture impossible. Réessaie après vérification du registre." ); return; }
		ApplyIdentity();
		Job.Restore( new( person.JobId, person.Cash ), true );
		RestoreDelivery();
		SendList( "Identité active · " + FullName );
	}

	private void ApplyIdentity()
	{
		var person = account.Current;
		ActiveId = person?.Id ?? Guid.Empty;
		FullName = person is null ? null : $"{person.First} {person.Last}";
		Outfit = person?.Outfit;
	}

	private void SendList( string message ) => ReceiveList( account.People.Select( p => p.First + " " + p.Last ).ToArray(),
		account.People.Select( p => p.Id.ToString() ).ToArray(), RpSettings.Current.CharacterSlots, message,
		account.Revision, account.Current?.Bank ?? 0, account.Current?.History.TakeLast( 4 ).Reverse()
			.Select( x => $"{x.Reason} · espèces {x.CashChange:+0;-0;0} · compte {x.BankChange:+0;-0;0}" ).ToArray() ?? [] );

	[Rpc.Owner( NetFlags.HostOnly )]
	private void ReceiveList( string[] names, string[] ids, int limit, string message, long revision, int bank, string[] statement )
	{
		Names = names;
		Ids = ids;
		Limit = limit;
		Message = message;
		StatementRevision = revision;
		BankShown = bank;
		Statement = statement;
	}
}
