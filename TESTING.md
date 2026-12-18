# Vérifications

Dans l’éditeur, ouvrir Downtown en Play avec un seul client local. Depuis le répertoire du projet sous PowerShell 7, lancer le test d’intégration.

```powershell
$cli = Join-Path $env:FACEPUNCH_ENGINE 'bin/managed/sbox-cli.exe'
& $cli --call run_csharp (@{path=(Resolve-Path Tests/residents.cs).Path} | ConvertTo-Json -Compress)
```

Le test réserve un compte synthétique, refuse de démarrer si ses fichiers existent et nettoie ses données à la fin. Utiliser une session de développement. Relancer Play après le test pour réinitialiser le HUD.

Résultats de la session sur Downtown avant rapprochement GitHub : création et sélection de deux personnages, refus de nom invalide et d’ID inconnu, conservation du profil antérieur de 317 crédits, blocage du changement avec colis, relecture du colis, dépôt de 80 puis retrait de 20. Résultat final de 347 crédits en espèces et 60 en banque. Doublon, montant négatif, fonds insuffisants et retrait à distance refusés. Une génération tronquée a rendu la révision 7 après la 8. Compilation du projet et de l’éditeur sans erreur ni avertissement.

Les 69 fichiers de ressources repris de GitHub ont été comparés aux empreintes du manifeste source. Les tests de charge, les tests bancaires avec deux vrais clients, le crash réel du processus, la restauration sur le VPS et le contrôle multi-résolutions restent à exécuter.

Après récupération des six branches, une nouvelle instance s&box 26.12.17 a compilé le jeu et le module éditeur avec zéro erreur et zéro avertissement. Le test du registre a reproduit les soldes 347/60 et la récupération 8 → 7. Il a aussi refusé l’écriture d’une ancienne révision. Après un redémarrage du mode Play, le test `Tests/inventory.cs` a confirmé les touches 1–6, le bouclage de la molette dans les deux sens, un écart nul entre la prise en main et l’objet et les trois relais décorés.

## Portes

Le test `Tests/doors.cs` se lance comme celui du registre, sur toute scène qui contient le joueur RP et une porte achetable libre à 300 cr ou moins. Il crée un compte synthétique avec 300 crédits, achète la première porte trouvée après double confirmation, contrôle le titre dans le registre, la clé dans l’inventaire, le verrou, l’ouverture, le refus pour un second personnage du même compte, la reconstruction de l’index puis la revente. Il nettoie ses fichiers à la fin.

Ce code a été écrit sans moteur s&box disponible. Il n’a pas encore été compilé ni joué.
