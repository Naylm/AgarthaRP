using System;
using System.Collections.Generic;

namespace AgarthaRP.Core;

public sealed record JobDefinition(string Id, string Name, int Salary, bool IsPublic);

public static class JobCatalog
{
    public const string DefaultJob = "citizen";
    private static readonly JobDefinition[] Definitions =
    {
        new("citizen", "Citoyen", 45, true),
        new("courier", "Livreur", 65, true),
        new("maintenance", "Technicien", 70, true),
        new("merchant", "Commerçant", 60, true),
        new("police", "Policier", 85, false),
        new("medical", "Médecin", 85, false)
    };

    public static IReadOnlyList<JobDefinition> All { get; } = Array.AsReadOnly(Definitions);

    public static JobDefinition Find(string id)
    {
        foreach (var job in Definitions)
            if (string.Equals(job.Id, id, StringComparison.Ordinal))
                return job;
        return null;
    }
}
