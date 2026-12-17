[System.Flags]
public enum JobPermission
{
	None = 0,
	FactionRadio = 1,
	Arrest = 2,
	Fine = 4,
	RequestWarrant = 8,
	ApproveWarrant = 16,
	Treat = 32,
	Rescue = 64,
	Repair = 128,
	Trade = 256,
	ManageFaction = 512
}

public sealed record JobGrade( string Id, string Name, int Salary, JobPermission Permissions = JobPermission.None );

public sealed record JobDefinition( string Id, string Name, string Faction, string Description, int Slots,
	JobGrade[] Grades, bool RequiresApproval = false, string Equipment = "" );
