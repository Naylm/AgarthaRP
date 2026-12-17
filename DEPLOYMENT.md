# Hébergement

Le VPS signalé utilise le compte système sbox et exécute facepunch.sandbox. L’installation de préproduction doit disposer de son propre répertoire de serveur, de son projet, de ses données et de ses ports. Le moteur Linux inclut son runtime .NET. Installer SteamCMD puis le serveur dédié Steam 1892930. Créer le lien steamclient.so pour le compte de service conformément au guide Facepunch. [Installation et réseau](https://sbox.game/dev/doc/networking/dedicated-servers/)

Depuis le répertoire du binaire en préproduction, utiliser le chemin absolu du projet. Les valeurs 27115 et 27116 sont un exemple de paire à réserver localement. Adapter les règles réseau au mode Steam Relay utilisé. [Projets locaux](https://sbox.game/dev/doc/networking/dedicated-servers/running-local-projects)

```sh
./sbox-server +game "/home/sbox/preprod/quartier_rp/quartier_rp.sbproj" +hostname "Agartha RP - préproduction" +port 27115 +net_query_port 27116
```

Vérifier le chargement de Downtown puis utiliser la commande console `status` et tester la connexion avec `connect <lobbyId>`. Enregistrer les journaux du processus. Sous systemd, définir User=sbox, WorkingDirectory au répertoire du binaire, ExecStart avec les arguments précédents et Restart=on-failure.

Avant une mise à jour, arrêter proprement la préproduction, sauvegarder ensemble FileSystem.Data, sa configuration et la révision Git. Mettre à jour le binaire avec SteamCMD (+app_update 1892930 validate), redémarrer puis rejouer les tests. Pour restaurer, travailler d’abord sur une autre instance arrêtée et remettre la paire de fichiers de chaque compte issue de la même sauvegarde. Confirmer les soldes, le métier et le colis avant de basculer du trafic. Validation du VPS et supervision externe à réaliser.
