# MVP.06-07-SETUP — Socle commun Tassili et Citadelle

## SETUP.01 — Audit (validé)

Référence : MVP.05, commit `d9916db`, GDevelop 5.7.290, 69 tests statiques réussis.
Djurdjura possède 132 instances, 13 objets locaux et dix feuilles communes.
Tassili et Citadelle sont des squelettes (Itri, six calques, deux variables de temps). 96 PNG déclarés sur 142 existants.

Décision du binôme : option C ; le déblocage du vent ne devient pas une condition de sortie de Djurdjura. Aucune modification du parcours ni du tutoriel. Le franchissement du ravin sans Dash n'a pas été confirmé en jeu ; le vent peut logiquement rester verrouillé à la transition. MVP.06 devra donc tenir compte de cet état lors de la conception des obstacles exigeant le Dash (chemin praticable ou mécanisme de rattrapage à décider dans MVP.06).

## SETUP.02 — Adaptation des systèmes communs

### Pont et restauration

Le groupe natif `Power — Bridge Restoration` est déplacé sans modification de ses conditions/actions depuis PowerEvents vers Djurdjura. Ordre :

1. Bridge — Capture Inactive Geometry
2. Power — Bridge Restoration
3. Lien PowerEvents (initialisation du cooldown, restauration commune, effets, Dash)
4. Bridge — Align Restored Geometry

La réinitialisation du cooldown du Dash au tout premier frame se trouve désormais après le groupe du pont, sans dépendance avec son interaction. La priorité sur la restauration générique et la consommation unique de E sont conservées. RestorableObjects conserve ses membres existants à Djurdjura, y compris le pont ; la restauration générique demeure le fallback initial. La géométrie, le score, les VFX, les instances et les paramètres d'Itri ne sont pas changés.

Les dix feuilles communes conservent leur ordre relatif. Aucun objet de terrain global ne leur est directement référencé ; les plateformes locales futures utiliseront le comportement natif Platform.

### Contrat de sortie commun

`PortalAccessGranted` (Boolean, variable de scène) est ajouté aux trois chapitres :

| Chapitre | Initiale | Condition de sortie |
|---|---|---|
| Djurdjura | true | Trois fragments ; conditions normales d'interaction |
| Tassili | true | Trois fragments ; conditions normales d'interaction |
| Citadelle | false | Trois fragments ; conditions normales d'interaction ; résolution finale validée par BossEvents |

ProgressionEvents ouvre le portail seulement si FragmentsCollected >= FragmentsRequired et PortalAccessGranted = true. Si les fragments manquent ou si l'autorisation est fausse, le portail reste fermé. La transition par E vérifie exactement la même autorisation ainsi que les conditions existantes (Playing, santé positive, interaction disponible, Idle/Run, collision, portail le plus proche). Les bonus temporels et RunResult restent gérés par ProgressionEvents.

Le membre B configurera BossEvents pour rendre PortalAccessGranted vrai uniquement lorsque toutes les conditions finales prévues sont satisfaites, avant l'exécution de ProgressionEvents. Aucune réinitialisation commune ne doit rendre l'autorisation vraie en Citadelle. Le respawn n'en change pas la valeur. Cette variable locale est initialisée par la scène, pas conservée d'un chapitre à l'autre.

Les autres variables de scène, les liens d'événements des chapitres suivants et leurs HUD seront préparés durant SETUP.03 ; BossEvents et les ressources seront préparés durant SETUP.04. Aucun gameplay du boss n'est implémenté ici.

### Validation technique

Deux anciens tests structurels sont ajustés uniquement pour le déplacement du groupe du pont et la séparation des récompenses ; les assertions fonctionnelles sur la géométrie, la priorité, l'interaction et le score sont conservées. Le nouveau fichier de tests vérifie notamment l'absence de dépendance aux objets locaux de Djurdjura, les valeurs initiales du verrou, le tableau de vérité du portail et la protection de la transition.

Depuis la racine :
```powershell
py -B -m unittest discover -s tests -v
```

Vérifications fonctionnelles GDevelop à faire par le binôme :
- Partie Djurdjura : restauration du pont sur chaque rive, une seule récompense de 50 points, géométrie correcte, effet de résonance et état Talk puis Idle.
- Restauration de la pierre du vent ; Dash et retour à vitesse normale ; pont toujours facultatif.
- Portail fermé avec 0 à 2 fragments, ouvert avec 3, interaction E vers Tassili. Aucun nouveau prérequis de vent.
- Pause/grimoire, dégâts/chute/checkpoint et conservation des données globales.
- Tassili et Citadelle restent des squelettes dans ce lot. Leur aperçu fonctionnel et celui du verrou final seront validés après SETUP.03/04.

## SETUP.03 — Préparation technique des chapitres

SETUP.02 : les neuf scénarios fonctionnels ont été validés par le binôme dans GDevelop.

