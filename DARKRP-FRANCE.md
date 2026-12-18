# DarkRP France

## État du projet

- Le serveur Linux existant est déjà lancé via `sbox.service` d’après la validation de Nay. Il héberge `facepunch.sandbox` avec `thieves.rpdowntown3t`, sous le compte de service `sbox`.
- Le développement du gamemode se fait sur Windows dans `quartier_rp.sbproj`. La scène de démarrage est désormais `downtown.scene`. Le quartier des Tilleuls reste accessible dans les assets.
- La scène locale `scenes/downtown.scene` charge le paquet public `thieves.rpdowntown3t`. Elle contient quatre apparitions, le menu métiers et une tournée de livraison avec un dépôt et deux relais. La carte de production reste à choisir. [Fiche de RP Downtown](https://sbox.game/thieves/rpdowntown3t)

## Métiers

En mode **Play**, **J** ou **F4** ouvre le catalogue. Le serveur fixe le grade, vérifie le quota et contrôle les habilitations. Un salaire est versé après cinq minutes dans le même métier. Le poste et le solde d’un compte Steam sont sauvegardés par l’hôte dans les données du jeu. Les salaires, les quotas, les grades et les permissions sont définis dans `Code/Jobs/JobConfig.cs`.

Pour donner un poste sur habilitation, créer `darkrp-jobs/approvals.json` dans le dossier `FileSystem.Data` du gamemode **sur l’hôte**. Remplacer la clé d’exemple par le SteamID64 du joueur et utiliser les identifiants de métier et de grade du catalogue.

```json
{
  "STEAMID64_DU_JOUEUR": {
    "police": "cadet",
    "medecin": "titulaire"
  }
}
```

Le grade attribué par le staff détermine les permissions disponibles pour les futurs systèmes, notamment les arrestations et les soins.

## Tenues et inventaire

Chaque métier a une tenue et un kit de deux à quatre objets. Le serveur place le kit dans l’inventaire lors de l’apparition ou du changement de métier. Les touches **1 à 6** sélectionnent les cases visibles et la **molette** parcourt les cases occupées dans les deux sens. La couleur de chaque objet est reprise dans la barre. Appuyer à nouveau sur la même touche, ou sélectionner une case vide, range l’objet. **C** passe en troisième personne et **F** allume la lampe si elle figure dans l’inventaire. Une fois la radio équipée, un clic gauche envoie un signal de disponibilité aux collègues de la même faction munis d’une radio.

Le livreur reçoit le bordereau et la lampe. Le colis vient du dépôt et occupe une case libre. Le bon relais retire le colis et verse 45 crédits. La caisse à outils et l’extincteur restent des accessoires RP équipables. Les soins, la réparation et l’extinction demandent leurs propres systèmes de jeu. Les références aux modèles Facepunch sont déclarées dans `Code/Jobs/JobLoadouts.cs` et leurs fichiers sont récupérés par s&box à la compilation. [Lampe](https://sbox.game/facepunch/w_flashlight) · [Carton](https://sbox.game/facepunch/cardboard_box) · [Extincteur](https://sbox.game/facepunch/fireextinguisher/) · [Caisse à outils](https://sbox.game/facepunch/toolchesttopbox)

Les autres objets sont construits dans `Code/Jobs/GearModels.cs`. En troisième personne, les objets équipés suivent le point de prise `hold_R` du personnage. Downtown utilise des modèles Facepunch installés dans le cache de l’éditeur pour le mobilier des relais. [Comptoir](https://sbox.game/facepunch/office_desk) · [Caisse de transit](https://sbox.game/facepunch/wooden_crate_02) · [Tasse](https://sbox.game/facepunch/mug_01)

## Suite prévue

1. Choisir la carte de production et y placer les apparitions et les interactions du gamemode.
2. Ajouter la banque, l’inventaire et les propriétés, puis les systèmes de police, de justice, d’entreprises et de véhicules.
3. Ajouter le panel staff, les journaux et la modération, puis préparer les tests de charge, la publication et les outils communautaires.
