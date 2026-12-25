# Recette fonctionnelle — MVP.05.10 Djurdjura

**À compléter par les deux membres sur GDevelop Desktop 5.7.290.** Les résultats ci-dessous sont des attentes ; les cases vides ne représentent pas des tests réussis.

## Préparation

- Extraire le ZIP différentiel de clôture puis le correctif HUD V3 à la racine du projet à jour du HUD V2 ; GDevelop fermé.
- Vérifier le dépôt : `git status --short` puis `git branch --show-current`. Les deux postes doivent tester la même révision.
- Exécuter `python -B -m unittest discover -s tests -p "test_mvp*_static.py" -v` (Python 3, sans dépendances externes). Attendu : 69 tests OK sur les fichiers livrés.
- Ouvrir `game/AZRU.json`. Pour une nouvelle partie réelle, lancer MainMenu puis Entrée vers Prologue/Djurdjura. Ne pas conserver les données d'un essai antérieur, ni modifier la durée, les PV ou les variables pendant les parcours notés.
- Noter pour chaque cas : OK / KO / N.T. (non testé), et les coordonnées ou la zone, si une anomalie survient. Ne pas remplacer les vérifications manuelles par le résultat des tests Python.

| Exécution | Membre A | Membre B |
|---|---|---|
| Date / poste / version GDevelop | À renseigner | À renseigner |
| Révision (git rev-parse --short HEAD) | À renseigner | À renseigner |
| Tests Python (nb réussis / total) | — | — |

## A. Parcours principal — restauration du pont, avec souvenir

Une partie complète par membre, sans modifier les données via le débogueur. Relever le temps du HUD juste avant d'appuyer sur E au portail et mesurer la durée active approximative (300 s moins le temps restant). Cette partie doit servir à la calibration du premier niveau ; une partie avec essais volontaires de chute/pause ne doit pas être présentée comme une première réussite naturelle.

| ID | Action / zone | Résultat attendu | A | B |
|---|---|---|---|---|
| R01 | MainMenu → Prologue → Djurdjura | Arrivée au village ; 5 cœurs, 0/3 fragments, score 0, 05:00 puis décompte ; orientation et guide visibles. | — | — |
| R02 | Se déplacer gauche/droite, sauter sur les reliefs ; tenter Shift avant la pierre | Animations cohérentes, sol stable, pas de Dash avant déblocage. | — | — |
| R03 | Premier rotor (X≈2 100), ravin de 180 px, montée vers fragment I | Rotor lisible, franchissable ; fragment nécessite la montée et donne +100, compteur 1/3. | — | — |
| R04 | Passer près du premier talisman (X=3 400) à vie pleine ; s'il manque 1 PV, revenir | Aucun soin inutile si vie pleine ; si besoin, +1 PV au maximum et disparition unique. | — | — |
| R05 | Approcher la pierre au sanctuaire ; E depuis Idle/Run, puis E une seconde fois | Restauration unique +50, vent débloqué, VFX ; pas de second gain ni consommation de fragment. | — | — |
| R06 | Tester Shift vers la droite/gauche, au sol et en l'air ; retenter immédiatement | Dash directionnel ; cooldown et gravité cohérents, collisions préservées ; pas de Dash infini. | — | — |
| R07 | Traverser checkpoint I, puis ravin X=6 040–6 440 | Checkpoint actif ; saut + Dash permet d'atteindre l'autre rive avec une marge raisonnable. | — | — |
| R08 | Aller sur le tablier gauche du pont ; E, puis E de nouveau | Pont visible restauré, surface ligne de marche conservée, +50 une fois ; traverser sans collision invisible ni chute anormale. | — | — |
| R09 | Après le pont : monter les deux plateformes, prendre fragment II, atteindre checkpoint II | 2/3 ; +100 ; reprise II enregistrée, reliefs accessibles. | — | — |
| R10 | Ravin suivant, rotor II ; voie haute aux ruines | Difficulté supérieure au rotor I mais lisible ; accès à la voie haute par plateformes. | — | — |
| R11 | Récupérer la page X=12 020, puis ouvrir G | Souvenir Djurdjura marqué retrouvé, +150 une seule fois ; sortir de G reprend jeu. | — | — |
| R12 | Combattre Stone Guardian (X≈12 200) avec F et des esquives | 4 impacts valides ; pas de multi-hit abusif ; +100, effet de purification, disparition unique ; aucun Flying Spirit présent. | — | — |
| R13 | Monter les dernières petites plateformes, fragment III | Compteur 3/3, +100, ouverture visuelle du portail ; dialogue adapté. | — | — |
| R14 | Atteindre le portail, rester en collision et appuyer sur E | Transition une seule fois vers Tassili ; bonus = entier inférieur du temps restant. Pour un parcours toutes récompenses : 650 + bonus. | — | — |

**Important :** Tassili est un squelette (MVP.06). Constater le changement de scène, pas sa jouabilité. Dans une prévisualisation de débogage si disponible, vérifier que la scène active devient Tassili et que Score, Health, WindUnlocked, MemoryDjurdjura n'ont pas été réinitialisés à la transition. La réinitialisation locale automatique et le HUD du Tassili ne sont pas encore intégrés.

## B. Chemin alternatif et restrictions

Nouvelle partie depuis MainMenu/Prologue ; ne pas consommer le souvenir. Ces vérifications couvrent les possibilités de choix, pas une optimisation du score.

