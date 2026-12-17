# Intégration dans S&box

## 1. Sauvegarder le projet actuel

Exporter les sources du serveur déjà en ligne : fichier `.sbproj`, dossiers `Code/`, `Assets/`, `ProjectSettings/` et `Localization/` s'il existe. Ne jamais publier les jetons Steam, fichiers de sauvegarde joueurs ni identifiants de services. Importer les sources sur une branche dédiée, sans écraser celles déjà présentes.

## 2. Scène de développement

1. Ouvrir le `.sbproj` existant dans l'éditeur à jour.
2. Intégrer le dossier `Code/AgarthaRP` à son dossier `Code`.
3. Garder le système de spawn existant. Si le jeu n'en possède pas, utiliser la base native **Network Helper** avec un prefab joueur et des points d'apparition.
4. Ajouter **AgarthaServer** à un seul GameObject de la scène de jeu. Aucun composant serveur supplémentaire n'est requis pour les fondations.
5. Pour tester dans l'éditeur en listen-server, cocher `AllowListenHostForDevelopment` uniquement sur la scène de développement. Les fichiers de sauvegarde de ce mode ont un préfixe distinct. Laisser cette option désactivée sur le serveur dédié.
6. Sur la racine du prefab joueur, ajouter **AgarthaPlayerLink**. Le GameObject doit être networked et son propriétaire doit être la connexion du joueur. Conserver un transfert de propriété fixe ; ne pas permettre aux clients de réassigner les joueurs.
7. Ajouter un ScreenPanel et le composant **AgarthaHud** sur le prefab (ou un objet enfant dédié). Assigner le composant Player Link à la propriété `Player`.
8. Dans les réglages des entrées, ajouter l'action `AgarthaJobs`, associée à F4. Si le jeu impose sa propre capture souris, intégrer l'ouverture du menu à ce système et vérifier que le curseur disparaît à la fermeture.
9. Lancer le jeu, vérifier la console, puis tester deux clients distincts. Aucune carte ni prefab propriétaire n'ont été recréés.

## 3. Protocole de validation

- [ ] Le projet S&box compile sans erreur.
- [ ] Le serveur dédié de préproduction démarre et deux comptes Steam se connectent.
- [ ] Chacun reçoit uniquement son propre solde initial de 500 $ et le métier Citoyen.
- [ ] F4 ouvre/ferme le menu ; le changement vers Livreur fonctionne.
- [ ] Les métiers Policier/Médecin ne sont pas sélectionnables publiquement ; une demande RPC falsifiée est refusée.
- [ ] Un client ne peut pas appeler le RPC d'un autre joueur ni forcer son solde.
- [ ] Un salaire est versé après 120 secondes connectées ; changer de métier relance le délai.
- [ ] Reconnexion et redémarrage : solde et métier conservés. Aucun revenu en étant déconnecté.
- [ ] Erreur d'écriture ou génération corrompue : le service se bloque sans distribuer de fonds supplémentaires.
- [ ] Les clients ne voient ni HUD ni curseur des autres joueurs.
- [ ] Sauvegarde puis restauration à blanc sur un serveur isolé, sans toucher à la production.

## 4. Stockage

`FileSystem.Data` du projet héberge `agartha-rp-0.json` et `agartha-rp-1.json`. En écoute locale les fichiers se nomment `agartha-dev-rp-0.json` et `agartha-dev-rp-1.json`. Le serveur ne sauvegarde que lorsque l'état change. Une génération invalide ou manquante (hormis la toute première écriture) provoque un blocage. Lors de toute restauration, arrêter le serveur, faire une copie des deux fichiers, identifier la dernière révision correcte et restaurer **un couple cohérent** de sauvegardes. Ne jamais supprimer des fichiers pour contourner le blocage.

Le stockage JSON est une solution **de préproduction mono-instance**, pas une base transactionnelle haute disponibilité. Le journal est borné aux 256 dernières entrées. L'intégration d'une API privée et PostgreSQL, la migration de schéma et le journal complet/inaltérable sont des étapes ultérieures. Aucun transfert n'est actuellement exposé par RPC : son idempotence et sa validation contextuelle restent à développer.

## 5. Références API

- [Network Helper](https://sbox.game/dev/doc/networking/network-helper)
- [Événements réseau](https://sbox.game/dev/doc/networking/network-events)
- [RPC et flags](https://sbox.game/dev/doc/networking/rpc-messages)
- [FileSystem.Data](https://sbox.game/dev/doc/assets/file-system)
- [Razor Panels](https://sbox.game/dev/doc/ui/razor-panels/)
- [Serveur dédié](https://sbox.game/dev/doc/networking/dedicated-servers/)
