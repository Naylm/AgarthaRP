# Agartha City — territoire pilote v0.2
**Prototype 3D original, pas une carte S&box publiée.** Le Quartier des Docks v0.1 est conservé à son origine. La v0.2 l'entoure et raccorde ses quatre sorties à un territoire carré de 2 km × 2 km (4 km²).

## Contenu généré
- **344 bâtiments** : 9 hérités des Docks et 335 nouveaux. Les nouveaux rez-de-chaussée possèdent une ouverture réelle et un mobilier minimal de démonstration ; les étages restent décoratifs.
- **29,49 km** de segments d'axes routiers supplémentaires (somme des lignes centrales du graphe, hors rues internes des Docks), 81 intersections, périphérique de 18 m, avenues de 14 m, autres voies de 8–12 m, carrefours, accès de stationnement et marquages. 970 places matérialisées annoncées par le générateur, dont certaines occupées par des véhicules de décor statiques.
- Services publics, centre-ville, industrie, commerce, logements, logistique, parcs sportifs et campagne. Hôpital, commissariat, caserne, mairie, justice, banque, concession, station-service, marché, gare routière, supermarché, entrepôts et maisons.
- **33 types de props originaux**, exportés chacun à l'origine locale, 5 288 placements supplémentaires intégrés aux maillages statiques (arbres, mobilier, éclairages, équipements RP et quelques véhicules décoratifs). Des proxies simples séparés accompagnent les modèles collidables ; quelques types non utilisés dans la version actuelle restent disponibles dans le catalogue.
- 25 nouveaux secteurs 400 × 400 m plus les 5 secteurs du quartier pilote. 60 fichiers FBX de ville (30 visuels, 30 collisions), 33 FBX de props réutilisables et 30 proxies de props ; 24 textures PBR de prototype héritées de v0.1. Les matériaux colorés supplémentaires et la correspondance des slots sont dans les scripts.
- Coordonnées métriques, Z-up. **Les FBX de la ville mémorisent tous la même origine mondiale** : importer les secteurs à (0,0,0), ne pas les repositionner arbitrairement.

## Aperçus réels du build
![Territoire entier](preview/overview.jpg)
![Centre et Docks](preview/downtown.jpg)
![Catalogue des props](preview/prop_catalogue.jpg)
![Rue](preview/street.jpg)

Autres rendus : [services](preview/services.jpg), [logistique](preview/logistics.jpg).
[Manifeste](preview/manifest.json) • [Validation](preview/validation.json) • [Catalogue](preview/catalogue.json).

Ces images montrent la géométrie réellement exportée. Elles ne sont ni des captures S&box ni un concept généré par image IA. Les matériaux restent procéduraux, les props volontairement low-poly et l'architecture répétitive. La végétation et le terrain sont plats et stylisés ; il n'y a pas de bâtiments AAA, de météo dynamique, de navmesh, de véhicules pilotables, d'étages aménagés ou de lumières interactives à ce stade.

## Reproduire sans le moteur
Prérequis : Python 3 (NumPy/Pillow pour les matériaux du pilote) et Blender 4.3+.
Depuis la racine du dépôt :
```bash
python Mapping/QuarterPilot/generate_materials.py
blender -b --python-exit-code 1 --python Mapping/QuarterPilot/build_quarter.py
blender -b --python-exit-code 1 --python Mapping/CityPrototype/build_city.py -- --render
blender -b --python-exit-code 1 --python Mapping/CityPrototype/validate_city.py
blender -b --python-exit-code 1 --python Mapping/CityPrototype/render_props.py
```
Sur Windows, utiliser le chemin complet de `blender.exe`. Retirer `-- --render` pour reconstruire plus vite. Les exports sont dans `Mapping/CityPrototype/generated`. Le pilote v0.1 est lu sans le modifier. Les cinq FBX visuels et cinq FBX de collision du pilote sont copiés sous les noms `pilot_*`.

