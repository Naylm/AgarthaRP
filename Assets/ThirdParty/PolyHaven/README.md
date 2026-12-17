# Poly Haven — lot pilote d'assets pour Estuaire

**17 décembre 2026.** Contient les vrais fichiers téléchargés chez [Poly Haven](https://polyhaven.com/models) (pas des formes recréées). 8 modèles FBX, 4 jeux de matières et leurs cartes PBR. Voir [sources.json](sources.json) pour les auteurs, URL originales, licence CC0, empreintes et éventuelles recompressions. Les FBX sont les fichiers originaux, non modifiés. Les JPEG ont des noms cohérents avec les conventions S&box, et certains ont été recompressés ou réduits pour le premier lot. Les cartes de normale sont en convention GL, à confirmer visuellement dans le matériau natif. Aucun achat.

## Inventaire

| Modèle | Zone d'essai | Usage |
|---|---|---|
| round_wooden_table_01 | Café | Table ronde en bois |
| painted_wooden_chair_01 | Café | Chaise |
| outdoor_table_chair_set_01 | Terrasse | Table et deux chaises |
| bar_chair_round_01 | Café | Tabouret |
| steel_frame_shelves_01 | Commerce | Étagères métal et bois |
| wooden_display_shelves_01 | Commerce | Présentoir |
| metal_office_desk | Bureau | Bureau avec éléments de tiroir séparés dans le fichier |
| hand_truck | Stocks, garage | Diable de manutention |

Les quatre dossiers Materials contiennent asphalt_03, pavement_01, white_plaster_rough_01 et brown_planks_08. Ils servent de point de départ pour les chaussées, trottoirs, enduits et sols intérieurs.

## Récupérer sur le PC de développement

Dans le dépôt Git, récupérer la branche `assets/polyhaven-starter`. Si vous travaillez sur la branche de mapping ou dans un autre projet S&box, copier simplement le dossier `Assets/ThirdParty/PolyHaven` dans le dossier `Assets` du véritable projet, en conservant la hiérarchie. Les fichiers sont déjà versionnés, il n'y a pas de téléchargement tiers nécessaire pour ce lot.

Ne pas publier ou écraser le serveur existant pendant le test. La scène de carte V0.4 peut être utilisée après import, mais ce lot ne remplace encore aucun prop dans celle-ci.

## Import S&box (à effectuer dans l'éditeur)

1. Ouvrir le projet de développement. Vérifier que le dossier se trouve sous son répertoire Assets.
2. Pour chaque famille de textures, créer le matériau depuis la carte `*_color.jpg` avec **Create Material** dans l'Asset Browser. Contrôler que les suffixes `_normal`, `_rough`, `_metal`, `_ao` correspondent bien aux entrées du shader. Pour les textures de sol, régler une échelle de répétition correspondant à la dimension indiquée dans sources.json.
3. Créer un modèle natif dans **ModelDoc** avec le FBX. Assigner le matériau à chacun des slots listés dans validation.json. Les références aux images d'origine dans le FBX peuvent être manquantes, car les JPEG ont été renommés ; le remappage explicite est donc nécessaire. Le tabouret a un slot nommé `Bar Chair`, à remapper vers bar_chair_round_01. Le set de terrasse a deux familles de textures, chair et table.
4. Vérifier unités, pivot, apparence, orientation et collision simple. Pour les modèles à plusieurs pièces, conserver la séparation si l'objet doit devenir interactif. Les tiroirs du bureau et du présentoir sont de simples maillages ; ils ne sont pas encore des objets RP interactifs.
5. Sauvegarder les ressources `.vmat` et `.vmdl` dans le vrai projet, vérifier leur compilation puis préparer les prefabs. Les placer en décor statique sauf interaction nécessaire. Retirer les anciens props et collisions du prototype avant de remplacer les objets.

Documentation officielle : [Model Editor](https://sbox.game/dev/doc/editor/model-editor), [noms de textures](https://sbox.game/dev/doc/assets/naming-conventions), [Cloud Assets](https://sbox.game/dev/doc/assets/resources/cloud-assets).

## Validation et limites

[validation.json](validation.json) contient les dimensions, nombres de triangles et remappages issus d'un véritable import des 8 FBX dans Blender 4.3.2, ainsi que la vérification des empreintes et images des 12 ressources. Ces contrôles ne remplacent pas une compilation S&box. Aucun fichier natif .vmdl/.vmat, aucune collision S&box ni prefab interactif n'a été validé ici. Les textures JPG et leur résolution réelle sont décrites dans sources.json. Les pièces ne sont pas encore intégrées dans la carte.

Licence des fichiers tiers : [CC0 1.0 — Poly Haven](https://polyhaven.com/license), [texte CC0](https://creativecommons.org/publicdomain/zero/1.0/). Les auteurs sont crédités dans sources.json. Les contenus propres à AgarthaRP conservent leurs conditions existantes.
