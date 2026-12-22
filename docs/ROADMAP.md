# Feuille de route — AZRU

Les trois versions évoluent dans le même dépôt et sur le même socle GDevelop. Les détails et l'équilibrage seront affinés au fur et à mesure ; aucune reconstruction complète de l'architecture n'est prévue.

## MVP — jeu complet et démontrable

| Étape | Livrable |
|---|---|
| MVP.01 — Initialisation | Projet partagé, architecture, scènes et calques, ressources portables, workflow testé, documentation et tag |
| Socle jouable | Prototype du déplacement, sauts, plateformes, collisions et animations d'Itri |
| Mécaniques principales | Attaque, restauration des pierres, vent et dash, ennemis terrestres et volants, système de vie et dégâts |
| Progression | Fragments, souvenirs et pages du grimoire, objectifs et accès au chapitre suivant |
| Systèmes transversaux | Chronomètres par chapitre, score, meilleur score local persistant, checkpoints, caméra et parallaxe |
| Trois chapitres | Greyboxing puis habillage ; parcours progressifs Djurdjura, Tassili, Citadelle et boss final |
| Navigation et présentation | MainMenu, Prologue, Victory, GameOver, HUD fonctionnel, transitions, musiques et SFX |
| Validation | Tests de jeu, correction des erreurs, cohérence artistique et vérification pédagogique |

Les systèmes sont d'abord validés dans une portion jouable, puis réutilisés dans les trois chapitres. Les niveaux et paramètres sont ajustés après les tests.

### Critères pédagogiques à atteindre au MVP

| Critère officiel | Minimum | Plan AZRU |
|---|---:|---|
| Scènes | 4 | 7 scènes fonctionnelles |
| Événements uniques | 20 | Au moins 20, regroupés par système |
| Comportements distincts | 3 | Au moins 3 |
| Chronomètres | 3 | Au moins 3 |
| Calques | 3 | 6 par chapitre |
| Types de variables | 3 | Globales, de scène, d'objet |
| Animations | Selon les états | Joueur et ennemis |
| Sons | 3 | Musique, effet d'action et effet de fin |

Le GDD constitue un livrable bonus. L'initialisation seule ne valide pas les critères liés au gameplay.

## V1 — enrichissement

- Approfondir les interactions, les attaques, pouvoirs et comportements ennemis.
- Enrichir les animations, les variantes de défis et le level design.
- Renforcer la narration, les souvenirs, le grimoire et les retours visuels et sonores.
- Améliorer le boss, la caméra, le rythme des chapitres et la qualité des transitions.

## V2 — finition

- Équilibrer la difficulté, les chronomètres, les checkpoints et le score.
- Affiner le game feel, l'interface, la lisibilité des dangers et les feedbacks.
- Optimiser les ressources, performances et événements.
- Tester l'ensemble des parcours, corriger les anomalies et préparer la présentation finale.

La priorité reste un jeu entièrement jouable et cohérent avant tout enrichissement facultatif. Les tâches concrètes sont découpées par fonctionnalité et réparties entre les deux membres, sans modification simultanée non coordonnée des fichiers globaux.
