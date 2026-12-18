var scene = Game.ActiveScene;
var gear = scene.GetAllComponents<PlayerGear>().Single(x=>!x.IsProxy);
var controller = gear.Components.Get<PlayerController>();
var flags = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic;
var update = typeof(PlayerGear).GetMethod("OnUpdate", flags);
var equipped = gear.EquippedItemId;
var view = controller.ThirdPerson;

void Press(string action)
{
	Input.SetLastAction(action,false);
	Input.SetAction(action,true);
	try { update.Invoke(gear,null); }
	finally { Input.Clear(action); }
}

void Scroll(float amount)
{
	var oldWheel = Input.MouseWheel;
	Input.MouseWheel = new Vector2(0,amount);
	try { update.Invoke(gear,null); }
	finally { Input.MouseWheel = oldWheel; }
}

try
{
	if (PlayerGear.Capacity != 6 || !Enumerable.Range(1,6).All(i=>Input.GetButtonOrigin($"Slot{i}") == i.ToString()))
		throw new Exception("Les six raccourcis ne sont pas liés correctement.");

	Press("Slot6");
	if (gear.ActiveItem is not null) throw new Exception("Une case vide doit ranger l’objet.");
	Scroll(-1);
	if (gear.EquippedItemId != gear.ItemIds[0]) throw new Exception("Le défilement avant ne prend pas le premier objet.");
	Scroll(1);
	if (gear.EquippedItemId != gear.ItemIds[^1]) throw new Exception("Le défilement arrière ne revient pas au dernier objet.");
	Scroll(-1);
	if (gear.EquippedItemId != gear.ItemIds[0]) throw new Exception("Le défilement ne boucle pas vers le premier objet.");

	controller.ThirdPerson = true;
	update.Invoke(gear,null);
	var mount = (GameObject)typeof(PlayerGear).GetField("heldProp",flags).GetValue(gear);
	if (!mount.IsValid() || !mount.Enabled || !controller.Renderer.TryGetBoneTransform("hold_R",out var grip))
		throw new Exception("Le modèle ou la prise dans la main est introuvable.");
	var offset = Vector3.DistanceBetween(mount.WorldPosition,grip.Position);
	if (offset > 1)
		throw new Exception("L’objet n’est pas placé dans la main.");

	var stations=scene.GetAllComponents<RpStation>().Where(x=>x.Kind is RpStation.StationKind.Marche or RpStation.StationKind.Cafe or RpStation.StationKind.Garage).ToArray();
	var counters=stations.Select(x=>new {
		x.Label, Models=x.GameObject.Children.Single(y=>y.Name=="Mobilier du relais").Children.Count(y=>y.Components.Get<ModelRenderer>()?.Model is {IsError:false})
	}).ToArray();
	if(counters.Length!=3||counters.Any(x=>x.Models<3)) throw new Exception("Mobilier de livraison incomplet.");
	return new { Scene=scene.Name, playerJob=gear.Employment.JobId, SlotKeys=Enumerable.Range(1,6).Select(i=>Input.GetButtonOrigin($"Slot{i}")).ToArray(),
		CyclesBothWays=true, CurrentItem=gear.ActiveItem.Name, GripOffset=offset, Relays=counters };
}
finally
{
	controller.ThirdPerson = view;
	var slot=gear.ItemIds.IndexOf(equipped);
	if (slot >= 0)
		gear.SelectSlot(slot,equipped,false);
	else
		gear.SelectSlot(5,null,false);
}
