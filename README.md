# AgarthaRP

Serveur RP urbain original pour **S&box**, en C#. Ce dépôt contient les premières briques du projet, pas encore le jeu publiable ni les sources du serveur hébergé.

## Fondations

- Registre des profils indexés par SteamID, portefeuille et catalogue des métiers.
- Salaire périodique calculé par l'hôte pour les joueurs connectés.
- Service de transfert côté serveur (pas encore exposé aux joueurs).
- Sauvegarde JSON à deux générations, redémarrage sans réinitialisation des données, blocage sur erreur disque.
- RPC d'identité et de métier limités, réponse privée destinée au propriétaire du personnage.
- HUD de prototype et menu de sélection des métiers.
- Tests du domaine C# indépendants du moteur.

## Embarquer dans le projet existant

Le fichier `.sbproj`, la scène et le prefab actuels n'ont pas encore été importés dans GitHub. **Ne pas remplacer le serveur actif**. Importer d'abord ces sources sur une branche de développement, puis suivre [l'intégration dans l'éditeur](docs/INTEGRATION.md).

## Tester

Avec le SDK .NET 10 :

```bash
dotnet run --configuration Release --project Tests/AgarthaRP.Core.Tests/AgarthaRP.Core.Tests.csproj
```

Le test du domaine n'a pas besoin de S&box. En revanche le code du moteur et le HUD doivent être compilés et testés dans l'éditeur S&box puis sur un serveur dédié de préproduction.

## Documentation

- [Intégration et validation](docs/INTEGRATION.md)
- [Plan de développement](docs/ROADMAP.md)
- [Registre des dépendances candidates](docs/DEPENDENCIES.md)

Les choix de solde, métiers et salaires sont des valeurs de prototypage, non un équilibrage final.