### Configuration des scènes

| Paramètre | Tassili | Citadelle |
|---|---|---|
| TimeLimit / TimeRemaining | 420 | 540 |
| FragmentsRequired / FragmentsCollected | 3 / 0 | 3 / 0 |
| NextScene | Citadelle | Victory |
| PortalAccessGranted | true | false |
| GameState / StateBeforeInput | Playing | Playing |
| Spawn Itri / checkpoint initial | (270, 575) | (270, 575) |
| LevelLeft / LevelRight (provisoires) | 0 / 2200 | 0 / 2200 |
| CameraRiseLimit / FallLimitY | 300 / 1000 | 300 / 1000 |

Chaque scène dispose des 20 variables de scène communes (dont PortalAccessGranted, sans TutorialHint). Les UUID de TimeLimit, TimeRemaining, PortalAccessGranted et de l'instance Itri préexistants sont conservés.

Les dix feuilles communes sont liées dans le même ordre qu'à Djurdjura. Les deux groupes locaux `Terrain — Horizontal Bounds` et `UI — Session Status` sont repris à l'identique, respectivement avant et après CameraEvents. Les 17 instances UI (dont SessionOverlay et 16 instances HUD) ont des UUID d'instance propres ; les valeurs SlotIndex et leurs identifiants d'override sont conservés. Le SessionOverlay est un objet local dans chaque scène et n'est pas un dialogue de Tafsut. Aucun tutoriel ni personnage Tafsut n'a été importé.

### Sols locaux et recette provisoire

Le sol physique est nécessaire pour prévisualiser les systèmes. Deux ressources sont donc déclarées dès SETUP.03, en anticipation de SETUP.04 :

- assets/environments/tassili/terrain/sandstone_ground.png
- assets/environments/citadelle/terrain/stone_ground.png

Les objets locaux TassiliGroundSprite et CitadelleGroundSprite utilisent le comportement natif Platform (NormalPlatform), avec des masques rectangles adaptés à la surface opaque réelle de leurs textures (Y sprite 335 et 306 respectivement). Les deux groupes Platforms et SolidPlatforms contiennent uniquement le sol local à cette étape. Aucun objet global de terrain n'est utilisé dans les deux nouvelles scènes. Les plateformes supplémentaires seront ajoutées durant SETUP.04.

Les groupes Enemies, Hazards et RestorableObjects sont définis localement. Tassili exclut CorruptionWave du groupe Hazards, Citadelle l'inclut. FallenGuardian reste exclu d'Enemies. Aucun objet local de Djurdjura n'y est référencé.

Deux modules de sol de 960 × 320 sont placés sur X=0–1920 avec surface Y=575. La limite provisoire du monde est X=2200 afin de permettre la recette de chute à droite. Le placement de départ et de réapparition est X=270, Y=575.

Sept instances ordinaires sont placées provisoirement sur ce sol, exclusivement pour tester les systèmes :

| Objet | X | Y | Rôle |
|---|---:|---:|---|
| MemoryFragment I | 450 | 500 | Collecte |
| GrimoirePage | 650 | 500 | Souvenir du chapitre (MemoryChapter attribué à la scène) |
| MemoryFragment II | 850 | 500 | Collecte |
| Checkpoint | 1050 | 575 | Activation et réapparition |
| MemoryFragment III | 1250 | 500 | Collecte |
| HealthTalisman | 1420 | 510 | Soin si vie non pleine |
| Portal | 1670 | 575 | Transition et verrouillage de la victoire |

Chaque scène compte ainsi 27 instances : Itri, deux sols, sept objets de recette et 17 instances UI. Aucune mécanique ni variable de triche, aucun événement de simulation, aucun changement des règles globales. Les sept placements de recette et la marge de chute seront retirés ou reconduits explicitement comme éléments du socle à la stabilisation SETUP.05 ; ils ne constituent pas le parcours définitif. Les futurs membres composeront entièrement les parcours et leurs limites propres en MVP.06/07.

Le panneau et les menus de session restent identiques au HUD V3. Les décors ne sont pas préparés à cette étape.

### Recette fonctionnelle SETUP.03

