# Agartha City — Quartier des Docks · v0.1

Prototype **original** indépendant du serveur actif. 200 × 200 mètres (4 hectares), à échelle métrique, avec boucle carrossable et avenue centrale. Ce n'est pas la ville finale de 4 km² ni une map compilée dans S&box.

## Ce qui est livré
- Disposition éditable dans `layout.json`.
- Neuf bâtiments originaux : halles, cafés, résidences, mairie, garage, concession, entrepôt et maison du parc. Les neuf rez-de-chaussée ont des ouvertures réelles et un aménagement minimal. Étages fermés et décoratifs à ce stade.
- Une avenue de 14 m, des voies de 8 m, boucle périphérique, marquages, trottoirs, 18 places délimitées, passages de véhicules vers l'atelier et le parking.
- Mobilier urbain, lampadaires, arbres stylisés, vitrines, enseignes et détails architecturaux.
- 8 matériaux PBR originaux (24 PNG : couleur, normal, rugosité) générés hors ligne en 512 px. **Ce sont des matériaux procéduraux de prototype, pas des scans photographiques.** Aucune ressource externe n'est nécessaire pour reconstruire le prototype.
- 5 secteurs FBX visuels et 5 FBX de collision séparés, même origine. Aucun collider convexe géant : le mesh de collision doit conserver les passages de portes.
- Fichier Blender généré, rendus et rapport de validation.

## Reconstruire sans l'éditeur S&box
Installer Python 3, NumPy et Pillow (si non présents), et Blender 4.3 ou compatible.
Depuis ce dossier :
```bash
python -m pip install numpy pillow
python generate_materials.py
blender -b --python-exit-code 1 --python build_quarter.py -- --render
blender -b --python-exit-code 1 --python validate_quarter.py
```
Sur Windows, utiliser le chemin complet de `blender.exe` si absent du PATH. Retirer `-- --render` après `build_quarter.py` pour reconstruire rapidement sans rendu.
Les fichiers sont générés sous `generated/`. Ne pas modifier le résultat généré pour changer le plan : modifier la source, ou sauvegarder les retouches Blender dans une autre scène.

## Ce soir : intégration S&box (sur une branche de test)

1. Ouvrir le véritable projet local AgarthaRP. Ne pas modifier le serveur publié. Créer une scène séparée `quarter_pilot`.
2. Copier `generated/materials/*.png` et `generated/models/*_visual.fbx` et `*_collision.fbx` dans des sous-dossiers de `Assets/agartha/quarter/`. Les FBX sont en mètres côté Blender et portent une unité FBX ; S&box emploie les pouces. **Vérifier sur une première voie que 8 m valent environ 315 unités et que la largeur totale vaut 7874 unités ; ajuster l'import une seule fois si nécessaire.** Ne pas appliquer aveuglément une conversion double.
3. Dans Asset Browser, créer les matériaux à partir de chaque fichier *_color.png. Les suffixes *_normal et *_rough correspondent à la convention officielle. Vérifier la normal map et l'échelle UV. Pour les matériaux unis du FBX (métal, vitrages, peinture, etc.), créer/remapper les slots dans ModelDoc avec les paramètres indiqués dans le générateur. Le FBX ne garantit pas la conversion automatique des shaders Blender. Les vitrages de prototype sont opaques.
4. Créer un modèle rendu par secteur avec les FBX visuels. Créer une collision de type mesh statique à partir des FBX de collision correspondants (ou reconstruire en meshes de mapping séparés si l'import n'offre pas cette option). Ne pas choisir un unique hull : il fermerait les portes et les ilots. Vérifier les réglages de collision et les dimensions avant de copier aux cinq secteurs. Placer les cinq modèles à la même origine, sans rotation ni mise à l'échelle supplémentaire.
5. Placer le spawn près de (-12, -11, 0.2) mètres en tenant compte des axes importés ; vérifier que le joueur apparaît au-dessus du sol. Installer soleil/sky, éclairage intérieur, contrôler portes, rayons de braquage, suspension aux accès, collisions et visibilité. Les lampadaires ne projettent pas encore de vraie lumière dans le jeu.
6. Lancer en local avec un véhicule **déjà approuvé/importé par le projet**. Tester la boucle entière, les intersections, le parking, les accès garage. Ensuite configurer les portes interactives, droits de propriétés, spawn véhicule et entités RP. Ne pas ajouter de dépendance à un gamemode tiers sans revue.
7. Le rendu pré-calculé Blender ne prouve pas les performances en jeu. Mesurer FPS, temps frame serveur, mémoire, réplication et latence sur serveur de staging (2, 16, 32, 64 joueurs puis 128 si stable). Découper davantage les secteurs / ajouter LOD et visibilités selon le profilage.

## Priorités visuelles après import
Remplacer progressivement les PBR procéduraux par une sélection cohérente de photogrammétrie, à échelle physique correcte, puis ajouter decals d'usure, éclairages, végétation détaillée, fenêtres et intérieurs. Préférer textures répétables 1–2K et n'employer 4K qu'aux surfaces clés. Les détails et mobilier du prototype sont des volumes simples, pas une finition AAA.

- [Poly Haven](https://polyhaven.com/textures) — scans PBR, [licence CC0](https://polyhaven.com/license).
- [ambientCG](https://ambientcg.com/) — matériaux, [licence CC0](https://docs.ambientcg.com/license/).
- [S&box : outils de mapping](https://sbox.game/dev/doc/editor/mapping/)
- [S&box : ModelDoc](https://sbox.game/learn/facepunch/modeldoc-basics)
- [S&box : conventions de textures](https://sbox.game/dev/doc/assets/naming-conventions)

## Critère de passage à la grande ville
Une boucle de conduite validée, des rez-de-chaussée utilisables, matériaux sans erreurs, éclairages cohérents, performances mesurées. Seulement après cela : étendre la carte en îlots modulaires, enrichir les intérieurs et le gameplay. Ne pas déployer cette branche tant que le vrai projet S&box n'a pas été vérifié.

## Aperçus réels du build Blender v0.1
![Vue aérienne Blender](preview/aerial.jpg)
![Vue de rue Blender](preview/street.jpg)

[Manifeste](preview/manifest.json) · [Rapport de validation](preview/validation.json) : 26 contrôles Blender réussis, dont 222 points d'échantillonnage sur les voies et le contrôle de libre passage dans les 9 portes. Le FBX des routes réimporté dans Blender mesure bien 200 × 200 m. Aucun test S&box réalisé.
