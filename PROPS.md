# Bibliothèque de props et matériaux — AgarthaRP

**Lot pilote à récupérer : [8 modèles et 4 matières Poly Haven déjà versionnés](https://github.com/Naylm/AgarthaRP/tree/assets/polyhaven-starter/Assets/ThirdParty/PolyHaven) — [PR #5](https://github.com/Naylm/AgarthaRP/pull/5). Import dans S&box restant à effectuer.**

**Sélection du 17 décembre 2026 — Estuaire V0.4 et futures versions.**  
Objectif : remplacer progressivement les formes et textures provisoires par des assets réalistes, réutilisables dans S&box, en priorité pour les intérieurs visitables et les espaces publics. Ce fichier est un catalogue de liens, pas une liste de dépendances déjà installées. Les pages référencées ont été consultées ; aucun modèle tiers n'a été importé ni testé dans l'éditeur de jeu.

## 1. S&box : commencer par les assets natifs

| Source | Usage | Licence |
|---|---|---|
| [Catalogue officiel des modèles](https://sbox.game/ugc/model) | Props prêts à référencer dans le moteur, rechercher par nom anglais | Par objet |
| [Catalogue officiel des matériaux](https://sbox.game/ugc/material) | Matériaux natifs pour la voirie et les bâtiments | Par objet |
| [Facepunch — tous les assets](https://sbox.game/facepunch/~assets) | Mobilier, équipements urbains, végétation, portes et matériaux ; filtrer **Model / Material** et **CC0** | Mixte : CC0 et No License, vérifier individuellement |
| [Steam Workshop S&box](https://steamcommunity.com/app/590830/workshop/) | Chercher des packs de modèles et de matériaux ; vérifier qu'il s'agit de fichiers sources éditables pour le développement | Par élément |
| [Asset Workshop — documentation](https://sbox.game/dev/doc/assets/asset-workshop) | Installation de packs éditables directement depuis l'éditeur | Par pack |
| [Cloud Assets — documentation](https://sbox.game/dev/doc/assets/resources/cloud-assets) | Référencer les modèles et les matériaux individuels du Cloud Browser | Par asset |

Depuis la mise à jour de décembre 2026, l'Asset Workshop permet d'installer un dossier de sources dans un projet. Dans l'éditeur, ouvrir **View → Asset Workshop**, sélectionner un pack, contrôler le dossier de destination et les fichiers, puis installer. Une simple subscription Steam à un contenu jouable n'est pas forcément un pack de sources.

### Props natifs avec fiche individuelle et licence CC0 affichée

Les identifiants ci-dessous correspondent aux pages de modèles consultées. Ils sont des candidats pour le catalogue RP ; leur rendu, pivot, collision, disponibilité en jeu et taille finale restent à vérifier dans le projet.

| Objet | Lien | Identifiant | Zone |
|---|---|---|---|
| Banc de parc classique | [Old Bench](https://sbox.game/facepunch/old_bench) | `facepunch.old_bench` | Places, quais, jardins |
| Banc moderne | [Bench](https://sbox.game/facepunch/bench_plastic) | `facepunch.bench_plastic` | Arrêts, trottoirs |
| Support à vélos | [Bike Rack](https://sbox.game/facepunch/bike_rack) | `facepunch.bike_rack` | Centre-ville, parkings |
| Armoire technique | [Street Cabinet Old](https://sbox.game/facepunch/streetcabinetold) | `facepunch.streetcabinetold` | Rues, pied des immeubles |
| Distributeur bancaire | [ATM](https://sbox.game/facepunch/atm) | `facepunch.atm` | Banque, commerces |
| Fenêtre ancienne | [Old Window](https://sbox.game/facepunch/old_window) | `facepunch.old_window` | Façades historiques |
| Cuisinière | [Old Cooker](https://sbox.game/facepunch/old_cooker) | `facepunch.old_cooker` | Cuisine, logements |
| Gobelet à café | [Coffee Cup](https://sbox.game/facepunch/coffee_cup) | `facepunch.coffee_cup` | Café, bureau |

Autres noms **référencés en CC0 dans le catalogue Facepunch** à rechercher dans le Cloud Browser ou le catalogue ci-dessus : `Coffee Table a`, `Round Table a`, `Street Cabinet Medium`, `Street Cabinet Small`, `Telephone Box`, `One Way Sign`, `Tree Oak Small a`, `Tree Oak Dry Small a`, `Zebra Crossing`, `Floor Rough Asphalt`, `Floor Pavement Tile a`, `Plaster Wall 03 hs`, `Wooden Flooring c`. Aucun identifiant de package n'est supposé pour ces entrées.

## 2. Bibliothèques gratuites et réalistes (à privilégier)

| Bibliothèque | Intérêt pour Estuaire | Licence publiée / format |
|---|---|---|
| [Poly Haven — modèles](https://polyhaven.com/models) | Meubles, décoration, électroménager, végétation, éclairages, équipements | [CC0](https://polyhaven.com/license) ; FBX, glTF, BLEND suivant l'asset |
| [Poly Haven — textures](https://polyhaven.com/textures) | Photomatériaux (pierre, enrobé, bois, enduits, trottoirs) | [CC0](https://polyhaven.com/license) ; cartes PBR |
| [ambientCG](https://ambientcg.com/) | Nombreux matériaux, scans de surfaces et objets 3D | [CC0](https://docs.ambientcg.com/license/) ; ZIP de cartes PBR, formats 3D selon l'asset |
| [ambientCG — façades](https://ambientcg.com/list?category=Facade,FacadeSubstance&sort=latest) | Variations de murs et de façades ; attention, une façade texturée ne crée pas de vraie ouverture | CC0 ; certaines ressources sont des matériaux Substance, préférer les cartes PBR exportées |
| [cgbookcase](https://www.cgbookcase.com/textures) | Matières de sol, écorces, plaques d'égout et détails urbains | CC0 ; textures PBR |
| [Share Textures](https://www.sharetextures.com/) | Sols, murs, bois, revêtements et quelques modèles | Le site annonce un usage libre, y compris commercial ; contrôler le CC0 sur le fichier choisi |

### Poly Haven — raccourcis par métier ou zone

- [Mobilier](https://polyhaven.com/models/furniture) — chaises, tables, canapés, rangements.
- [Cuisine et aliments](https://polyhaven.com/models/food-kitchen) — café, restaurant, épicerie.
- [Éclairage](https://polyhaven.com/models/lighting) — lampes et luminaires.
- [Électroménager / électronique](https://polyhaven.com/models/electronics-appliances) — appareils et petits équipements.
- [Architecture](https://polyhaven.com/models/architecture) — détails de bâtiments et menuiserie.
- [Industrie et infrastructures](https://polyhaven.com/models/industrial-infrastructure) — docks et ateliers.
- [Conteneurs et rangement](https://polyhaven.com/models/containers-storage) — stocks, caisses et accessoires.
- [Bureau et papeterie](https://polyhaven.com/models/office-stationery) — mairie, commissariat, bureaux.
- [Nature](https://polyhaven.com/models/nature) — végétation et espaces verts.
- [Véhicules et transport](https://polyhaven.com/models/vehicles-transport) — décor de rue ; aucune logique de conduite incluse.

### Sélection de modèles concrets — CC0, à importer

| Priorité | Modèle | Affectation |
|---|---|---|
| P1 | [Round Wooden Table 01](https://polyhaven.com/a/round_wooden_table_01) | Tables de café et restaurant |
| P1 | [Painted Wooden Chair 01](https://polyhaven.com/a/painted_wooden_chair_01) | Chaises de salle |
| P1 | [Outdoor Table Chair Set 01](https://polyhaven.com/a/outdoor_table_chair_set_01) | Terrasses pliantes |
| P1 | [Bar Chair Round 01](https://polyhaven.com/a/bar_chair_round_01) | Tabourets de bar |
| P1 | [Wooden Display Shelves 01](https://polyhaven.com/a/wooden_display_shelves_01) | Épicerie, pharmacie, commerces |
| P1 | [Steel Frame Shelves 01](https://polyhaven.com/a/steel_frame_shelves_01) | Réserves, boutiques et entrepôts |
| P1 | [Wooden Lantern 01](https://polyhaven.com/a/wooden_lantern_01) | Décor de caractère |
| P1 | [Metal Office Desk](https://polyhaven.com/a/metal_office_desk) | Commissariat, mairie, bureaux |
| P1 | [Modern Wooden Cabinet](https://polyhaven.com/a/modern_wooden_cabinet) | Logements et accueil |
| P1 | [Modular Metal Gutter](https://polyhaven.com/a/modular_metal_gutter) | Gouttières et descentes réalistes |
| P2 | [Modular Street Seating](https://polyhaven.com/a/modular_street_seating) | Places et île |
| P2 | [Wooden Picnic Table](https://polyhaven.com/a/wooden_picnic_table) | Parcs, promenade |
| P2 | [Plastic Monobloc Chair 01](https://polyhaven.com/a/plastic_monobloc_chair_01) | Extérieurs, cours et arrière-boutiques |
| P2 | [Barrel 03](https://polyhaven.com/a/barrel_03) | Ateliers et décors de stockage |
| P2 | [Hand Truck](https://polyhaven.com/a/hand_truck) | Entrepôts et livraisons |
| P2 | [Tool Cart](https://polyhaven.com/a/tool_cart) | Garages et ateliers |

Les objets de Poly Haven sont souvent détaillés : télécharger une résolution raisonnable, contrôler le nombre de triangles et créer si nécessaire une version optimisée adaptée à la distance d'observation.

## 3. Textures à remplacer en priorité dans la V0.4

Toutes les entrées de cette table sont sous CC0, sauf indication contraire. Les noms de la colonne de gauche sont des familles existantes ou futures, pas des chemins de matériaux natifs déjà créés.

| Surface du prototype | Matière réaliste candidate | Usage |
|---|---|---|
| asphalt | [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) / [Asphalt 03](https://polyhaven.com/a/asphalt_03) | Routes principales et secondaires |
| paving | [Pavement 01](https://polyhaven.com/a/pavement_01) | Trottoirs |
| paving | [Paving Stones 036 (ambientCG)](https://ambientcg.com/view?id=PavingStones036) / [Cobblestone Floor 07](https://polyhaven.com/a/cobblestone_floor_07) | Places et vieilles rues |
| concrete | [Patterned Concrete Pavers 02](https://polyhaven.com/a/patterned_concrete_pavers_02) | Esplanades et zones modernes |
| stone | [Old Sandstone 02](https://polyhaven.com/a/old_sandstone_02) / [Stone Wall 03](https://polyhaven.com/a/stone_wall_03) | Soubassements et parements ; choisir une teinte locale cohérente |
| plaster | [White Plaster Rough 01](https://polyhaven.com/a/white_plaster_rough_01) | Façades et murs intérieurs |
| brick | [Rough Plaster Brick](https://polyhaven.com/a/rough_plaster_brick) | Façades et patrimoine industriel |
| wood | [Brown Planks 08](https://polyhaven.com/a/brown_planks_08) | Sols et habillages bois |
| variation | [Cobblestone Embedded Asphalt](https://polyhaven.com/a/cobblestone_embedded_asphalt) | Réparations de chaussée et transitions |
| divers | [cgbookcase — textures](https://www.cgbookcase.com/textures) | Plaques d'égout, sols, salissures et écorces |

Pour l'ardoise, le béton des quais, la terre et le métal, continuer dans les bibliothèques ci-dessus ; retenir des surfaces assorties après un test d'échelle et d'éclairage. Des decals de fissures, taches et traces d'eau apporteront une variation locale. Des corniches, cadres, garde-corps et embrasures doivent rester en géométrie quand leur silhouette est visible.

## 4. Solutions de secours (style simplifié)

À utiliser pour des tests fonctionnels ou lorsque l'objet est très éloigné, pas comme choix artistique principal : leur style est plus low-poly que ce que nous recherchons pour Estuaire.

- [Quaternius — Ultimate House Interior Pack](https://quaternius.com/packs/ultimatehomeinterior.html) : 123 modèles, portes, fenêtres, cuisine, salle de bain ; CC0, FBX/OBJ/BLEND.
- [Quaternius — Furniture Pack](https://quaternius.com/packs/furniture.html) : CC0, FBX/OBJ/BLEND.
- [Quaternius — Ultimate Furniture Pack](https://quaternius.com/packs/ultimatefurniture.html) : CC0, FBX/OBJ/BLEND.
- [Kenney — Furniture Kit](https://kenney.nl/assets/furniture-kit) : CC0, mobilier stylisé.
- [Kenney — Factory Kit](https://kenney.nl/assets/factory-kit) : CC0, équipement industriel stylisé.

## 5. À chercher ce soir dans l'Asset Workshop

Mots-clés à saisir dans Asset Workshop / Cloud Browser (ces termes sont des recherches, pas des noms de packs vérifiés). Préférer CC0 et sources originales. Si aucun lot convenable n'est disponible, modéliser les éléments manquants à partir d'une référence.

| Zone | Mots-clés anglais / types de props à retenir |
|---|---|
| Café / restaurant | `cafe furniture`, `bistro chair`, `booth seating`, `coffee machine`, `counter`, `pendant light`, `dishware`, `commercial fridge` |
| Supérette / pharmacie | `grocery shelf`, `cash register`, `checkout counter`, `display fridge`, `shopping basket`, `medicine shelf` |
| Hôpital | `hospital bed`, `medical trolley`, `wheelchair`, `patient monitor`, `waiting chair`, `reception desk` |
| Commissariat / mairie / banque | `office furniture`, `reception`, `file cabinet`, `locker`, `office computer`, `security gate` |
| Appartements | `apartment furniture`, `kitchen cabinet`, `bathroom`, `bed`, `sofa`, `radiator`, `wood door` |
| Quais et voirie | `street furniture`, `street lamp`, `bollard`, `trash bin`, `bus shelter`, `manhole cover`, `bicycle rack`, `european street signs` |
| Architecture | `french facade`, `stone window frame`, `balcony railing`, `shutters`, `roof slate`, `shop front`, `gutter` |
| Garage, port, industrie | `warehouse props`, `pallet`, `shipping container`, `dock bollard`, `workbench`, `vehicle lift`, `tool cabinet` |
| Parcs | `deciduous tree`, `hedge`, `planter`, `flower bed`, `park bench` |

Ne pas installer un pack uniquement parce qu'il est visible sur le Workshop. Vérifier la licence de l'asset original, les dépendances, la qualité, l'absence de fichiers propriétaires provenant d'autres jeux et la provenance des textures. Aucun pack communautaire Steam nommé n'a pu être confirmé comme pack de sources éditables et réutilisables lors de cette recherche.

## 6. Intégration dans le projet

### Acquisition et licence

- Le dépôt AgarthaRP est public : privilégier les assets originaux sous CC0. Conserver un lien source, le nom de l'auteur, la licence, la date et la version de chaque asset acquis, même si le crédit n'est pas obligatoire.
- `No License` ne vaut pas autorisation de republier les fichiers sources. Obtenir une autorisation explicite si nécessaire ; ne pas les commiter tant que les droits ne sont pas établis. Ne pas redistribuer de fichiers extraits de jeux tiers.
- Pour chaque acquisition, inscrire une ligne dans un futur registre `Assets/ThirdParty/ASSET_SOURCES.csv` avec `name,author,source_url,license,downloaded_on,version,local_path,engine_status`. N'y inscrire que les ressources réellement acquises.
- Les modèles lourds et les sources de travail peuvent être conservés séparément ; versionner les ressources nécessaires à la construction du jeu selon leurs licences, en surveillant la taille du dépôt.

### Import technique (documentation officielle)

1. Ouvrir le véritable projet S&box sur une scène d'essai, puis récupérer un petit lot de props natifs. Pour un asset Cloud, le sélectionner dans l'éditeur. Pour un pack éditable, passer par [Asset Workshop](https://sbox.game/dev/doc/assets/asset-workshop).
2. Pour un modèle externe, télécharger le FBX quand disponible ; sinon importer le GLTF/BLEND dans Blender, optimiser puis exporter en FBX binaire. [ModelDoc](https://sbox.game/dev/doc/editor/model-editor) prend en charge les formats FBX et OBJ. Vérifier axes, unité, pivot et UV sur une chaise et une porte avant d'importer par lots.
3. Créer le matériau natif avec les cartes séparées. Suivant les [conventions S&box](https://sbox.game/dev/doc/assets/naming-conventions), nommer par exemple `pierre_color.png`, `pierre_normal.png`, `pierre_rough.png`, `pierre_ao.png` ; contrôler le sens de la normale, l'espace couleur et l'échelle de répétition. Ne pas affecter une carte AO/Rough/Metal empaquetée à un canal entier sans la séparer. Choix de départ : 1K pour les petits props répétitifs, 2K pour les surfaces proches, 4K seulement si le gain est justifié.
4. Organiser les nouveaux fichiers sous un dossier dédié, par exemple `Assets/Props/Agartha/` (ameublement, commerces, voirie, santé, industrie, végétation) et `Assets/Materials/Agartha/`. Les ressources installées qui ont des références internes doivent garder leurs chemins compatibles.
5. Pour remplacer un objet prototype déjà intégré à un maillage statique de la V0.4, retirer son ancien maillage et sa collision de la génération avant de placer le nouveau prop. Ne pas simplement le superposer au décor. Conserver des collisions simples et séparées des détails visuels.
6. Préparer les prefabs interactifs séparément du décor : porte, caisse enregistreuse, distributeur, rangement ; logique C# et permissions côté serveur selon l'usage. Les battants de `doors.json` restent indépendants et les passages ne doivent jamais être bouchés.
7. Tester visuellement au niveau des yeux d'un joueur, vérifier les collisions, les passages, les véhicules et l'occupation mémoire. Ne pas rendre chaque petit prop physique ou synchronisé. Mesurer les performances à 64 puis 128 joueurs avant toute validation prod.

## 7. Ordre de travail recommandé sur Estuaire

- [ ] **Lot pilote** : le café du quai des Verriers. Une dizaine de props d'intérieur, une terrasse, un sol bois, des murs réalistes et des luminaires. Vérifier le confort de circulation, les ouvertures et les matériaux en jeu.
- [ ] **Lot voirie** : remplacer asphalte, pavés, bordures et mobilier sur la place et les quais ; ajouter des variantes de matériaux.
- [ ] **Lot bâtiments RP** : banque, commissariat, mairie, hôpital, supermarché, appartements. Aménager les zones utiles au gameplay en profondeur.
- [ ] **Lot industrie** : entrepôts, garage, chantiers et promenade portuaire.
- [ ] **Lot optimisation** : collisions, réemploi des matériaux, variantes, LOD si utile, rendu à distance, test réseau et temps de chargement.

Ne pas installer toutes les bibliothèques d'un coup. Valider un premier bâtiment réaliste de bout en bout, puis appliquer le même niveau de qualité aux autres lieux accessibles. Pour la géométrie historique, créer des modules originaux complémentaires lorsqu'un pack ne correspond pas au style souhaité.