1. Aperçu Tassili directement : Itri apparaît sur le terrain, sans chute automatique ; son attaque, ses déplacements et son saut fonctionnent. HUD 07:00, 0/3, cinq cœurs sur une nouvelle prévisualisation.
2. Aperçu Citadelle directement : même logique, chronomètre 09:00, sans Tafsut, portail verrouillé.
3. Dans Tassili, ouvrir pause et grimoire, vérifier le gel du chronomètre et la reprise. Collecter la page et vérifier que Tassili (pas Djurdjura) est indiqué comme souvenir retrouvé.
4. Collecter les trois fragments (100 pts chacun), activer le checkpoint, constater le portail ouvert ; E fait passer vers Citadelle.
5. À l'arrivée en Citadelle, vérifier que score, PV, vent et souvenirs globaux persistent ; chronomètre 09:00, fragments à 0, checkpoint au spawn. Collecter la page Citadelle et vérifier le grimoire.
6. En Citadelle, collecter trois fragments : le portail doit rester fermé ; E ne doit pas déclencher la victoire. Aucun boss ni accès final n'est implémenté.
7. Tester la chute au-delà de l'extrémité du sol (X>1920) : un PV perdu, respawn au checkpoint activé ou au spawn.
8. Si un aperçu lancé depuis Djurdjura possède le vent, tester le Dash après la transition vers Tassili. Une prévisualisation directe d'une scène débute avec WindUnlocked=false par défaut ; ce n'est pas une régression.
9. Si nécessaire, utiliser le débogueur de prévisualisation pour consulter les variables globales et locales ; n'enregistrer aucun changement permanent de variables pour simuler le boss.

Les 76 tests existants sont conservés sans modification ; neuf tests supplémentaires vérifient les contrats des scènes, leur HUD, leurs groupes, leurs objets locaux et l'absence de tutoriel. Les objets de recette ne sont pas imposés comme futurs placements définitifs par ces tests.

## SETUP.04 — Ressources et mécanismes spécifiques

SETUP.03 : les neuf scénarios fonctionnels ont été validés par le binôme dans GDevelop.

### Catalogue partagé avant le gel

AZRU.json passe de 98 à 142 ressources PNG déclarées : les 44 fichiers déjà présents mais non enregistrés sont ajoutés au catalogue natif, sans réimportation ni modification physique. Les déclarations existantes sont conservées, y compris les deux sols enregistrés pendant SETUP.03. Les dossiers vides (.gitkeep) ne sont pas des ressources. Sont également enregistrés les PNG de narration et d'interface disponibles mais pas encore utilisés : ils pourront être sélectionnés dans l'éditeur sans nouvelle déclaration partagée. Aucun objet global, variable globale, paramètre d'Itri ou asset n'est modifié.

### Objets locaux de Tassili (membre A)

| Objet | Ressource | Fonction initiale |
|---|---|---|
| TassiliGroundSprite | sandstone_ground.png | Sol natif NormalPlatform (inchangé) |
| TassiliPlatform | sandstone_rock.png | Plateforme traversable Jumpthru |
| TassiliSky | sky.png | Fond |
| TassiliDistantRocks | distant_rocks.png | Arrière-plan |
| TassiliCliffs | cliffs.png | Arrière-plan |
| TassiliRockShelter | rock_shelter.png | Décor de grotte / abri |
| TassiliDesertShrub | desert_shrub.png | Décoration |
| TassiliSanctuary | sanctuary.png | Décoration |

Le rocher est utilisé comme première définition de plateforme locale avec un masque rectangulaire limité au sommet central du rocher (X 520–734, Y 244–400 en pixels source). Cela évite une surface invisible sur les bords transparents. Sa largeur utile, les dimensions et le placement des instances pourront être ajustés localement par A dans MVP.06. Ne pas ajouter de plateforme globale. Aucun objet ou événement de Tafsut, ni CorruptionWave dans Hazards.

### Objets locaux de Citadelle (membre B)

| Objet | Ressource | Fonction initiale |
|---|---|---|
| CitadelleGroundSprite | stone_ground.png | Sol natif NormalPlatform (inchangé) |
| CitadellePlatform | restored_slab.png | Dalle traversable Jumpthru, masque sur la surface opaque (X 181–1991, Y 226–501) |
| CitadelleDistantCitadel | distant_citadel.png | Fond |
| CitadelleTempleGallery | temple_gallery.png | Arrière-plan |
| CitadelleAncientColumn | ancient_column.png | Décoration |
| CitadelleBrokenColumn | broken_column.png | Décoration |
| FallenGuardian | 17 PNG dédiés | Sprite du boss |
| AncestralSeal | ancestral_seal_inactive.png | Sceau, Activated=false par instance |
| AncestralCore | ancestral_core.png | Cœur, Activated=false |
| AncestralDoor | ancestral_door_closed.png | Porte, Opened=false |
| BossCorruptionEffect | corruption.png | Sprite VFX local disponible |
| TafsutFinalGuide | 4 PNG Idle de Tafsut | Apparition narrative future |
| TafsutFinalPanel | dialogue_panel.png | Panneau de dialogue |
| TafsutFinalPortrait | 4 PNG Idle de Tafsut | Portrait |
| TafsutFinalSpeaker | Texte | Nom Tafsut |
| TafsutFinalText | Texte vide | Dialogue à écrire dans MVP.07 |

