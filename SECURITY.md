# Autorité et limites

L’hôte contrôle la création des personnages, les habilitations, l’équipement, la validation du solde, la distance au guichet et la révision demandée. Le client reçoit sa liste de personnages et ses opérations bancaires par RPC propriétaire. Les clients ordinaires ne peuvent ni créer, ni rafraîchir, ni détruire librement leurs objets réseau. Les opérations du registre sont espacées de 300 ms.

Les données sont destinées à une seule instance d’écriture par répertoire. Une révision dépassée provoque un refus de sauvegarde. L’alternance de fichiers permet de relire la génération précédente après un fichier tronqué. Cette récupération peut perdre la dernière opération. Les backups hors machine et les essais de coupure système restent nécessaires. Les positions des personnages contrôlés côté client et la résistance aux téléportations doivent être évaluées avant l’ouverture publique.

L’ancien format compte/métier reste disponible jusqu’à la création volontaire du premier personnage. L’intégration distante d’une seconde paie ou d’un second registre doit passer par une migration documentée. Aucun identifiant de service n’est nécessaire pour le jeu local.
