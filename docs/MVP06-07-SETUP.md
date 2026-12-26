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