Les 9 objets locaux de Tassili et les 17 objets locaux de Citadelle incluent aussi leur SessionOverlay préexistant. Aucune instance supplémentaire n'est placée. Les décors sont des Sprites sans comportement physique ou appartenance aux groupes gameplay. Les arrière-plans restent à placer sur BG/BG_Near ; les décors sur les calques pertinents ; les terrains sur Base. Utiliser les calques et la caméra existants. Dans les deux scènes, les sols restent dans Platforms et SolidPlatforms ; les nouvelles Jumpthru sont uniquement dans Platforms, conformément au contrat des plateformes traversables. Les masques et tailles sont des modèles techniques, pas du level design final.

### Fallen Guardian et contrat du boss

Le boss est exclusivement un objet local de Citadelle. Sept animations natives utilisent tous les 17 PNG d'origine :

| Animation | Frames | Boucle | Intervalle initial (s) |
|---|---:|---|---:|
| Idle | 4 | oui | 0,20 |
| Attack | 4 | non | 0,15 |
| CombatPose1 | 1 | non | 0,20 |
| CombatPose2 | 1 | non | 0,20 |
| CombatPose3 | 1 | non | 0,20 |
| Recover | 2 | non | 0,20 |
| Purify | 4 | non | 0,20 |

Idle est la première animation. Les trois poses sont indépendantes afin de pouvoir être choisies selon les phases. Les durées servent à l'aperçu des sprites, pas à la conception du combat. Les PNG ont des dimensions différentes : le point Feet et l'origine sont alignés au bas de la silhouette de chaque frame (coordonnées source), le centre et le masque rectangulaire de 220 × 350 sont relatifs à cette référence. La taille finale, les éventuels ajustements visuels et le masque de combat seront vérifiés en jeu par B ; aucun PNG n'a été redimensionné.

FallenGuardian ne fait partie ni d'Enemies ni d'Hazards et n'utilise pas leur comportement standard. LastHitAttackId (number, -1) est préparé pour une éventuelle protection contre les dégâts répétés dans une attaque. Aucun PV, dégât, phase, attaque, déplacement, timer ou récompense du boss n'est fixé durant le setup.

Les sceaux, le cœur et la porte ne font pas partie de RestorableObjects : leur activation est spécifique au boss-puzzle. Deux instances du même AncestralSeal auront chacune leur booléen Activated indépendant. Les objets sont inertes et sans comportement physique lors du setup. Les seuls visuels disponibles sont le sceau inactif, le cœur et la porte fermée : aucun sprite imaginaire de sceau actif ou de porte ouverte n'est déclaré. Les changements d'état visuels pourront être obtenus par des effets natifs, animations locales ou visibilité avec les ressources existantes. Toute éventuelle nouvelle image indispensable après le gel devra passer par un correctif partagé coordonné. Les conditions exactes de victoire et les éventuelles collisions de la porte seront décidées dans MVP.07.

BossEvents est créé dans game/externalEvents/bossevents.json ; la référence multifichier et l'entrée de dossier sont inscrites dans AZRU.json. La feuille a Citadelle comme associatedLayout et n'est liée qu'à cette scène, immédiatement après HazardEvents et avant PlayerEvents. Elle contient quatre groupes natifs vides : Encounter & Narrative, Seals & Phases, Attacks & Vulnerability, Purification & Exit. Les dix feuilles communes gardent leur ordre relatif. Les groupes sont des emplacements réservés à B, pas des événements de simulation.

Contrat d'intégration MVP.07 (à implémenter par B seulement) :
- Les événements de combat communs placent AttackHitbox avant BossEvents mais n'appliquent les dégâts qu'aux membres d'Enemies. Pour toucher le boss, utiliser une collision locale avec AttackHitbox sous GameState=Playing et Itri.State=Attack, timer Itri "attack_duration" >= 0,10 et < 0,30, vulnérabilité du boss, et différence entre LastHitAttackId et Itri.AttackId. Ne pas changer les systèmes communs.
- Les dégâts vers Itri doivent passer par DamageRequest, en combinant les demandes avec max(DamageRequest, dégâts) et en respectant les règles de contact, de Dash et d'invulnérabilité existantes. BossEvents étant avant PlayerEvents, ces demandes sont traitables dans la même frame. Ne pas décrémenter Health directement.
- Respecter GameState, pause, grimoire, Dialogue et la consommation unique de l'interaction E (InteractionConsumed).
- BossPurified (Boolean, false) est une variable locale de Citadelle servant à mémoriser la purification finale. PortalAccessGranted reste false ; aucune activation n'est ajoutée au setup. Seul BossEvents autorisera le portail lorsque toutes les conditions finales définies par MVP.07 sont réunies. ProgressionEvents exigera toujours les trois fragments et gardera la transition Victory commune.
- TafsutFinalShown (Boolean, false) est locale à Citadelle. B déclenchera la dernière intervention uniquement à l'approche du boss si elle est false, la passera à true au déclenchement et ne la réinitialisera pas au respawn. Créer/placer les éléments de dialogue uniquement dans MVP.07. La variable est initialisée à l'entrée du chapitre ; une nouvelle partie recommence naturellement la scène. Pas de tutoriel, de texte de solution, ni de déclenchement ajouté dans ce lot. Les objets graphiques réutilisent les définitions visuelles de Djurdjura, avec identifiants propres.
- Rappel (option C) : le vent n'est pas forcé au changement de chapitre ; traiter le cas WindUnlocked=false dans MVP.06 avant tout obstacle nécessitant le Dash, sans réinitialiser les valeurs globales.

