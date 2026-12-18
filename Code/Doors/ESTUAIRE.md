# Brancher RpDoor sur Estuaire

RpDoor reprend le modèle des battants générés par `Mapping/Compact/sbox/pack_sbox.py`. Le pivot du battant est sur la charnière, et les battants d’une même entrée partagent un numéro. RpDoor peut donc remplacer EstuaireDoor composant pour composant. Il ajoute l’achat contre une clé d’inventaire, le verrou et l’autorité de l’hôte. EstuaireDoor bascule ses battants par un Rpc.Broadcast et ignore donc tout verrou.

| EstuaireDoor | RpDoor | Remarque |
| --- | --- | --- |
| `Entry` | `Entry` | Même rôle. 0 désigne un battant seul. |
| `Primary` | `Primary` | Le battant principal porte le titre, le verrou et l’état ouvert. Les autres le suivent. |
| `OpenAngle` (`delta_deg`) | `OpenAngle` | Même convention, en lacet autour du pivot. |
| `Speed` | `Speed` | RpDoor avance de `Speed × Δt` par image, avec un lissage. Une valeur de 2,5 donne environ 0,4 s. |
| `UseDistance` | — | La portée est fixée dans RpPlayer (72 unités à l’horizontale, autour du centre de l’entrée). |

À ajouter par le générateur sur chaque battant principal :

- `Kind` : `Publique` pour les bâtiments de service (mairie, police, pompiers…), `Achetable` pour les logements et commerces.
- `DeedKey` : une clé stable, par exemple `estuaire-entree-012`. Le générateur recrée les GUID à chaque export, donc une clé vide ferait perdre les titres à chaque régénération.
- `DoorName` : le nom affiché, par exemple le nom de l’entrée dans `entrances.json`.
- `Price` : le prix en crédits.

À régler sur chaque battant, principal ou non : `"NetworkMode": 2` (objet réseau). L’hôte anime les battants, puis s’appuie sur la réplication de la transformation.

La scène doit aussi contenir le joueur RP complet. Le générateur retire actuellement `RpPlayer` et `Dresser` du modèle de joueur. Il faut au minimum `RpPlayer` et l’objet `QuartierServer`, qui crée `PlayerJob`, `PlayerGear` et `ResidentRegistry`, ainsi que l’interface `QuartierHud` pour l’aide affichée devant les portes.
