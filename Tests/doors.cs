// Test d’intégration des portes, sur n’importe quelle scène qui contient une porte achetable libre
// et le joueur RP (RpPlayer, PlayerJob, ResidentRegistry). Play avec un seul client local.
var scene = Game.ActiveScene;
var player = scene.GetAllComponents<PlayerJob>().Single(x=>!x.IsProxy);
var rp = player.Components.Get<RpPlayer>();
var reg = player.Components.Get<ResidentRegistry>();
var gear = player.Components.Get<PlayerGear>();
var door = scene.GetAllComponents<RpDoor>().FirstOrDefault(x=>x.IsLeader && x.CanBeBought && x.HasValidKey && x.Price<=300)
 ?? throw new Exception("Aucune porte achetable libre à 300 cr ou moins dans la scène.");
if (!player.Ready || reg == null) throw new Exception("Joueur indisponible.");
var account = typeof(PlayerJob).GetField("accountId",System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
var original = (ulong)account.GetValue(player);
var position = player.WorldPosition;
const ulong fixture = 18446744073709550678ul;
var paths = new[] { $"darkrp-jobs/{fixture}.json", $"darkrp-residents/{fixture}.0.json", $"darkrp-residents/{fixture}.1.json" };
if(paths.Any(p=>FileSystem.Data.FileExists(p))) throw new Exception("Compte de test déjà présent.");
async Task Pause() => await Task.Delay(500,cancellationToken);
void Check(bool ok,string detail) { if (!ok) throw new Exception(detail); }
void AtDoor() { player.WorldPosition=door.HandlePosition.WithZ(door.WorldPosition.z); player.Components.Get<Rigidbody>().Velocity=Vector3.Zero; }
try
{
 account.SetValue(player,fixture);
 Check(JobManager.SaveProfile(fixture,new JobProfile("citoyen",300)),"Fixture");
 player.Restore(reg.Open(fixture),true);
 reg.CreateResident("Aline","Porte","polo"); await Pause();
 var first=reg.ActiveId;
 Check(player.Balance==300,"Solde de départ");
 AtDoor(); await Pause();
 Check(rp.NearbyDoor==door,"Porte hors de portée");
 rp.UseDoor(RpPlayer.DoorRequest.Key); await Pause();
 Check(!door.IsOwned && player.Balance==300,"Achat sans confirmation");
 rp.UseDoor(RpPlayer.DoorRequest.Key); await Pause();
 Check(door.IsOwned && door.OwnerResident==first && door.IsLocked && player.Balance==300-door.Price,"Achat confirmé");
 Check(ResidentStore.Load(fixture).Current.Doors.Single().Key==door.Key,"Titre enregistré avec le débit");
 Check(gear.HasKey(door.Key) && JobLoadouts.FindItem(DoorKeys.ItemId(door.Key))?.Name=="Clé · "+door.Label,"Clé dans l’inventaire");
 rp.UseDoor(RpPlayer.DoorRequest.Toggle); await Pause();
 Check(!door.IsOpen,"Ouverture verrouillée");
 rp.UseDoor(RpPlayer.DoorRequest.Key); await Pause();
 rp.UseDoor(RpPlayer.DoorRequest.Toggle); await Pause();
 Check(!door.IsLocked && door.IsOpen,"Déverrouillage et ouverture");
 reg.CreateResident("Bruno","Voisin","veste"); await Pause();
 AtDoor();
 rp.UseDoor(RpPlayer.DoorRequest.Key); await Pause();
 Check(!gear.HasKey(door.Key) && !door.IsLocked && door.OwnerResident==first,"Sans clé pour un autre personnage");
 reg.SelectResident(first.ToString()); await Pause();
 Check(gear.HasKey(door.Key),"Clé rendue au propriétaire");
 DoorDeeds.Reset();
 Check(DoorDeeds.Find(door.Key)?.Resident==first,"Index reconstruit depuis le registre");
 AtDoor();
 rp.UseDoor(RpPlayer.DoorRequest.Sell); await Pause();
 rp.UseDoor(RpPlayer.DoorRequest.Sell); await Pause();
 var refund=door.ResalePrice(door.Price);
 Check(!door.IsOwned && player.Balance==300-door.Price+refund,"Revente");
 Check(ResidentStore.Load(fixture).Current.Doors.Length==0 && !gear.HasKey(door.Key),"Titre et clé retirés");
 return new {Door=door.Label, Key=door.Key, Price=door.Price, Refund=refund, Cash=player.Balance};
}
finally
{
 account.SetValue(player,original);
 player.Restore(reg.Open(original),true);
 reg.RestoreDelivery();
 player.WorldPosition=position;
 foreach(var path in paths) if(FileSystem.Data.FileExists(path)) FileSystem.Data.DeleteFile(path);
 DoorDeeds.Reset();
 door.ApplyTitle(DoorDeeds.Find(door.Key));
}