### Tests et recette fonctionnelle SETUP.04

Les 85 tests existants restent inchangés. Dix tests spécifiques vérifient le catalogue complet, les objets locaux, les groupes natifs, les références des sprites et des UUID, BossEvents et son ordre, les 17 frames, les points Feet, l'isolation mécanique et les valeurs initiales de la fin du chapitre. Ces tests n'imposent aucun placement et n'exigent pas que BossEvents reste vide après cette livraison.

Depuis la racine :
```powershell
py -B -m unittest discover -s tests -v
```

Neuf scénarios GDevelop à valider :
1. Ouverture de game/AZRU.json en mode multifichier, sans ressources manquantes ni erreurs de chargement. Catalogue avec 142 PNG.
2. Tassili : vérifier les neuf objets locaux, les ressources de décor et l'absence de Tafsut et de boss. Aucune nouvelle instance sur la carte.
3. Citadelle : vérifier les 17 objets locaux : décors, FallenGuardian, sceau, cœur, porte, VFX et cinq objets Tafsut ; aucun de ces nouveaux objets placé.
4. Inspecter TassiliPlatform et CitadellePlatform dans le gestionnaire d'objets : comportement Platform / Jumpthru, masque personnalisé adapté au sprite, membres de Platforms et non de SolidPlatforms. Les deux anciens sols restent NormalPlatform et dans les deux groupes. Les surfaces seront testées avec les instances de level design lors de MVP.06/07 ; une éventuelle instance temporaire de recette ne doit pas être conservée.
5. Ouvrir FallenGuardian dans l'éditeur d'objet : Idle, Attack, CombatPose1/2/3, Recover et Purify ; 17 images chargées, point Feet et origine cohérents, seule Idle en boucle. Contrôler l'aperçu des animations.
6. Ouvrir BossEvents : association Citadelle, quatre groupes vides. Citadelle seule possède un lien après HazardEvents et avant PlayerEvents. Aucune feuille commune modifiée.
7. Aperçus Tassili/Citadelle : Itri sur le même sol de recette, HUD et pause/grimoire fonctionnels, chronomètres 07:00 / 09:00. Aucune intervention Tafsut.
8. Collecter les trois fragments, passer de Tassili à Citadelle ; après collecte des trois fragments de Citadelle, confirmer que le portail reste verrouillé et ne déclenche pas Victory. BossPurified et TafsutFinalShown restent false.
9. Aperçu Djurdjura : vérifier le terrain, le HUD, le pont restaurable et le portail ; les ressources et systèmes initiaux ne changent pas.

Les 27 instances de recette et les limites provisoires de chaque nouvelle scène sont inchangées durant SETUP.04. SETUP.05 traitera leur stabilisation, les recettes finales, le contrat de propriété des fichiers et la fusion Git. Ne pas sauvegarder de montage temporaire de test ni modifier les fichiers communs indépendamment.

## SETUP.05 — Tests, documentation et stabilisation Git

SETUP.04 : les neuf scénarios fonctionnels ont été validés par le binôme dans GDevelop.

### Socle de départ nettoyé

Tassili et Citadelle passent chacun de 27 à 20 instances. Sept placements de recette par chapitre sont retirés : trois MemoryFragment, un GrimoirePage, un Checkpoint, un HealthTalisman et un Portal. Les définitions globales de ces objets et leurs événements restent intacts. Les deux modules de sol, Itri et les 17 éléments UI (HUD V3 + SessionOverlay) sont conservés pour permettre une prévisualisation indépendante sans chute au démarrage. Ce terrain de 1920 px est un échafaudage technique de départ, à adapter dans chaque MVP ; il ne constitue pas un niveau définitif.

La limite LevelRight est ramenée de 2200 à 1920 dans les deux scènes pour supprimer la marge de chute artificielle de la recette. Chaque membre devra définir ses limites et son FallLimitY en fonction de son parcours, et maintenir le checkpoint initial au point de spawn. À ce stade, il n'y a plus ni fragment, ni checkpoint placé, ni portail dans ces scènes ; une partie lancée dans Djurdjura peut arriver à Tassili, mais le parcours final ne peut pas encore être terminé. Aucune manipulation du terrain ou du gameplay de Djurdjura.

