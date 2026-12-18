# Limites connues

- J fonctionne pour le menu des métiers dans l’éditeur. F4 peut être interceptée par l’environnement.
- Plusieurs métiers ont une tenue, un salaire et des accessoires, mais attendent leurs interactions de service.
- Les six cases couvrent le kit et les colis. Le sac avec poids, empilement, échanges, coffres de propriété et véhicules reste à développer.
- La création d’identité propose deux tenues civiles. Morphologie, réputation, temps de jeu, progression professionnelle et casier restent à implémenter.
- Les FBX et textures Poly Haven sont présents comme sources. Leur rendu, leurs collisions et leur coût par secteur nécessitent un contrôle moteur avant utilisation générale.
- Le serveur communautaire, le site sur son domaine, les paiements, la carte Estuaire et la capacité 64 joueurs demandent des validations séparées. La caisse actuelle traite les dépôts et retraits personnels. Les virements entre joueurs nécessitent une transaction couvrant les deux comptes.
- Aucune scène du dépôt ne contient encore de RpDoor. Les portes seront posées sur Estuaire, voir `Code/Doors/ESTUAIRE.md`.
- Les portes n’ont ni copropriétaires, ni crochetage, ni accès pour la police. Le verrou n’est pas sauvegardé : toute porte possédée redémarre verrouillée.
- Les clés de porte occupent une case de l’inventaire. Un kit de métier de quatre objets plus trois clés dépasse les six cases : les clés en trop ne sont pas distribuées tant qu’une case n’est pas libre. On ne peut pas encore donner ni dupliquer une clé.
