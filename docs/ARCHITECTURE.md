# Architecture technique — AZRU

## 1. Socle technique

| Élément | Configuration |
|---|---|
| Moteur | GDevelop Desktop 5.7.290 (création initiale 5.6.289) |
| Plateforme cible | Ordinateur, jeu 2D à défilement horizontal |
| Résolution | 1280 × 720, ratio 16:9 |
| Redimensionnement | Résolution de référence 1280 × 720 ; adaptation de largeur (adaptWidth) |
| FPS | Minimum 20, maximum 60 |
| Échantillonnage | Linear |
| Sauvegarde | Projet local multifichier |
| Versionnement | Git et GitHub, dépôt privé |

## 2. Organisation du dépôt

```text
azru-game/
├── game/
│   ├── AZRU.json
│   ├── layouts/
│   │   ├── mainmenu.json
│   │   ├── prologue.json
│   │   ├── djurdjura.json
│   │   ├── tassili.json
│   │   ├── citadelle.json
│   │   ├── victory.json
│   │   └── gameover.json
│   ├── externalEvents/       # dix systèmes communs + BossEvents
│   ├── eventsFunctionsExtensions/
│   └── assets/
│       ├── characters/
│       ├── enemies/
│       ├── environments/
│       │   ├── djurdjura/
│       │   ├── tassili/
│       │   └── citadelle/
│       ├── collectibles/
│       ├── interactables/
│       ├── ui/
│       ├── narrative/
│       ├── vfx/
│       ├── audio/
│       │   ├── music/
│       │   └── sfx/
│       └── fonts/
├── docs/
├── tests/
├── README.md
└── .gitignore
```

`AZRU.json` est le point d'entrée du projet et un fichier partagé sensible. Les fichiers de scènes et futurs dossiers techniques sont générés et gérés par GDevelop. Ne pas renommer, déplacer ni restructurer manuellement ces JSON.

Les dossiers vides peuvent contenir un fichier `.gitkeep`. Les retirer au besoin lorsque les dossiers sont peuplés.

## 3. Scènes

| Scène | Rôle |
|---|---|
| MainMenu | Menu principal (scène de démarrage) |
| Prologue | Introduction narrative |
| Djurdjura | Chapitre I |
| Tassili | Chapitre II |
| Citadelle | Chapitre III et boss final |
| Victory | Écran de victoire |
| GameOver | Écran de défaite |

Flux cible : MainMenu → Prologue → Djurdjura → Tassili → Citadelle → Victory. Les défaites des chapitres conduisent à GameOver. Les transitions et écrans de résultat sont présents ; Djurdjura est construit au MVP.05. Après SETUP.05, Tassili et Citadelle possèdent les systèmes communs, leur terrain de départ et HUD, mais restent sans parcours, fragments ni portail placé. Les MVP.06 et MVP.07 compléteront chacun leur scène.

## 4. Calques des chapitres

Ordre de rendu, du fond vers le premier plan :

| Calque | Rôle | Parallaxe cible |
|---|---|---|
| BG | Arrière-plan lointain | 0,2 |
| BG_Near | Arrière-plan intermédiaire | 0,5 |
| Base layer (natif) | Joueur, plateformes, objets de gameplay et collisions | 1,0 |
| VFX | Effets visuels | 1,0 |
| FG | Décor de premier plan | 1,1 |
| UI | HUD indépendant de la caméra du monde | Fixe à l'écran |

Le calque de base natif est référencé par une chaîne vide (`""`) dans les événements qui demandent un nom de calque ; ne pas créer de deuxième calque Base. Ces coefficients sont appliqués par CameraEvents sur les trois chapitres. Le HUD reste fixe. Les décors étendus et les limites de caméra du Djurdjura sont intégrés au MVP.05.

## 5. Objets, événements et données