Les 14 instances retirées sont sauvegardées dans tests/setup05_transition_fixtures.json, hors du jeu. Elles ne sont chargées par aucune scène et ne sont pas actives dans la version livrée. L'outil de prévisualisation peut les réinstancier dans une copie temporaire pour reproduire la recette validée SETUP.03/04.

### Contrat de transition final

| Paramètre | Djurdjura | Tassili | Citadelle |
|---|---|---|---|
| TimeLimit / TimeRemaining initial (s) | 300 | 420 | 540 |
| FragmentsRequired / FragmentsCollected initial | 3 / 0 | 3 / 0 | 3 / 0 |
| Destination | Tassili | Citadelle | Victory |
| PortalAccessGranted initial | true | true | false |
| LevelLeft / LevelRight | 0 / 14000 | 0 / 1920 (socle) | 0 / 1920 (socle) |
| FallLimitY / CameraRiseLimit | 1000 / 300 | 1000 / 300 | 1000 / 300 |
| Souvenir optionnel attendu | MemoryDjurdjura | MemoryTassili | MemoryCitadelle |

Les variables de scène sont initialisées par GameSessionEvents au début de chaque chapitre : GameState=Playing, StateBeforeInput=Playing, FragmentsCollected=0, TimeRemaining=max(0, TimeLimit), chapter_timer remis à zéro, CheckpointX/Y=Itri.X/Y, DamageRequest=HealRequest=0 et FallRequested/RespawnRequested/InteractionConsumed=false. Les états des instances démarrent avec leurs valeurs propres ; EnemyEvents et HazardEvents configurent leurs données de mouvement. Un respawn replace Itri au checkpoint sans relancer la scène, ni régénérer ses collectibles ni réinitialiser le chronomètre, le vent, le score ou les souvenirs.

| Donnée globale | Type / défaut du projet | Comportement |
|---|---|---|
| Score | number / 0 | Conservé ; +floor(max(0, TimeRemaining)) une fois à la sortie |
| Health | number / 5 | Conservé entre chapitres |
| MaxHealth | number / 5 | Inchangé |
| WindUnlocked | Boolean / false | Conservé |
| MemoryDjurdjura, MemoryTassili, MemoryCitadelle | Boolean / false | Conservés ; une page unique par chapitre |
| RunResult | string / InProgress | Conservé en parcours ; Victory à la dernière transition, défaite gérée par les systèmes existants |
| BestScore | number / 0 | Record relu depuis le stockage local puis mis à jour à Victory si dépassé |
| ScoreStorage | string / AZRU | Nom du stockage ; initialisé au menu principal |

ScoreEvents réinitialise Score, Health=MaxHealth, WindUnlocked, les trois souvenirs et RunResult lorsque Prologue commence, pas à l'entrée des chapitres. La collecte utilise MemoryChapter par instance de GrimoirePage : affecter exactement "Tassili" ou "Citadelle" ; la page acquise donne +150 une seule fois. Les fragments apportent +100 chacun. Le souvenir n'est pas un verrou de progression.

Option C maintenue : Djurdjura n'exige pas WindUnlocked=true au portail. La possibilité de le finir sans vent n'a pas été confirmée en jeu. Concevoir dans MVP.06 un rattrapage via une instance de RestorationStone (objet global existant) avec UnlocksWind=true ou une voie praticable sans Dash, avant le premier obstacle qui nécessiterait le pouvoir ; le choix de conception reste à valider dans MVP.06. Ne pas forcer WindUnlocked ni réinitialiser les données à l'entrée de Tassili. B ne doit pas supposer le vent acquis tant que A n'a pas assuré ce contrat ; prévoir au minimum des essais avec et sans vent. Les deux branches partent du même socle sans dépendre d'une implémentation provisoire de l'autre.

### Prévisualisation indépendante et reproductible

1. Prévisualisation normale : ouvrir le vrai game/AZRU.json dans GDevelop, sélectionner Tassili ou Citadelle dans la liste des scènes et lancer l'aperçu de cette scène (pas l'aperçu depuis le début du jeu). Les valeurs globales par défaut sont Health=5, Score=0, WindUnlocked=false, souvenirs=false. Le chronomètre est celui du chapitre. Cette méthode vérifie aussi le cas sans vent. MainMenu reste la scène de démarrage du jeu.
2. Profil de progression : fermer GDevelop après avoir enregistré les modifications locales, ouvrir PowerShell à la racine et exécuter, par exemple :

```powershell
py -B tests/preview_chapter.py tassili --wind on --health 3 --score 750 --memories djurdjura
py -B tests/preview_chapter.py citadelle --wind on --health 2 --score 1200 --memories djurdjura tassili
```

