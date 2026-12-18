# Limites connues

- J fonctionne pour le menu des métiers dans l’éditeur. F4 peut être interceptée par l’environnement.
- Plusieurs métiers ont une tenue, un salaire et des accessoires, mais attendent leurs interactions de service.
- Les six cases couvrent le kit et les colis. Le sac avec poids, empilement, échanges, coffres de propriété et véhicules reste à développer.
- La création d’identité propose deux tenues civiles. Morphologie, réputation, temps de jeu, progression professionnelle et casier restent à implémenter.
- Les FBX et textures Poly Haven sont présents comme sources. Leur rendu, leurs collisions et leur coût par secteur nécessitent un contrôle moteur avant utilisation générale.
- Le serveur communautaire, le site sur son domaine, les paiements, la carte Estuaire et la capacité 64 joueurs demandent des validations séparées. La caisse actuelle traite les dépôts et retraits personnels. Les virements entre joueurs nécessitent une transaction couvrant les deux comptes.
- La porte pilote de Downtown est un battant de test (`models/dev/box.vmdl`) posé près de l’état civil. Il faut la déplacer dans l’éditeur vers une vraie ouverture de la carte et choisir un modèle définitif. Les portes de la carte Three Thieves ne sont pas encore reliées à RpDoor.
- Les portes n’ont ni copropriétaires, ni crochetage, ni accès pour la police. Le verrou n’est pas sauvegardé : toute porte possédée redémarre verrouillée.
