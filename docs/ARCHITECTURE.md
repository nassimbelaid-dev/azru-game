# Architecture technique — AZRU

## 1. Socle technique

| Élément | Configuration |
|---|---|
| Moteur | GDevelop Desktop 5.7.290 |
| Plateforme cible | Ordinateur, jeu 2D à défilement horizontal |
| Résolution | 1280 × 720, ratio 16:9 |
| Redimensionnement | Résolution logique fixe |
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

Flux cible : MainMenu → Prologue → Djurdjura → Tassili → Citadelle → Victory. Les défaites des chapitres conduisent à GameOver. Les transitions interactives sont à implémenter.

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

Le calque de base natif est référencé par une chaîne vide (`""`) dans les événements qui demandent un nom de calque ; ne pas créer de deuxième calque Base. Les coefficients sont des objectifs, pas des réglages déjà implémentés. Les futures actions de caméra déplaceront les calques du monde sans déplacer la caméra du HUD.

## 5. Objets, événements et données

- Objets globaux : définitions réellement partagées entre les chapitres (Itri, objets communs du HUD, collectibles ou ennemis communs).
- Objets locaux : décor, plateformes et mécanismes propres au niveau, boss, éléments de menu et de narration. MenuLogo existe déjà dans MainMenu.
- Groupes d'objets à créer au besoin : Platforms, Enemies, Hazards, Collectibles, RestorableObjects.
- Groupes d'événements locaux à introduire avec les mécaniques : Initialization, Player, Enemies, Interactions, Progression, Camera, UI, Audio.
- External Events à introduire lorsque la logique devient commune : PlayerMovement, PlayerCombat, PlayerPowers, PlayerHealth, CameraFollow, HUD. Lier les feuilles aux scènes concernées ; conserver un contrat cohérent de noms, comportements et variables des objets référencés.
- External Layouts : seulement pour les agencements réellement réutilisables, notamment le HUD si pertinent. Les trois chapitres demeurent des scènes distinctes.

| Portée | Données |
|---|---|
| Globale | Score = 0 et BestScore = 0, créées lors de MVP.01 ; santé et souvenirs à venir |
| Scène | Temps du chapitre, fragments collectés, état et coordonnées du checkpoint (à créer au besoin) |
| Objet | Santé, état, direction, invulnérabilité (à créer au besoin) |

Les variables globales vivent pendant la session de jeu. BestScore nécessitera un mécanisme de stockage local explicite pour survivre à la fermeture. Les checkpoints feront l'objet de leur propre logique. Aucun composant vide n'est créé uniquement par anticipation.

## 6. Nommage et ressources

- Scènes, objets, groupes, variables, feuilles d'événements externes, layouts externes et animations : PascalCase.
- Chronomètres et fichiers de médias : snake_case ; noms de fichiers en minuscules sans espaces ni accents.
- Importer les fichiers depuis leur emplacement définitif sous game/assets ; conserver des chemins relatifs au projet (par exemple assets/ui/azru_logo.png).
- Privilégier PNG pour les images transparentes, OGG pour la musique, WAV/OGG pour les SFX et TTF/OTF pour les polices.
- Conserver les informations d'origine et de licence des ressources tierces. Aucun fichier graphique intermédiaire dans le dépôt.

## 7. État et validation de MVP.01

Ont été vérifiés en binôme : ouverture et prévisualisation, sept scènes, six calques par chapitre, conversion multifichier, import d'une ressource et portabilité. Deux modifications distinctes, Djurdjura et Tassili, ont été intégrées par Pull Requests sans conflit de fusion. Une divergence de branche locale a été corrigée puis la version intégrée a été prévisualisée sur les deux ordinateurs.

Ce test valide l'isolation des modifications de scènes ; il ne garantit pas la fusion automatique des modifications globales ou d'importations simultanées. Le gameplay et les critères d'exécution pédagogique restent à valider durant le MVP.

## MVP.03 — Fondations techniques et personnage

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

## MVP.04.01 — Préparation des mécaniques communes

### Variables globales

| Variable | Type | Valeur initiale |
|---|---|---|
| Score | Number | 0 |
| BestScore | Number | 0 |
| Health | Number | 5 |
| MaxHealth | Number | 5 |
| WindUnlocked | Boolean | False |
| MemoryDjurdjura | Boolean | False |
| MemoryTassili | Boolean | False |
| MemoryCitadelle | Boolean | False |

### Variables de scène

| Variable | Type | Valeur initiale (Djurdjura) |
|---|---|---|
| GameState | String | Playing |
| TimeLimit | Number | 300 |
| FragmentsRequired | Number | 3 |
| FragmentsCollected | Number | 0 |
| NextScene | String | Tassili |
| CheckpointX | Number | 252 |
| CheckpointY | Number | 602 |
| FallLimitY | Number | 1000 |
| DamageRequest | Number | 0 |
| HealRequest | Number | 0 |
| FallRequested | Boolean | False |
| RespawnRequested | Boolean | False |
| InteractionConsumed | Boolean | False |

### Variables de l'objet Itri

| Variable | Type | Valeur initiale |
|---|---|---|
| State | String | Idle |
| Facing | Number | 1 |
| Invulnerable | Boolean | False |
| AttackId | Number | 0 |

### Groupes d'objets

- Platforms : Ground, GroundSprite, JumpThroughPlatform.
- SolidPlatforms : Ground, GroundSprite.
- Les groupes de terrain sont propres à chaque chapitre.

### External Events

- GameSessionEvents : initialisation du chapitre et contrôle
  commun des interactions.
- PlayerEvents : états, animations et orientation d'Itri.
- CameraEvents : suivi du joueur et parallaxe.

Ordre actuel des liens dans Djurdjura :

1. GameSessionEvents
2. PlayerEvents
3. CameraEvents

Les autres feuilles d'événements seront créées progressivement
lors de l'implémentation des mécaniques correspondantes.

### Gestion des états d'Itri

États de locomotion : Idle, Run, Jump, Fall.

États prioritaires réservés : Attack, Dash, Hurt, Talk, Defeat.

Les événements de locomotion et d'orientation sont exécutés
uniquement lorsque GameState vaut Playing et qu'Itri se trouve
dans un état de locomotion.

Convention d'orientation :
- Facing = -1 : gauche.
- Facing = 1 : droite.

### Communication entre les systèmes

- DamageRequest : demande de dégâts.
- HealRequest : demande de soins.
- FallRequested : détection d'une chute.
- RespawnRequested : demande de réapparition.
- InteractionConsumed : verrou commun des interactions avec E.

La gestion de la santé sera centralisée dans PlayerEvents.
Les autres systèmes transmettront leurs demandes sans modifier
directement Health.

Le verrou d'interaction est libéré lorsque E n'est plus maintenue.

### Initialisation du chapitre

GameSessionEvents initialise les données de scène et capture
automatiquement la position initiale d'Itri comme checkpoint.

Les données globales ne sont pas réinitialisées au début
d'un chapitre.

Le combat, les pouvoirs, les ennemis, les collectibles,
les chronomètres et les transitions seront implémentés
dans les prochaines étapes de MVP.04.