- 31 objets globaux : Itri, anciennes plateformes globales réservées en pratique à Djurdjura, ennemis, dangers, collectibles, pierre ancestrale, portail, checkpoint, VFX et objets graphiques GameplayHUD. Les anciennes plateformes ne sont ni modifiées ni utilisées dans les deux nouveaux chapitres.
- Objets locaux : décors, sols, plateformes et mécanismes propres à chaque nouveau chapitre ; RestorationBridge et tutoriel Tafsut locaux à Djurdjura ; objets du boss et de l'intervention finale de Tafsut locaux à Citadelle ; SessionOverlay par chapitre.
- Groupes locaux dans chaque chapitre : Platforms, SolidPlatforms, Enemies, RestorableObjects, Hazards. Les Jumpthru appartiennent à Platforms, non à SolidPlatforms. Tassili exclut CorruptionWave ; Citadelle l'inclut. FallenGuardian et les mécanismes du boss sont exclus des groupes Enemies, Hazards et RestorableObjects.
- Dix feuilles communes liées dans le même ordre dans les trois scènes : GameSessionEvents, ScoreEvents, CombatEvents, EnemyEvents, HazardEvents, PlayerEvents, CollectibleEvents, PowerEvents, ProgressionEvents, CameraEvents. Des groupes locaux sont intercalés selon la scène. ScoreEvents est également lié aux écrans de démarrage et de résultat.
- Onzième feuille BossEvents : réservée à Citadelle, entre HazardEvents et PlayerEvents ; groupes natifs vides au setup. Aucun combat final encore implémenté.

| Portée | Données principales |
|---|---|
| Globale | Score, BestScore, Health, MaxHealth, WindUnlocked, MemoryDjurdjura, MemoryTassili, MemoryCitadelle, RunResult, ScoreStorage |
| Scène | TimeLimit, TimeRemaining, GameState, FragmentsRequired, FragmentsCollected, NextScene, FallLimitY, CheckpointX/Y, DamageRequest, HealRequest, FallRequested, RespawnRequested, InteractionConsumed, StateBeforeInput, GrimoireSummary, LevelLeft, LevelRight, CameraRiseLimit, PortalAccessGranted |
| Scène Citadelle uniquement | BossPurified, TafsutFinalShown |
| Objet Itri | State, Facing, Invulnerable, AttackId, DashActive, DashSpeed, DashDuration, DashCooldown, NormalMaxSpeed |

Le meilleur score est chargé depuis le stockage local AZRU et mis à jour à l’écran Victory uniquement si le score est supérieur au record. Les données de la nouvelle partie sont réinitialisées dans Prologue, pas à chaque chapitre.

## 6. Nommage et ressources

- Scènes, objets, groupes, variables, feuilles d'événements externes, layouts externes et animations : PascalCase.
- Chronomètres et fichiers de médias : snake_case ; noms de fichiers en minuscules sans espaces ni accents.
- Importer les fichiers depuis leur emplacement définitif sous game/assets ; conserver des chemins relatifs au projet (par exemple assets/ui/azru_logo.png).
- Privilégier PNG pour les images transparentes, OGG pour la musique, WAV/OGG pour les SFX et TTF/OTF pour les polices.
- Conserver les informations d'origine et de licence des ressources tierces. Aucun fichier graphique intermédiaire dans le dépôt.

## 7. État et validation de MVP.01

Ont été vérifiés en binôme : ouverture et prévisualisation, sept scènes, six calques par chapitre, conversion multifichier, import d'une ressource et portabilité. Deux modifications distinctes, Djurdjura et Tassili, ont été intégrées par Pull Requests sans conflit de fusion. Une divergence de branche locale a été corrigée puis la version intégrée a été prévisualisée sur les deux ordinateurs.

Ce test valide l'isolation des modifications de scènes ; il ne garantit pas la fusion automatique des modifications globales ou d'importations simultanées. Le gameplay et les critères d'exécution pédagogique restent à valider durant le MVP.

## MVP.03 — Fondations techniques et personnage (historique)

### Personnage principal

- Objet global : `Itri`.
- Neuf animations intégrées.
- Sprites normalisés, points d'origine et masques de collision configurés.
- Comportement natif `PlatformerObject`.
- Variable d'objet `State` de type String, initialisée à `Idle`.

### Terrain et plateformes

- `Ground` : Tiled Sprite, comportement Platform.
- `GroundSprite` : Sprite, comportement Platform.
- `JumpThroughPlatform` : Sprite, comportement Jumpthru platform.

### External Events

- `PlayerEvents` : états Idle, Run, Jump et Fall, animations et orientation.
- `CameraEvents` : suivi horizontal, cadrage et parallaxe.

### Organisation graphique

| Calque | Coefficient de défilement |
|---|---:|
| BG | 0,20 |
| BG_Near | 0,50 |
| Base Layer | 1,00 |
| VFX | 1,00 |
| FG | 1,10 |
| UI | 0,00 |

### Évolutions prévues

- Définition des dimensions et limites définitives des niveaux.
- Stabilisation du cadrage selon les besoins de chaque chapitre.
- Réorganisation éventuelle des objets de terrain spécifiques aux scènes.
- Implémentation du combat, des pouvoirs et des autres mécaniques de gameplay.