### Structure des exports
- `city.blend` : scène source complète, les textures sont empaquetées.
- `models/` : FBX visuels et FBX de collision statiques par secteur ; utiliser uniquement une collision mesh statique elle-même, pas un hull global.
- `props/` : catalogue FBX à l'origine locale ; chaque modèle de décor est séparément réutilisable.
- `materials/` : textures *_color, *_normal, *_rough, 512 px.
- `buildings.json` : nouveaux bâtiments, usage, secteur, centre, taille, ouverture.
- `parcels.json` : zones par usage, rectangles métriques.
- `props_metadata/catalogue.json` : type, groupe, collision, FBX.
- `props_metadata/placements.csv` : coordonnées, yaw et échelle des props **déjà intégrés**. Utiliser uniquement pour remplacer/éditer des placements dans l'éditeur ; ne pas instancier une seconde fois les mêmes props.
- `manifest.json`, `validation.json` et six rendus JPEG.

## Intégration dans S&box (session de test)
1. Créer une scène **séparée** de staging. Ne jamais écraser le serveur en production.
2. Copier `models/` et `materials/` sous Assets/agartha/city_v02. Créer les .vmdl et matériaux via Asset Browser / ModelDoc. Vérifier le mapping UV, les slots, et la normal map. Le FBX ne transforme pas automatiquement le shader Blender en matériau S&box.
3. Vérifier l'unité d'import sur **un seul** secteur : 400 m ≈ 15 748 pouces/units S&box ; vue complète 2000 m ≈ 78 740 unités. Le FBX réimporté dans Blender mesure déjà 400 m. N'appliquer le facteur 39,37 que si le moteur ne l'a pas interprété automatiquement. Vérifier orientation et référence de hauteur.
4. Mettre les 30 secteurs statiques à la même origine ; associer chaque `*_collision.fbx` au modèle homonyme avec collision mesh statique (pas de convex hull sur un secteur entier). Le moteur doit être testé sur la première voie et une entrée avant de dupliquer le réglage. Ne pas importer les fichiers v0.1 en plus : ils sont déjà présents sous `pilot_*`.
5. **Uniquement si nécessaire**, importer les props individuels et leurs proxies dans un dossier dédié. Ils sont actuellement baked statiques, pas des GameObjects interactifs. Laisser le catalogue réutilisable pour remplacer progressivement les objets statiques par des prefabs C# (feu tricolore, portes, essence, containers, etc.).
6. Placer le spawn près de (-12, -11, 0.2) m dans les Docks, en confirmant les axes d'import. Installer sky / soleil, véritables éclairages et spawn véhicules. Contrôler les entrées, la boucle du périphérique, les carrefours et cheminements des garages. Les véhicules de décor ne sont pas conduisibles et leurs collisions sont simplifiées.
7. Le découpage réduit les maillages monolithiques ; il ne constitue **pas** un système dynamique de streaming ni un vrai LOD. Affiner collisions de gros props, rampes, LOD, matériaux, visibilités, sous-secteurs, et profiler en jeu. Le fait de générer 4km² ne prouve pas une capacité à 64/128 joueurs. Tester à 2, 16, 32, 64 puis 128 joueurs si le profilage le permet.

## Contrôles effectués hors moteur
Les 12 contrôles du rapport ont réussi : 8 778 points d'échantillonnage sur trois lignes par voie, quatre raccordements physiques du pilote, réseau connexe 25/25, ouverture de 335 entrées (2 010 rayons), absence de recouvrement des nouvelles empreintes de bâtiments, inventaire et réimport FBX d'un secteur de 400 m. Les rayons sont des contrôles géométriques, pas un test de conduite, traversée complète ou joueur avec capsule.

## Priorités suivantes
- Faire importer le territoire en jeu et mesurer le coût réel avant de détailler.
- Épaissir les quartiers denses, casser la grille répétitive, ajouter dénivelés, variété architecturale, intérieur complet des bâtiments de service et maisons.
- Remplacer les PBR temporaires et petits props par des ressources photogrammétriques compatibles/licenciées (sources listées dans le README du pilote). Lier les éléments réellement interactifs aux systèmes RP.
- Connecter le plan des propriétés et des métiers à `buildings.json`, définir points de spawn, zones de sécurité RP et tests multi-joueurs sur serveur de préproduction.