| ID | Action / zone | Résultat attendu | A | B |
|---|---|---|---|---|
| R15 | Franchir le pont détruit sans E : s'approcher de l'ouverture centrale et combiner saut + Dash | La coupure d'environ 424 px est franchissable ; aucun verrou n'oblige à restaurer le pont, aucun +50 si non restauré. | — | — |
| R16 | Depuis l'autre rive du pont non restauré, E à proximité du tablier (essai distinct si nécessaire) | E restaure aussi depuis la droite ; le tablier ne se décale pas et les points ne sont attribués qu'une fois. | — | — |
| R17 | Passer les ruines par la voie principale, sans la page ; esquiver le gardien ; volontairement ignorer fragment III | Le gardien n'est pas un verrou obligatoire ; la page est optionnelle. À 2/3, le portail reste scellé malgré E. | — | — |
| R18 | Revenir chercher le fragment manquant et atteindre le portail avec 3/3, sans page | Le retour est possible ; la collecte compte 1 seule fois ; portail utilisable sans souvenir ni purification. | — | — |

## C. Dégâts, reprise, temps, interface et reprise de partie

Effectuer des essais volontaires séparés du parcours de calibration. Une chute doit réellement dépasser le seuil hors écran. Si nécessaire repartir de MainMenu après une défaite.

| ID | Action / zone | Résultat attendu | A | B |
|---|---|---|---|---|
| R19 | Toucher deux fois un rotor / gardien (hors Dash), puis le traverser pendant le Dash actif | 1 PV par dégât valide, invulnérabilité temporaire ; contact protégé pendant le Dash, pas après sa fin hors invulnérabilité. | — | — |
| R20 | Tomber avant le checkpoint I ; puis après son activation et celle du checkpoint II, y compris pendant Dash | Reprise au spawn puis au checkpoint actif, perte de vie ; aucune réapparition incohérente, pas de reset du temps, score, vent ou fragments. | — | — |
| R21 | Faire descendre les PV à 0 | DÉFAITE / GameOver, score affiché, aucun déplacement après la mort, reprise avec Entrée et retour menu avec Échap. | — | — |
| R22 | Dans un endroit sûr, Échap ; attendre quelques secondes ; reprendre. Refaire avec G | Le monde et le temps restent en pause, aucun dégât/attaque pendant les menus, reprise sans saut de temps. | — | — |
| R23 | Laisser expirer les cinq minutes en jeu actif (essai distinct, endroit sûr) | 00:00 entraîne GameOver, pas de portail ni temps négatif. | — | — |
| R24 | Jouer en 1280×720 et redimensionner la prévisualisation ; atteindre les bords, sauter haut, revenir en arrière | Pas de sortie hors X=0–14 000 ni de raccord majeur ; UI fixe, textes blancs à contour noir, commandes, temps, score, cœurs et fragments sans fond, Tafsut à droite ou en dessous si fenêtre étroite ; pas de HUD de mesure avec T. | — | — |
| R25 | Observer les conseils Tafsut en avançant et revenir dans une zone où le fragment a été pris | Indications courtes, pas de blocage ni de conseil périmé pour cet objet ; dialogue masqué hors Playing. | — | — |
| R26 | Quitter vers MainMenu puis recommencer | Score 0, vie pleine, vent indisponible, souvenirs et fragments du nouveau run remis à zéro ; record sauvegardé non effacé. | — | — |

Le record se met à jour à la fin de l'ensemble du jeu (Victory), pas à la fin du Djurdjura. Tester l'affichage et la conservation d'un record déjà existant si disponible ; la sauvegarde après victoire complète sera testée lorsque les trois chapitres seront jouables.

## D. Résultats et décision du binôme

| Mesure — parcours A | Membre A | Membre B |
|---|---|---|
| Première réussite ? (oui/non ; nombre de tentatives) | — | — |
| Temps restant à la sortie | — | — |
| Durée active (300 s moins le temps restant) | — | — |
| PV restants / 5 | — | — |
| Fragments / 3, souvenir (oui/non) | — | — |
| Score avant / après bonus | — | — |
| Partie réussie environ 2:30–3:30 ? | — | — |
| Obstacles frustrants / anomalies | — | — |

### Anomalies

| ID test | Zone / coordonnées | Étapes pour reproduire | Attendu / obtenu | Gravité | Responsable / correction / re-test |
|---|---|---|---|---|---|
| — | — | — | — | — | — |

Bloquant : échec de démarrage, obstacle obligatoire impossible, sauvegarde de progression incohérente, portail impossible, crash. Majeur : perte de contrôle, dégâts ou compteur injustifiés, checkpoint inutilisable. Mineur : défaut visuel sans impact important. L'objectif de durée est un indicateur d'équilibrage, pas un motif de refonte automatique ; confronter vos deux essais.

- [ ] Tous les scénarios indispensables R01–R26 sont OK sur les deux postes (ou vérifications non applicables explicitement justifiées).
- [ ] Les défauts bloquants/majeurs sont corrigés et retestés.
- [ ] Accord commun sur le parcours, la lisibilité et la difficulté.
- [ ] Les tests statiques ont été relancés après tout correctif.
- [ ] L'autre membre a relu les modifications et le projet est prévisualisé après fusion.
- [ ] Le tag mvp.05 est créé uniquement sur la révision intégrée de main.

**Décision :** à renseigner — Membre A : … / Membre B : … / date : … / commit final : …

