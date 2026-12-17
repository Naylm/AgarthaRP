# Agartha Estuaire — v0.3
**Refonte du plan directeur**, sans grille carrée : nouvelle ville fictive originale inspirée de la logique urbaine de Nantes, et non une reproduction de ses rues, bâtiments, de son urbanisme cadastral ou d'une map existante. Les versions v0.1 et v0.2 restent disponibles sur leurs branches.

## Direction urbaine
- Fleuve sinueux et île centrale allongée, deux rives, cours d'eau secondaire et ponts.
- Centre historique dense irrégulier : rues rayonnantes et diagonales, parcelles orientées sur les courbes, façades plus variées, toits inclinés, mansardes, balcons et corniches, places publiques, chapelle et marché fictifs.
- Ancien quartier de chantiers sur l'île, grues portuaires originales, cales/esplanades, navettes fluviales de décor, promenade de quai. Quartiers industriels et résidentiels sur les rives.
- Périphérique courbe à deux rives, ponts et rues secondaires, emprises de terrain irrégulières, bois et relief doux en périphérie.
- La carte est représentée avec son vrai contour, **pas une dalle de 2 × 2 km**. Le découpage technique 500m sert uniquement à l'export et n'impose aucune trame aux rues.

Sources d'inspiration géographique générale (aucune donnée de carte ou ressource 3D copiée) : [parc des Chantiers](https://www.iledenantes.com/operations/parc-des-chantiers/), [histoire de l'île de Nantes](https://www.iledenantes.com/le-projet-de-lile/une-histoire/), [bords de Loire / Erdre](https://metropole.nantes.fr/que-faire-a-nantes/courir-a-nantes-le-parcours-qui-me-convient).

## Résultat réel
[Manifeste](preview/manifest.json) · [Validation](preview/validation.json) · [Catalogue de props](preview/props_catalogue.json)

![Plan réellement calculé à partir de la géométrie](preview/plan_overview.jpg)
![Vue réelle Blender](preview/overview.jpg)
![Île, fleuve, ponts](preview/island.jpg)
![Centre historique](preview/historic.jpg)
![Place de la Bourse](preview/plaza.jpg)

Autres rendus : [Rue historique](preview/historic_street.jpg), [depuis le pont](preview/bridge.jpg), [rue de l'île](preview/island_street.jpg). Les vues sont effectivement rendues dans Blender, pas des captures S&box, images de Nantes ou concepts générés.

## Reproduire
Préconditions : Blender 4.3+, Python pour les textures et aperçus (NumPy, Pillow), un Python avec GDAL/OGR et la bibliothèque GEOS C >=3.10 (fonction CDT, testé sous Linux avec GDAL et GEOS 3.13 fournis par l'environnement). Le plan est entièrement indépendant du moteur ; pour un PC Windows sans GDAL/GEOS, utiliser l'archive importable déjà construite. La génération n'est pas nécessaire pour importer les FBX.

Depuis la racine du dépôt :
```bash
python Mapping/QuarterPilot/generate_materials.py
blender -b --python-exit-code 1 --python Mapping/QuarterPilot/build_quarter.py
/usr/bin/python3 Mapping/RiverCity/plan_city.py
python Mapping/RiverCity/render_plan_preview.py
blender -b --python-exit-code 1 --python Mapping/RiverCity/build_river_city.py -- --render
blender -b --python-exit-code 1 --python Mapping/RiverCity/validate_river_city.py
```
Le générateur OGR/GEOS triangule les surfaces **irrégulières** à partir de polygones/buffers de lignes courbes, avec union des emprises routières. Les empreintes des bâtiments sont testées intégralement sur le terrain contre routes/espaces réservés et autres empreintes. Blender construit la géométrie locale orientée selon les angles des parcelles. Les outils et 33 props v0.2 sont utilisés comme base originale, enrichis de grues, embarcations, lanternes et équipements de place.
Tous les contenus exportables sont sous `generated/` : plan JSON, plan SVG, `river_city.blend`, meshes FBX visuels et physiquement séparés, props séparés à leur origine, textures PBR de prototype, liste d'entrées, placements CSV, rapports et images. Les données générées ne sont pas suivies dans Git, mais les sources/aperçus le sont.

## Intégration dans S&box
1. Créer une scène de staging distincte. **Ne pas superposer v0.1/v0.2 et v0.3** : ce nouveau tracé remplace le plan, import unique des modèles `R*_visual.fbx` et leurs `R*_collision.fbx`. Les secteurs gardent une origine mondiale commune, en mètres Z-up.
2. Sur un seul secteur vérifier les axes et l'échelle (500 m ≈ 19 685 pouces S&box) en ModelDoc. Les FBX ont une unité métrique déclarée ; ne pas doubler une conversion déjà faite par l'importeur.
3. Recréer/remapper les matériaux de rendu et les PBR natifs. Les textures Blender PNG sont réutilisables, shaders Blender et look de l'eau ne sont **pas automatiquement convertis**. Eau, tramway, navettes et voitures de décor ne sont pas interactifs. L'eau n'a pas de collision de nage ; garde-fous du territoire et zones d'eau à créer en jeu. Les terres et tabliers sont des surfaces de collision triangulées statiques, choisir le mesh statique plutôt qu'une enveloppe convexe.
4. Les props sont intégrés aux maillages pour ce blocage, et les FBX individuels sont fournis pour remplacement par prefabs interactifs. Ne pas replacer le CSV en doublon. Les rez-de-chaussée explicitement ouverts sont répertoriés dans `entrances.json`. Les autres bâtiments servent de décor et les étages ne sont pas accessibles pour le moment. Choisir le spawn près d'une chaussée ou d'une place après validation de la capsule et des axes.
5. Le centre possède des sections étroites. Tester la maniabilité, collisions aux ponts/rampes, roues des véhicules, traversées piétonnes et entrées. Mesurer FPS et serveur (trajets, streaming/LOD, mémoire, 64/128 joueurs) avant de toucher la production. Le découpage n'est pas un système de streaming réel.

## Limites honnêtes
Prototype plus organique, et non version photoréaliste. Certaines façades restent modulaires et répétitives, arbres low-poly, intérieurs minimaux, nombreux bâtiments de décor, eau non simulée, tramway et ponts provisoires. La surface inclut l'eau et les franges boisées ; la superficie terrestre est indiquée dans le manifeste. Les performances multijoueurs et la compilation S&box ne sont pas validées. La géométrie sera raffinée en zones prioritaires plutôt qu'en essayant de tout détailler immédiatement.
