# Estuaire v58 : venelles, placettes et jardins clos

- **Rues** : 37 venelles et petites rues pavées, 13 placettes (`venelles_plan.py`), bordées d'environ 490 maisons étroites.
- **Recoins** : lanternes murales, puits, pots, bancs, jardins clos de murs, potagers, linge, cabanons, kiosque, jeux, pétanque (`recoins.py`).
- **Boulevard des Remparts** : terre-plein planté.
- **Performance** : murs pleins et bandeaux fusionnés dans les secteurs (moins d'objets que la v57 malgré 65 % de bâtiments en plus).

![Plan](preview/v58_plan.png)
![Bourg](preview/v58_bourg.jpg)
![Placette](preview/v58_placette.jpg)

---

# Estuaire v57 : ville ligérienne réaliste

- **Façades** : kit français original (`sbox/kit/kit_francais.py`) à la place des modules new-yorkais ; devantures en bois peint ; fenêtres sur tous les pignons percés.
- **Toits** : pentes et brisis en ardoise, lucarnes, souches à mitrons, antennes.
- **Sols** : bordures en granit, peinture au sol sans épaisseur, reprises d'enrobé.
- **Paysage** : relief bas de l'estuaire à la place des collines de près de 200 m.

Avant `pack_sbox.py`, lancer aussi : `python3 sbox/run_bpy.py sbox/kit/kit_francais.py` puis `python3 sbox/teintes.py`.

## v56 : cohérence urbaine et mobilier original

Ce qui change par rapport à la v55 :

- **Corrigé** : arrivées de l'hôpital sous la carte (altitude lue sur le sol réel), perrons flottants, 8 bâtiments sur la voie ou le trottoir, parkings sans accès, terrain trop grossier, gazon au pied des immeubles, toits du bourg en ardoise (tuile au sud de la Loire), étals dos à dos.
- **Ajouté** : 19 types d'objets modélisés (`mobilier.py`), implantés par `ville2026.py`.
- **Contrôlé** : `controle_ville.py` (0 erreur attendue) et `sbox/verifier_paquet.py` (0 référence manquante).

Régénération :

```sh
bash sbox/fetch_polyhaven.sh <textures de CREDITS.md>; python3 sbox/teintes.py
python3 textures.py; /usr/bin/python3 plan_compact.py          # GDAL
python3 sbox/run_bpy.py build.py && python3 controle_ville.py
python3 sbox/run_bpy.py sbox/dump_materials.py | grep ^MATS | sed 's/^MATS //' > /tmp/tools/mats.json
python3 sbox/pack_sbox.py && python3 sbox/verifier_paquet.py
```

Non vérifié hors de s&box : compilation des modèles, FPS et rendu des paquets du catalogue. Lancer « Estuaire > Valider la carte » dans l'éditeur après import.

![Quai](preview/v57_quai.jpg)
![Marché du bourg](preview/v57_marche.jpg)
![Place de la Mairie](preview/v57_place.jpg)
![Arrêt de bus](preview/v56_arret_bus.jpg)

---

# Estuaire compact 0.4

Variante indépendante de la 0.3. Les axes et les rives ont été rapprochés, les bâtiments et les voies restent à échelle humaine. 1,17 km² avec le fleuve. 451 bâtiments dont 251 avec un seuil traversable et deux vantaux. Les étages et 200 bâtiments restent décoratifs.

## Aperçu et essai

Ouvrir generated/river_city.blend. Les images 1 et 36 montrent respectivement la fermeture et l’ouverture simultanées. Les vues ferme.jpg et ouvert.jpg ajoutent deux lumières de présentation au café. Les 24 cartes PNG de 1024 px sont procédurales. Le fichier Blender les embarque.

## Import expérimental

Importer les 12 paires R*_visual et R*_collision dans une scène séparée, avec origine commune en mètres et collisions statiques triangulées. Vérifier axes et unités sur un secteur. Refaire les matériaux natifs avec les cartes couleur, normale et rugosité. Le CSV donne les placements déjà inclus dans les maillages.

Les fichiers leaf_* sont des modèles indépendants dont le pivot se trouve sur la charnière. doors.json donne pour chaque battant son modèle, sa position en mètres, son angle initial et la rotation à appliquer autour de Z. entry indexe entrances.json à partir de zéro. Ne pas fusionner les battants au décor. Ajouter en jeu collisions mobiles, commande d’usage, réplication et contrôle d’accès. Les exports statiques seuls laissent les passages ouverts. Eau décorative. Aucun test S&box, circulation réelle ou charge réseau. Les rayons vérifient le seuil et non un parcours complet.

## Régénération

Depuis ce dossier dans la branche complète, après génération de QuarterPilot comme indiqué dans RiverCity, utiliser Python avec NumPy et Pillow, GDAL et GEOS 3.13, puis Blender 4.3.

```sh
python textures.py
/usr/bin/python3 plan_city.py
blender -b --python-exit-code 1 -P build.py -- --render
blender -b --python-exit-code 1 -P validate_river_city.py
blender -b --python-exit-code 1 -P views.py
```

## Props et matériaux réalistes

Consulter le [catalogue de ressources AgarthaRP (branche main)](https://github.com/Naylm/AgarthaRP/blob/main/PROPS.md) pour télécharger les modèles natifs et externes, vérifier leurs licences et préparer leur import dans S&box. Commencer par le lot pilote du café.