## MVP.04 — Mécaniques et systèmes communs

### Ordre des événements dans Djurdjura

1. GameSessionEvents : initialisation, états, temps et verrou d'interaction.
2. ScoreEvents : données de partie et record.
3. CombatEvents : attaque et impacts.
4. EnemyEvents : patrouille, dégâts, purification.
5. HazardEvents : dangers, chutes et demandes de dégâts.
6. PlayerEvents : traitement centralisé des dégâts/soins, réapparition, contrôles et états.
7. CollectibleEvents : fragments, pages, talismans et VFX.
8. Groupe local Bridge — Capture Inactive Geometry.
9. PowerEvents : restauration, déblocage du vent, dash.
10. Groupe local Bridge — Align Restored Geometry.
11. ProgressionEvents : checkpoints et portails.
12. CameraEvents : suivi et parallaxe.
13. Groupe local UI — Session Status.

Les actions de déplacement et les interactions sont conditionnées par GameState et State. Facing = -1 (gauche) ou 1 (droite).
Les dégâts et soins sont centralisés par DamageRequest/HealRequest. Une chute utilise FallRequested et reste prioritaire sur les protections.
InteractionConsumed empêche qu’une pression sur E restaure un objet et déclenche simultanément un portail.

### Paramètres de locomotion finaux

| Paramètre | Valeur |
|---|---:|
| MaxSpeed | 300 px/s |
| Gravity | 1500 px/s² |
| JumpSpeed | 835 px/s |
| JumpSustainTime | 0,13 s |
| DashSpeed | 950 px/s |
| DashDuration | 0,32 s |
| DashCooldown | 1,20 s (depuis le début du dash) |

Le dash horizontal est disponible uniquement après déblocage du vent, depuis Idle, Run, Jump ou Fall. La protection de contact vaut tant que DashActive est vrai, State vaut Dash et le chronomètre dash_duration n'a pas atteint DashDuration. Elle ne modifie pas Invulnerable (immunité de 1,2 s après dégâts) ; les chutes restent traitées. Le comportement PlatformerObject est conservé, avec gravité et collisions. À la sortie, la vitesse normale est restaurée et le VFX est supprimé ; à la défaite, le flag et le VFX sont également nettoyés sans réactiver le personnage.

### Restauration et progression

- E restaure un objet compatible, non restauré, à portée (350 px), depuis Idle/Run. +50 points ; aucun coût en fragments ni en charges.
- La pierre globale a UnlocksWind = False par défaut ; l’instance spéciale de Djurdjura est explicitement True.
- Le pont conserve ses dimensions de surface et ses extrémités après restauration grâce aux groupes locaux de capture/alignement. Il ne débloque pas le vent. Aucun système de charges n’est introduit.
- Le portail s’ouvre après trois fragments si PortalAccessGranted=true ; E en collision avec le portail permet de passer au chapitre suivant selon les conditions d'interaction existantes. Djurdjura et Tassili démarrent avec le verrou à true, Citadelle à false. Les pages du grimoire ne sont pas requises. Le bonus temporel de sortie s'ajoute au score sans le réinitialiser.
- TimeLimit : 300 s / 420 s / 540 s (Djurdjura / Tassili / Citadelle).

### Effet de collecte

CollectionEffect est un Sprite d’une seule image (1536 × 1024). À chaque création dans VFX, son affichage initial reste 216 × 144, centré sur le collectible. Le comportement natif Tween réalise simultanément un agrandissement centré de 25 % (270 × 180) et une diminution progressive de l’opacité jusqu’à zéro. Durée : 0,16 s ; le chronomètre collection_fx supprime l’effet à cette échéance. Les cinq chemins de collecte (fragment, trois pages par chapitre, talisman) partagent cette logique.
Les règles de score, de mémoire et de soins sont inchangées.

### Couverture et limites

Le socle est conçu pour être réutilisé pour les trois chapitres. Djurdjura est le premier parcours complet (MVP.05). Tassili et Citadelle disposent déjà de leurs variables, groupes, objets locaux, liens et HUD depuis MVP.06-07-SETUP. Le level design, le boss, les musiques, SFX et interfaces définitives restent à intégrer.

Voir [MVP04.md](MVP04.md) pour la clôture, les décisions et le protocole de recette.


## MVP.05 — Vertical Slice du Djurdjura

