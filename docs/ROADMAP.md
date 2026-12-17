# Roadmap AgarthaRP

## Phase 0 — Réunir le projet existant

- Importer le vrai .sbproj, les scènes, prefabs et réglages depuis l'hôte ou le poste de développement.
- Noter la version S&box utilisée et créer une instance de préproduction.
- Auditer toute dépendance avant import. Documenter sa licence, le commit et les résultats de compilation.

## Phase 1 — Socle RP

- [x] Code du noyau économique, profils, premiers métiers, persistance de préproduction.
- [x] Adaptateur serveur et HUD de prototype.
- [x] Scénarios de test indépendants du moteur.
- [ ] Compiler et tester les modules dans le projet S&box existant.
- [ ] Permissions staff, messages privés et commandes administratives avec journal.
- [ ] Identité RP distincte du compte Steam, choix de personnage, spawn et respawn.
- [ ] API privée et PostgreSQL avec migrations et sauvegardes restaurables.

## Phase 2 — Premier cycle jouable

- Inventaire (une seule source d'autorité), objets uniques, transactions anti-duplication.
- Interaction contextualisée, récupération / dépôt, portes, clés et propriétés.
- Boutiques et activité économique liée aux métiers (livraisons, maintenance, vente).
- HUD stable, sélection des métiers, notifications, menu de paramétrage.

Validation : deux joueurs découvrent le serveur, exercent une activité, perçoivent un revenu, achètent un objet, le stockent et retrouvent leur état après redémarrage.

## Phase 3 — Ville

- Carte urbaine originale, bâtiments et intérieurs sous licence compatible.
- Police et justice fictives, hôpital, commerce, service de transport.
- Protection des props, limites, performance réseau et nettoyage.
- Progression et équilibrage économique.

## Phase 4 — Exploitation

- Véhicules / garages, entreprises, téléphone, événements RP.
- Back-office staff, suivi des incidents, sanctions auditables, alertes Discord.
- Tests de charge, tentatives de falsification, récupération après incident, publication contrôlée.

Chaque système doit être fonctionnel dans l'éditeur **et** sur serveur dédié avant de passer au suivant. Une PR validée ne constitue pas un déploiement.
