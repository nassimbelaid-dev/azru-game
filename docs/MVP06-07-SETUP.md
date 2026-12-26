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