- LevelLeft=0, LevelRight=14 000, CameraRiseLimit=300, FallLimitY=1 000. 17 instances GroundSprite et 7 JumpThroughPlatform ; pont spécifique à la scène.
- Le groupe Environment — Initialize Decorations est exécuté avant les systèmes communs ; il initialise le miroir des décors. Bridge — Capture Inactive Geometry puis PowerEvents puis Bridge — Align Restored Geometry préservent le tablier.
- Après ProgressionEvents, Terrain — Horizontal Bounds borne Itri et CameraEvents fixe les limites et la parallaxe. UI — Session Status actualise le HUD ; Tutorial — Contextual messages puis Tutorial — Display calculent et affichent le conseil pertinent.
- GameplayHUD contient les objets visuels globaux (icônes, textes blancs contour noir de 2 px, cœurs et fragments, sans fond) ; les cinq cœurs et trois fragments sont des instances individuelles avec SlotIndex. Leur animation Full/Empty dépend directement de Health/FragmentsCollected et leur visibilité du maximum/requis. Le HUD n'écrit pas dans les variables de gameplay.
- Le HUD V3 est directement ancré aux bords de la caméra UI ; les deux panneaux du HUD V2 sont supprimés. Dialogue Tafsut local à droite, décalé sous la barre si la largeur logique est inférieure à 1 170 px. Le record n'est plus affiché en cours de partie, mais reste global et présent sur les écrans de résultat.
- PurificationEffect : Sprite global (Tween) créé quand l'animation de purification est terminée ; fondu et suppression après 0,5 s ; récompense unique et suppression du gardien.
- 10 feuilles externes communes conservées, sans nouveau code JavaScript ; les objets spécifiques des nouveaux chapitres sont locaux et leurs groupes ont été préparés durant MVP.06-07-SETUP.
- L'outil de mesure temporaire TerrainProbe a été supprimé de Djurdjura lors de la clôture. Les tests et tutoriels ne dépendent plus de cette instrumentation.

Les positions et paramètres du chapitre sont détaillés dans [MVP05.md](MVP05.md). Protocole manuel : [RECETTE_MVP05.md](../tests/RECETTE_MVP05.md). Les 69 tests statiques réussis ne constituent pas une recette moteur. Au MVP.06, réutiliser les événements et le HUD déjà instancié dans Tassili ; ne pas faire une copie complète du level design Djurdjura.

## MVP.06-07-SETUP — Socle commun stabilisé

- PowerEvents ne dépend plus de RestorationBridge ; la restauration spécifique du pont est située dans Djurdjura entre capture de géométrie et restauration générique. Le pont et les récompenses validées sont conservés. Le groupe Bridge — Capture Inactive Geometry précède Power — Bridge Restoration, puis PowerEvents, puis Bridge — Align Restored Geometry.
- Tassili et Citadelle : 420 et 540 s ; trois fragments et une page optionnelle par chapitre ; santé, score (+ bonus temporel), vent et souvenirs conservés à la transition. Les données globales se réinitialisent à Prologue, pas dans GameSessionEvents. BestScore est relu depuis le stockage local.
- Tassili (9 objets locaux), Citadelle (17), 20 instances de départ chacun : deux sols locaux, Itri, HUD V3 et SessionOverlay. LevelRight=1920, LevelLeft=0, FallLimitY=1000, CameraRiseLimit=300 et spawn initial (270,575). Les sept placements temporaires par scène ont été retirés ; les parcours et leurs limites sont à établir localement.
- 142 PNG existants déclarés, dont 17 frames du Fallen Guardian, 31 objets globaux, 11 External Events. BossEvents vide, associé à Citadelle ; sept animations natives, sceaux et cœur locaux ; aucun boss, dialogue ni décor spécifique placé. Tafsut est absente de Tassili ; intervention finale réservée à Citadelle.
- Itri et ses paramètres globaux ne sont pas modifiés. Aucun nouveau JavaScript GDevelop. Les utilitaires Python de tests n'appartiennent pas au jeu ; ils évaluent les contrats et créent des copies de prévisualisation isolées.
- Option C : aucune exigence supplémentaire liée au vent dans Djurdjura, gérer le cas sans vent dans la future conception de Tassili.

Voir [MVP06-07-SETUP.md](MVP06-07-SETUP.md) pour les contrats complets (transition, boss, prévisualisation isolée, périmètres Git). SETUP.01 à SETUP.04 validés par le binôme ; 106 tests statiques réussis à SETUP.05. La recette finale et la fusion sur main restent à valider. Après fusion et tag, AZRU.json, les systèmes communs, Djurdjura, les ressources et les tests communs sont gelés pour les branches MVP.06 et MVP.07.
