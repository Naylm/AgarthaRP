var scene = Game.ActiveScene;
var player = scene.GetAllComponents<PlayerJob>().Single(x=>!x.IsProxy);
var reg = player.Components.Get<ResidentRegistry>();
if (!player.Ready || reg == null) throw new Exception("Joueur indisponible.");
var account = typeof(PlayerJob).GetField("accountId",System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
var original = (ulong)account.GetValue(player);
var position = player.WorldPosition;
const ulong fixture = 18446744073709550677ul;
var paths = new[] { $"darkrp-jobs/{fixture}.json", $"darkrp-residents/{fixture}.0.json", $"darkrp-residents/{fixture}.1.json" };
if(paths.Any(p=>FileSystem.Data.FileExists(p))) throw new Exception("Compte de test déjà présent.");
async Task Pause() => await Task.Delay(500,cancellationToken);
void Check(bool ok,string detail) { if (!ok) throw new Exception(detail); }
try
{
 account.SetValue(player,fixture);
 Check(JobManager.SaveProfile(fixture,new JobProfile("livreur",317)),"Fixture");
 player.Restore(reg.Open(fixture),true);
 scene.GetAllComponents<QuartierHud>().Single().OpenRegistry();
 await Pause();
 Check(reg.Limit >= 2 && reg.Ids.Length==0,"Ouverture du registre");
 reg.CreateResident("<x>","Durand","polo"); await Pause();
 Check(reg.Ids.Length==0,"Validation du nom");
 reg.CreateResident("Éloïse","Saint-Clair","veste"); await Pause();
 var first=reg.ActiveId;
 Check(reg.FullName=="Éloïse Saint-Clair" && player.Balance==317 && player.JobId=="livreur","Reprise historique");
 Check(player.TryCredit(45),"Crédit");
 reg.CreateResident("Léon","Martin","polo"); await Pause();
 Check(reg.ActiveId!=first && player.Balance==JobConfig.StartBalance && player.JobId=="citoyen","Isolation du second personnage");
 reg.SelectResident(Guid.NewGuid().ToString()); await Pause();
 Check(reg.FullName=="Léon Martin","ID inconnu");
 reg.SelectResident(first.ToString()); await Pause();
 Check(player.Balance==362 && player.JobId=="livreur","Restauration après sélection");
 Check(JobManager.ReadProfile(fixture).Balance==317,"Ancien profil modifié");
 Check(player.Components.Get<PlayerGear>().TryTakeDeliveryParcel(),"Colis");
 reg.SelectResident(reg.Ids[1]); await Pause();
 Check(reg.ActiveId==first,"Changement avec colis");
 var loaded=reg.Open(fixture);
 player.Restore(loaded,true);
 reg.RestoreDelivery();
 Check(player.Components.Get<PlayerGear>().HasDeliveryParcel,"Reprise du colis après relecture");
 player.Components.Get<PlayerGear>().TryDeliverParcel(45);
 var counter=scene.GetAllComponents<RpStation>().Single(x=>x.Kind==RpStation.StationKind.EtatCivil);
 player.WorldPosition=counter.WorldPosition+Vector3.Left*28;
 player.Components.Get<Rigidbody>().Velocity=Vector3.Zero;
 reg.RequestList(); await Pause();
 var statement=reg.StatementRevision;
 reg.MoveMoney(first,statement,80,true); await Pause();
 Check(player.Balance==327 && reg.BankShown==80,"Dépôt");
 reg.MoveMoney(first,statement,80,true); await Pause();
 Check(player.Balance==327 && reg.BankShown==80,"Double présentation");
 reg.MoveMoney(first,reg.StatementRevision,81,false); await Pause();
 Check(player.Balance==327 && reg.BankShown==80,"Retrait sans provision");
 reg.MoveMoney(first,reg.StatementRevision,-1,true); await Pause();
 Check(player.Balance==327 && reg.BankShown==80,"Montant négatif");
 reg.MoveMoney(first,reg.StatementRevision,20,false); await Pause();
 Check(player.Balance==347 && reg.BankShown==60,"Retrait");
 player.WorldPosition=scene.GetAllComponents<RpStation>().Single(x=>x.Kind==RpStation.StationKind.Cafe).WorldPosition;
 reg.MoveMoney(first,reg.StatementRevision,20,false); await Pause();
 Check(player.Balance==347 && reg.BankShown==60,"Retrait à distance");
 var saved = ResidentStore.Load(fixture);
 bool refused=false;
 try { ResidentStore.Commit(fixture,saved with { Revision=saved.Revision-1 }); }
 catch (InvalidOperationException) { refused=true; }
 Check(refused && ResidentStore.Load(fixture).Revision==saved.Revision,"Écrivain périmé");
 Check(saved.Current.Cash==347 && saved.Current.Bank==60 && !saved.Current.Parcel && saved.Current.ToCafe && saved.Active==first,"Relecture");
 FileSystem.Data.WriteAllText(paths[1+(int)(saved.Revision%2)],"{");
 var recovered=ResidentStore.Load(fixture);
 Check(recovered.Revision==saved.Revision-1,"Récupération sur copie précédente");
 return new {Legacy=317, First=first, Cash=saved.Current.Cash, Bank=saved.Current.Bank, Saved=saved.Revision, Recovered=recovered.Revision, Cabinet=counter.WorldPosition};
}
finally
{
 account.SetValue(player,original);
 player.Restore(reg.Open(original),true);
 reg.RestoreDelivery();
 player.WorldPosition=position;
 foreach(var path in paths) if(FileSystem.Data.FileExists(path)) FileSystem.Data.DeleteFile(path);
}