Chaque commande crée une copie séparée de game dans un nouveau dossier temporaire système, hors du dépôt (environ 125 Mio), modifie seulement les données globales de profil dans son AZRU.json et affiche le chemin à ouvrir. Le record du profil utilise un nom de stockage AZRU_PREVIEW_… différent d'AZRU. Le jeu source, les scènes, événements, assets et index Git ne sont pas modifiés. Dans GDevelop, ouvrir le fichier indiqué, puis prévisualiser directement la scène demandée. Ne pas passer par MainMenu, qui rétablit ScoreStorage=AZRU, ni Prologue si l'on veut conserver le profil injecté. Options wind=on/off, health=1–5, score entier >=0 et memories parmi djurdjura/tassili/citadelle. Les variables locales de chapitre gardent leur configuration réelle.
3. Recette de transition : sur la version SETUP.05 seulement, ajouter --recipe à la commande. L'outil réintroduit dans la copie les 27 instances et LevelRight=2200 des deux scènes précédemment validées. Il refuse les scènes qui ne correspondent plus au squelette ainsi que BossEvents non vide, pour éviter une recette ambiguë après le début du level design. Il n'ouvre pas automatiquement GDevelop. Les événements et le verrou final demeurent identiques.

```powershell
py -B tests/preview_chapter.py tassili --recipe --wind on --health 3 --score 750 --memories djurdjura
py -B tests/preview_chapter.py djurdjura --recipe
```

Fermer GDevelop après chaque essai et supprimer uniquement le dossier temporaire affiché par l'outil (pas le dépôt). Ne copier aucun fichier modifié de la variante vers le dépôt. Les résultats de ces profils servent à la recette technique, pas à un score réel ni à un équilibrage de parcours. Si Python n'est pas disponible, le débogueur de prévisualisation peut servir à modifier seulement les variables runtime, sans enregistrer le projet ; l'outil Python est recommandé pour les préconditions reproductibles.

### Périmètre Git gelé après validation et fusion

Branche commune : feat/mvp06-07-setup. Après revue, tests GDevelop et fusion dans main, créer le tag commun mvp.06-07-setup sur le commit intégré, une seule fois. Ce tag est la base obligatoire des deux branches.

| Fichier autorisé | Membre A : feat/mvp06-tassili | Membre B : feat/mvp07-citadelle |
|---|---|---|
| game/layouts/tassili.json | oui | non |
| game/layouts/citadelle.json | non | oui |
| game/externalEvents/bossevents.json | non | oui |
| docs/MVP06.md | oui | non |
| docs/MVP07.md | non | oui |
| tests/test_mvp06_tassili*.py | oui | non |
| tests/test_mvp07_citadelle*.py | non | oui |
| tests/RECETTE_MVP06.md | oui | non |
| tests/RECETTE_MVP07.md | non | oui |

Tous les autres fichiers sont gelés pour ces deux branches : game/AZRU.json, l'ensemble des objets et variables globaux, les 142 ressources déclarées et assets associés, les scènes MainMenu/Prologue/Djurdjura/Victory/GameOver, les dix feuilles communes, la documentation partagée, les tests et utilitaires communs, README.md et .gitignore. Aucun nouveau fichier de scène ou événement externe n'est à créer indépendamment. A place ses groupes d'événements particuliers dans tassili.json ; B utilise citadelle.json et BossEvents selon leur rôle. Les définitions locales peuvent être complétées à partir des ressources déjà déclarées.

Avant tout commit ou PR, GDevelop fermé :
```powershell
git status --short
py -B tests/check_chapter_scope.py tassili
# Pour B :
py -B tests/check_chapter_scope.py citadelle
py -B -m unittest discover -s tests -v
```
L'outil compare les fichiers modifiés au tag de départ, y compris commits, index, changements non indexés et nouveaux fichiers non ignorés. Il retourne une erreur si un fichier sort du périmètre. Il ne modifie ni les fichiers ni Git ; inspecter le diff avant toute restauration. En particulier, GDevelop peut réécrire AZRU.json en sauvegardant, même involontairement. Si le diff ne contient que des modifications accidentelles et qu'elles ne sont pas nécessaires, après fermeture de GDevelop restaurer uniquement le fichier concerné depuis son état commité, jamais tout le dépôt sans vérification.

