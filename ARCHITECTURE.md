# Architecture

Le projet tourne sur s&box 26.12.15b, build Steam 27423381 lors du premier audit. Le projet Razor généré cible .NET 11 et C# 15. Les dépendances moteur viennent de l’installation Steam. Le dossier Editor contient encore une commande de démonstration du template.

- **QuartierServer** crée le lobby, attribue le point d’apparition et installe les composants du propriétaire réseau.
- **PlayerJob / JobManager** valident les quotas et habilitations. **ResidentRegistry** associe un SteamID à plusieurs personnages et coordonne l’enregistrement d’un changement de solde, de métier ou de livraison.
- **ResidentStore** écrit alternativement deux générations JSON par compte. L’état visible avance après l’écriture. Les données de l’ancien profil restent lisibles. Un compte client de test sans SteamID individuel vit en mémoire.
- **PlayerGear / RpPlayer** attribuent le kit et calculent les interactions en scène. Les changements d’équipement et les opérations financières sont arbitrés par l’hôte. Le HUD et les panneaux Razor envoient les demandes.
- **AgarthaRP distant** propose une autre architecture mono-instance avec un registre pour tous les joueurs. Son compte initial vaut 500 et sa paie intervient après 120 secondes. Le profil de cette version utilise 100 crédits, des personnages séparés et une paie après 300 secondes. Le contrôle de révision a été adapté au stockage par compte. [Noyau distant](https://github.com/Naylm/AgarthaRP/tree/1b485453890948a69f4414e82b5ac3aad103fee6/Code/AgarthaRP)
