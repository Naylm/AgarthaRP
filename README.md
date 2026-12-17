<img align="right" src="website/Public/images/Agartha-symbole.svg" width="82" alt="">

# Agartha RP

Serveur roleplay urbain francophone pour **s&box**, développé en C#. Le projet réunit la ville d’Estuaire, les métiers et l’économie des joueurs.

[Site communautaire](website/) · [Catalogue 3D](PROPS.md) · [Discord](https://discord.gg/fWsfGmDaDz)

> **Serveur en activité** — Les sources complètes du serveur hébergé restent à importer et à vérifier avant tout déploiement du jeu.

## Explorer le projet

Les liens vers les prototypes pointent vers des révisions précises pour rester accessibles après la suppression des branches de travail.

| Domaine | Contenu | Accès |
| --- | --- | --- |
| Serveur | Profils, métiers, économie et interface en C# | [Guide d’intégration](docs/INTEGRATION.md) |
| Carte | Estuaire v0.4, île compacte et bâtiments | [Prototype de la ville](https://github.com/Naylm/AgarthaRP/tree/736a2ac455567fd32d2bf53e52d61746f0c1de58/Mapping/Compact) |
| Ressources 3D | Modèles, textures et licences CC0 | [Bibliothèque Poly Haven](https://github.com/Naylm/AgarthaRP/tree/a0f4d1b34f9af944a8ed029b9fc7eeba04f6c427/Assets/ThirdParty/PolyHaven) |
| Financement | Proposition de tarifs et d’avantages à valider | [Document de conception](https://github.com/Naylm/AgarthaRP/blob/fa3ef6338bb5d2cffe2be5eafac0e41f9220130d/docs/FINANCEMENT.md) |
| Site web | Accueil, règlement, boutique en préouverture et mentions légales | [Code du site](website/) · [Configuration Caddy](website/Caddyfile) |

## Fondations du serveur

### Fonctionnalités

- Registre des profils indexés par SteamID, portefeuille et catalogue des métiers.
- Salaire périodique calculé par l'hôte pour les joueurs connectés.
- Service de transfert côté serveur (pas encore exposé aux joueurs).
- Sauvegarde JSON à deux générations, redémarrage sans réinitialisation des données, blocage sur erreur disque.
- RPC d'identité et de métier limités, réponse privée destinée au propriétaire du personnage.
- HUD de prototype et menu de sélection des métiers.
- Tests du domaine C# indépendants du moteur.

### Embarquer dans le projet existant

Le fichier `.sbproj`, la scène et le prefab actuels n'ont pas encore été importés dans GitHub. **Ne pas remplacer le serveur actif**. Importer d'abord ces sources sur une branche de développement, puis suivre [l'intégration dans l'éditeur](docs/INTEGRATION.md).

### Tester

Avec le SDK .NET 10 :

```bash
dotnet run --configuration Release --project Tests/AgarthaRP.Core.Tests/AgarthaRP.Core.Tests.csproj
```

Le test du domaine n'a pas besoin de S&box. En revanche le code du moteur et le HUD doivent être compilés et testés dans l'éditeur S&box puis sur un serveur dédié de préproduction.

### Documentation

- [Intégration et validation](docs/INTEGRATION.md)
- [Plan de développement](docs/ROADMAP.md)
- [Registre des dépendances candidates](docs/DEPENDENCIES.md)

Les choix de solde, métiers et salaires sont des valeurs de prototypage, non un équilibrage final.

## Développement

Pour consulter une version antérieure de la carte, ouvrir les dossiers `QuarterPilot`, `CityPrototype` ou `RiverCity` dans [l’historique des prototypes](https://github.com/Naylm/AgarthaRP/tree/736a2ac455567fd32d2bf53e52d61746f0c1de58/Mapping).

Pour proposer une modification, partir de `main`, créer une branche courte par chantier et ouvrir une [demande de fusion](https://github.com/Naylm/AgarthaRP/pulls). Après les tests et la revue, supprimer la branche fusionnée une fois les travaux dépendants intégrés.

## Ressources de mapping

- [Catalogue de props, matériaux et bibliothèques S&box](PROPS.md) — liens directs, licences, import et ordre de travail pour Estuaire.
