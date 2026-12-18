/// <summary>
/// Règles d'argent communes au salaire, aux livraisons et au guichet.
/// Aucune dépendance au moteur : testées en .NET pur par Tests/AgarthaRP.Core.Tests.
/// </summary>
public static class Money
{
	/// <summary>Plafond d'un solde (espèces ou compte), bien en dessous de int.MaxValue.</summary>
	public const int MaximumBalance = 100_000_000;

	/// <summary>Vrai si <paramref name="amount"/> peut être ajouté à <paramref name="balance"/> sans dépasser le plafond.</summary>
	public static bool CanCredit( int balance, int amount ) =>
		balance is >= 0 and <= MaximumBalance && amount > 0 && amount <= MaximumBalance - balance;

	/// <summary>Vrai si <paramref name="amount"/> peut passer d'une réserve à une autre (dépôt, retrait ou transfert).</summary>
	public static bool CanMove( int available, int destination, int amount ) =>
		amount > 0 && amount <= available && CanCredit( destination, amount );
}
