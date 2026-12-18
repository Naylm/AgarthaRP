using System;

public sealed record JobProfile( string JobId, int Balance );

public static class JobManager
{
	private const string Directory = "darkrp-jobs";
	private const string AccessFile = Directory + "/approvals.json";

	public static int Occupied( Scene scene, string jobId ) =>
		scene.GetAllComponents<PlayerJob>().Count( player => player.Ready && player.JobId == jobId );

	public static JobGrade GradeFor( JobDefinition job, ulong accountId )
	{
		if ( !job.RequiresApproval )
			return job.Grades[0];
		if ( accountId == 0 )
			return null;

		try
		{
			var data = FileSystem.Data.ReadJsonOrDefault<Dictionary<string, Dictionary<string, string>>>( AccessFile );
			if ( data is not null && data.TryGetValue( accountId.ToString(), out var jobs ) &&
				jobs is not null && jobs.TryGetValue( job.Id, out var gradeId ) )
				return job.Grades.FirstOrDefault( grade => grade.Id == gradeId );
		}
		catch ( Exception error )
		{
			Log.Warning( $"Métiers RP, lecture des habilitations impossible. {error.Message}" );
		}
		return null;
	}

	public static JobProfile ReadProfile( ulong accountId )
	{
		var fallback = new JobProfile( JobConfig.DefaultJob, JobConfig.StartBalance );
		if ( accountId == 0 || !FileSystem.Data.FileExists( ProfilePath( accountId ) ) )
			return fallback;

		return FileSystem.Data.ReadJson<JobProfile>( ProfilePath( accountId ) )
			?? throw new InvalidOperationException( "Profil RP illisible." );
	}

	public static bool SaveProfile( ulong accountId, JobProfile profile )
	{
		if ( accountId == 0 )
			return true;
		try
		{
			FileSystem.Data.CreateDirectory( Directory );
			FileSystem.Data.WriteJson( ProfilePath( accountId ), profile );
			return true;
		}
		catch ( Exception error )
		{
			Log.Warning( $"Métiers RP, sauvegarde impossible. {error.Message}" );
			return false;
		}
	}

	private static string ProfilePath( ulong accountId ) => $"{Directory}/{accountId}.json";
}
