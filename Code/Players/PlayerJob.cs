using System;

public sealed class PlayerJob : Component
{
	[Sync( SyncFlags.FromHost )] public bool Ready { get; private set; }
	[Sync( SyncFlags.FromHost )] public string JobId { get; private set; } = JobConfig.DefaultJob;
	[Sync( SyncFlags.FromHost )] public string GradeId { get; private set; }
	[Sync( SyncFlags.FromHost )] public int Balance { get; private set; } = JobConfig.StartBalance;
	[Sync( SyncFlags.FromHost )] public string Feedback { get; private set; }

	public JobDefinition Job => JobConfig.Find( JobId ) ?? JobConfig.Find( JobConfig.DefaultJob );
	public JobGrade Grade => Job.Grades.FirstOrDefault( grade => grade.Id == GradeId ) ?? Job.Grades[0];
	public bool MenuOpen { get; set; }

	private ulong accountId;
	private TimeUntil nextPayday;
	private TimeSince timeSinceRequest = 2;

	public void Initialize( Connection owner )
	{
		if ( !Networking.IsHost || Ready || owner != GameObject.Network.Owner )
			return;

		accountId = owner.SteamId.AccountType == SteamId.AccountTypes.Individual ? owner.SteamId.ValueUnsigned : 0;
		try
		{
			var profile = Components.Get<ResidentRegistry>().Open( accountId );
			Restore( profile, false );
			Ready = true;
			Components.Get<ResidentRegistry>().RestoreDelivery();
		}
		catch ( Exception error )
		{
			Feedback = "Profil indisponible. Un administrateur doit vérifier la sauvegarde.";
			Log.Warning( $"Métiers RP, chargement du profil impossible. {error.Message}" );
		}
	}

	[Rpc.Host( NetFlags.OwnerOnly )]
	public void RequestJob( string id )
	{
		if ( Rpc.Caller == GameObject.Network.Owner )
			ChangeJob( id );
	}

	public bool ChangeJob( string id )
	{
		if ( !Networking.IsHost || !Ready || timeSinceRequest < 0.6f )
			return false;

		timeSinceRequest = 0;
		var job = JobConfig.Find( id );
		if ( job is null )
			return Reject( "Ce métier est introuvable." );
		if ( JobId == job.Id )
			return Reject( "Tu occupes déjà ce poste." );
		if ( Components.Get<RpPlayer>()?.HasParcel == true )
			return Reject( "Termine ta livraison avant de changer de métier." );

		var grade = JobManager.GradeFor( job, accountId );
		if ( grade is null )
			return Reject( "Ce métier nécessite une habilitation du staff." );
		if ( IsFull( job ) )
			return Reject( "Toutes les places de ce métier sont prises." );
		if ( !Components.Get<ResidentRegistry>().SaveJob( new JobProfile( job.Id, Balance ) ) )
			return Reject( "La sauvegarde a échoué. Ton métier reste le même." );

		ApplyJob( job, grade );
		Feedback = $"Nouveau poste · {job.Name}";
		return true;
	}

	public bool HasPermission( JobPermission permission )
	{
		if ( !Networking.IsHost || !Ready )
			return false;
		var grade = JobManager.GradeFor( Job, accountId );
		return grade is not null && (grade.Permissions & permission) == permission;
	}

	public void RefreshCash( int balance )
	{
		if ( Networking.IsHost ) Balance = balance;
	}

	public bool TryCredit( int amount, bool delivered = false )
	{
		if ( !Networking.IsHost || !Ready || amount <= 0 || amount > int.MaxValue - Balance )
			return false;

		var balance = Balance + amount;
		if ( !Components.Get<ResidentRegistry>().SaveJob( new JobProfile( JobId, balance ), delivered ? "Livraison" : "Salaire", delivered ) )
			return false;
		Balance = balance;
		return true;
	}

	protected override void OnUpdate()
	{
		if ( !Networking.IsHost || !Ready || !nextPayday )
			return;

		nextPayday = JobConfig.PaydaySeconds;
		var grade = JobManager.GradeFor( Job, accountId );
		if ( grade is null )
		{
			var citizen = JobConfig.Find( JobConfig.DefaultJob );
			ApplyJob( citizen, citizen.Grades[0] );
			Feedback = "L’habilitation de ton métier a expiré.";
			return;
		}

		GradeId = grade.Id;
		if ( grade.Salary > 0 && TryCredit( grade.Salary ) )
			Feedback = $"Salaire versé · +{grade.Salary} cr";
	}

	public void Restore( JobProfile profile, bool resetKit )
	{
		if ( !Networking.IsHost ) return;
		Balance = Math.Max( 0, profile.Balance );
		var job = JobConfig.Find( profile.JobId );
		var grade = job is null ? null : JobManager.GradeFor( job, accountId );
		if ( grade is null || IsFull( job ) )
		{
			job = JobConfig.Find( JobConfig.DefaultJob );
			grade = job.Grades[0];
			Feedback = "Ton poste précédent est indisponible. Tu rejoins les citoyens.";
		}
		ApplyJob( job, grade, resetKit );
	}

	private bool IsFull( JobDefinition job ) => job.Slots > 0 &&
		Scene.GetAllComponents<PlayerJob>().Count( p => p != this && p.Ready && p.JobId == job.Id ) >= job.Slots;

	private void ApplyJob( JobDefinition job, JobGrade grade, bool resetKit = false )
	{
		if ( resetKit || !Ready || JobId != job.Id || GradeId != grade.Id )
			Components.Get<PlayerGear>()?.AssignJobKit( job, grade );
		JobId = job.Id;
		GradeId = grade.Id;
		nextPayday = JobConfig.PaydaySeconds;
	}

	private bool Reject( string message )
	{
		Feedback = message;
		return false;
	}
}
