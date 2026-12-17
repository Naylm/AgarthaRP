# Registre des dépendances candidates

Aucun package tiers n'est installé par le premier noyau. Les liens suivants sont des candidats à auditer et non des dépendances déjà opérationnelles.

| Source | Usage potentiel | Décision |
|---|---|---|
| https://github.com/Facepunch/sandbox | Référence pour systèmes natifs et éditables | Auditer au commit de la version utilisée |
| https://github.com/sousou63/DarkRP | Étudier les concepts RP réutilisables | Auditer licence et compatibilité, ne pas cloner le jeu |
| https://github.com/openframeworkRP/core | Architecture API et persistance | Auditer en priorité |
| https://github.com/noahsabaj/hexagon | Personnages et inventaire | Évaluer les différences de conception |
| https://steamcommunity.com/app/590830/workshop/ | Cartes, props, ressources compatibles | Choisir les IDs précis après test |
| https://polyhaven.com/ | Matériaux, HDRI, modèles | CC0, vérifier les ressources réellement choisies |
| https://ambientcg.com/ | Textures PBR | CC0, importer les cartes de texture adaptées |
| https://kenney.nl/assets/furniture-kit | Mobilier de prototype | CC0, importer et vérifier les collisions |

Pour toute intégration : nom, URL/ID, version ou SHA, licence + tiers, date de test, périmètre, dépendances transitives et procédure de mise à jour. Aucun script tiers ne doit recevoir d'autorité économique ou de permissions staff sans revue. N'utiliser que des ressources originales ou légalement réutilisables.

La documentation S&box actuelle distingue les projets de jeu C#, les addons ciblant un jeu (scripts .csx ou ActionGraph) et les packs de ressources. Consulter la [documentation des addons](https://sbox.game/dev/doc/getting-started/project-types/addon-project) et l'[Asset Workshop](https://sbox.game/dev/doc/assets/asset-workshop).
