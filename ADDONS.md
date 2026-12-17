# Ressources

| Ressource | Provenance et version | Usage vérifié |
| --- | --- | --- |
| RP Downtown | Three Thieves, description v0.8 | Scène locale, quatre apparitions. Le créateur prévoit l’ajout des portes par le développeur et demande de conserver la géométrie. [Fiche](https://sbox.game/thieves/rpdowntown3t) |
| Classeur municipal | facepunch.filing_cabinet_01 #442101 | Modèle installé via AssetSystem, référencé dans Downtown, collider et guichet. La liste actuelle du créateur indique CC0. [Catalogue](https://sbox.game/facepunch/~assets) |
| Mobilier | office_desk #442485, cardboard_box #442314, mug_01 #441923, wooden_crate_02 #442106 et toolchesttopbox #444518 | Modèles Facepunch des trois relais. Facepunch autorise l’usage de sa collection dans les projets s&box. [Collection](https://sbox.game/facepunch/sboxassets/) |
| Équipement | facepunch.w_flashlight, cardboard_box, fireextinguisher et toolchesttopbox | Références Cloud.Model dans JobLoadouts. Révisions des références dynamiques à verrouiller avant distribution. |
| Poly Haven | Branche assets/polyhaven-starter, commit a0f4d1b, licence CC0 | 8 FBX et 4 familles de matériaux importés comme sources sous Assets/ThirdParty/PolyHaven. 69 empreintes SHA-256 vérifiées. Auteurs et transformations par fichier dans le [manifeste](Assets/ThirdParty/PolyHaven/sources.json). [Licence](https://polyhaven.com/license) |
| Vêtements et corps | Bibliothèque native de s&box | Les chemins des tenues résident dans JobLoadouts. Les 11 petits accessoires complémentaires sont modélisés dans GearModels. |

Le prototype Estuaire est constitué de générateurs, manifestes et validations Blender. La branche décrit un export par secteurs avec collisions et battants séparés. [Guide Estuaire](https://github.com/Naylm/AgarthaRP/tree/736a2ac455567fd32d2bf53e52d61746f0c1de58/Mapping/Compact)

La bibliothèque Vehicle Physics propose des roues à raycast et une transmission. Une évaluation réseau, un audit de licence et des modèles de carrosserie restent nécessaires avant intégration. Le composant d’inventaire natif est une piste pour les objets ramassables. [Vehicle Physics](https://sbox.game/fieldguide/vehiclephysics/) · [Inventaire s&box](https://sbox.game/dev/doc/gameplay/inventory-weapons/inventory)