Si une correction partagée est réellement indispensable (nouvelle ressource, bug commun, animation d'Itri, etc.), convenir d'un correctif unique sur une branche fix/ dédiée issue de main, le faire relire et le fusionner sur main. Les deux membres récupèrent ensuite le même commit corrigé sur leurs branches, GDevelop fermé. Contrôler le périmètre par rapport à ce nouveau commit via --base <commit> (qui doit être ancêtre de HEAD). Ne jamais créer deux correctifs concurrents du même fichier partagé. Ne pas fusionner les chapitres dans les branches de l'autre avant cette vérification de périmètre ; une fois les deux PR fusionnées sur main, effectuer la recette d'intégration globale.

### Procédure de fusion et départ commun

Le binôme valide la recette finale (voir tests/RECETTE_MVP06-07-SETUP.md) puis commite et pousse feat/mvp06-07-setup. La PR cible main et doit inclure toutes les étapes SETUP.02 à SETUP.05. Après fusion (PR recommandée), sur les deux postes :

```powershell
git switch main
git pull --ff-only origin main
git status --short
py -B -m unittest discover -s tests -v
git rev-parse HEAD
git rev-parse origin/main
```

Les deux hashes doivent être identiques sur les deux postes et la recette après fusion doit être concluante. Un seul membre crée et pousse le tag sur ce commit de main, pas sur l'ancien commit de la branche de préparation :
```powershell
git tag --list mvp.06-07-setup
git tag -a mvp.06-07-setup -m "Socle commun Tassili et Citadelle valide"
git push origin mvp.06-07-setup
```
Ne pas recréer/forcer un tag existant ; vérifier son commit si la première commande retourne un tag.

Membre A :
```powershell
git fetch origin --tags
git switch -c feat/mvp06-tassili mvp.06-07-setup
git rev-parse HEAD
git rev-parse "mvp.06-07-setup^{commit}"
git push -u origin feat/mvp06-tassili
```
Membre B :
```powershell
git fetch origin --tags
git switch -c feat/mvp07-citadelle mvp.06-07-setup
git rev-parse HEAD
git rev-parse "mvp.06-07-setup^{commit}"
git push -u origin feat/mvp07-citadelle
```
Les deux membres communiquent le hash complet et vérifient son égalité avec le tag. Les nouvelles discussions reçoivent toutes deux une archive de ce même commit stable (sans .git, autosaves, caches, exports ni ZIP précédent), ce document et leur périmètre. Ne pas commencer sur deux ZIPs de révisions différentes.

### Informations de transmission aux futurs MVP

Socle commun : GDevelop Desktop 5.7.290, 1280 × 720, 7 scènes, 6 calques, 31 objets globaux, 142 PNG déclarés, 10 feuilles communes ; 11 feuilles au total avec BossEvents. Djurdjura : 132 instances, 13 objets locaux. Tassili : 20 instances et 9 objets locaux. Citadelle : 20 instances et 17 objets locaux. HUD V3 et paramètres Itri préservés. Voir [ARCHITECTURE.md](ARCHITECTURE.md) et les sections SETUP.02–04 ci-dessus pour les noms et contrats exacts.

- MVP.06 / A : concevoir entièrement le parcours, limites et décors de Tassili à partir de son catalogue local ; exploration, grottes/canyons/fresques, FlyingSpirit, CorruptedOrb, maîtrise progressive du saut et du Dash, trois fragments et une page optionnelle MemoryChapter=Tassili. Aucun boss, CorruptionWave ni Tafsut. Assurer une progression valide avec le vent potentiellement verrouillé (option C), ne pas modifier les paramètres globaux d'Itri. Les plateformes spécifiques restent locales ; les groupes Platforms et SolidPlatforms doivent correspondre à leurs comportements. À la sortie, atteindre Citadelle sans réinitialiser les données. La Citadelle n'étant pas développée au départ de A, une transition réussie vers son squelette suffit pour tester la sortie de Tassili.
- MVP.07 / B : construire le parcours de Citadelle indépendamment de Tassili, utiliser CorruptionWave, les colonnes et les mécanismes préparés, deux instances d'AncestralSeal, AncestralCore, AncestralDoor et FallenGuardian. Les trois fragments et la résolution finale conditionnent la sortie ; l'intervention de Tafsut reste unique et narrative à l'approche du boss, sans procédure ni commandes révélées. Respecter BossEvents avant PlayerEvents, le gate PortalAccessGranted, les variables BossPurified/TafsutFinalShown, le traitement commun DamageRequest et l'unicité LastHitAttackId. Les paramètres du boss sont à définir en MVP.07. Aucun ajout aux groupes Enemies/Hazards/RestorableObjects pour les objets spécifiques au boss. Tester avec plusieurs profils avant que Tassili soit terminé ; ne pas dépendre de sa réalisation.

### Validation technique et clôture

Les 95 tests de SETUP.04 restent inchangés. Onze tests supplémentaires contrôlent les valeurs de production, la nouvelle partie, les initialisations/transition/respawn, le profil isolé, les données de recette et la séparation Git. Total : 106 tests réussis après superposition du ZIP différentiel. Les deux utilitaires sont testés sur des copies séparées ; le contrôle de périmètre accepte les chemins propres au membre et refuse un fichier partagé même si l'index et le worktree se compensent. Les tests statiques ne simulent pas la physique ni le rendu de GDevelop. La recette fonctionnelle de SETUP.05, la validation du binôme et la fusion/tag réels restent à effectuer. Une fois ce dernier contrôle validé, la base technique commune pourra être déclarée stable.
