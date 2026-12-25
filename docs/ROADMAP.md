# Feuille de route — AZRU

Les trois versions évoluent dans le même dépôt et sur le même socle GDevelop. Les détails et l'équilibrage seront affinés au fur et à mesure ; aucune reconstruction complète de l'architecture n'est prévue.

## MVP — jeu complet et démontrable

| Étape | Livrable |
|---|---|
| MVP.01 — Initialisation | Projet partagé, architecture, scènes et calques, ressources portables, workflow testé, documentation et tag |
| MVP.02 — Ressources graphiques | Charte artistique, sprites et assets locaux organisés et vérifiés |
| MVP.03 — Socle jouable | Prototype du déplacement, sauts, plateformes, collisions et animations d'Itri |
| MVP.04 — Mécaniques principales | Attaque, restauration des pierres, vent et dash, ennemis terrestres et volants, système de vie et dégâts |
| MVP.04 — Progression | Fragments, souvenirs et pages du grimoire, objectifs et accès au chapitre suivant |
| MVP.04 — Systèmes transversaux | Chronomètres par chapitre, score, meilleur score local persistant, checkpoints, caméra et parallaxe |
| MVP.05 — Vertical Slice Djurdjura | Parcours de 14 000 px, mécaniques, habillage, tutoriel et HUD V3 sans encadrés ; recette du chapitre |
| MVP.06 — Tassili | Nouveau parcours jouable, difficulté croissante, réutilisation des systèmes et HUD |
| MVP.07 — Citadelle et boss | Dernier chapitre et affrontement final |
| MVP.08 — Interface, navigation et narration | Interfaces définitives, menus, grimoire, transitions et récit |
| MVP.09 — Audio, ambiance et feedback | Musiques originales ou autorisées, SFX et ambiance |
| MVP.10 — Validation globale | Tests des trois chapitres, équilibrage final, GDD et livraison |

Les systèmes sont d'abord développés dans une portion jouable, puis réutilisés dans les trois chapitres. Les niveaux et paramètres sont ajustés après les tests.

### Clôture du MVP.04 et passage au MVP.05

- Socle des mécaniques et systèmes communs implémenté dans Djurdjura (04.01 à 04.12).
- Ajustements finaux : saut rehaussé, pont aligné après restauration, déblocage explicite du vent, dash plus long avec protection de contact, collecte plus réactive.
- Aucun système de charges ancestrales : règles de restauration actuelles conservées.
- Documentation et dix contrôles statiques fournis ; MVP.04 fusionné et tag `mvp.04` publié d'après le bilan du binôme.
- MVP.05 : construction du Djurdjura exclusivement, en tant que vertical slice. Étendre les décors par modules/duplication horizontale sans étirement, conserver la parallaxe, fixer les limites de caméra et réutiliser les systèmes communs.

### Clôture du MVP.05 et passage au MVP.06

- Djurdjura construit et documenté : six zones, 14 000 px, deux checkpoints, deux rotors et un gardien, trois fragments, un souvenir optionnel, restauration et vent, pont facultatif, tutoriel Tafsut et HUD graphique V2.
- 69 contrôles statiques réussis ; recette GDevelop et équilibrage réel à confirmer sur les deux ordinateurs.
- Fusion de `feat/mvp05-level-gameplay` sur main puis tag `mvp.05` après validation du binôme. Voir [MVP05.md](MVP05.md) et [RECETTE_MVP05.md](../tests/RECETTE_MVP05.md).
- MVP.06 : construire le Tassili sans reconstruire le socle, diversifier les dangers et introduire progressivement les éléments réservés aux niveaux suivants. Le squelette Tassili n'est pas encore un deuxième niveau jouable.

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
