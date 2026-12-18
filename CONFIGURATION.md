# Configuration

Le serveur crée `darkrp-settings.json` dans FileSystem.Data. Modifier ce fichier hors session puis relancer le serveur.

```json
{ "CharacterSlots": 3, "LobbySlots": 16, "DoorsPerResident": 3, "DoorResalePercent": 50 }
```

CharacterSlots accepte 1 à 6. Réduire la limite empêche les créations supplémentaires et laisse les personnages existants accessibles. LobbySlots accepte 1 à 64. La limite déclarée par défaut du projet est de 16. Le plafond de configuration n’est pas une capacité mesurée.

DoorsPerResident limite le nombre de portes par personnage, de 0 à 12. DoorResalePercent fixe la part du prix d’achat rendue à la revente, de 0 à 100. Le prix de chaque porte se règle dans l’inspecteur du composant RpDoor.

Les habilitations sont gérées dans `darkrp-jobs/approvals.json`. Le format et les identifiants sont documentés dans [le guide métiers](DARKRP-FRANCE.md). Les salaires et quotas sont encore définis dans JobConfig. La paie est de cinq minutes. Le choix de la scène de démarrage est dans le .sbproj.
