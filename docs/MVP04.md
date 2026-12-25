# MVP.04 — Mécaniques et systèmes communs

Date de la mise à jour : 25 décembre 2026.

## 1. Périmètre et état

MVP.04 constitue le socle réutilisable de gameplay d'AZRU, développé dans Djurdjura avant le level design complet. Le code et les ajustements finaux sont livrés ; la fermeture de la branche, la fusion sur main et le tag `mvp.04` relèvent du binôme.

| Étape | Livrable |
|---|---|
| 04.01 | Variables, groupes et feuilles communes |
| 04.02 | Santé, dégâts, invulnérabilité et défaite |
| 04.03 | Attaque avec F, hitbox et cooldown |
| 04.04 | Gardiens terrestres et esprits volants : patrouille, dégâts, purification |
| 04.05 | Restauration et vent/dash |
| 04.06 | Pièges, dangers et chute hors niveau |
| 04.07 | Fragments, pages du grimoire et talismans |
| 04.08 | Checkpoints, portail et transition |
| 04.09 | Chronomètres et défaite sur expiration |
| 04.10 | Score, record local et nouvelle partie |
| 04.11 | États de partie, pause, grimoire, HUD et navigation |
| 04.12 | Audit, ajustements, documentation et contrôles statiques |

Les sept scènes et dix feuilles externes sont conservées. Les dix feuilles sont liées à Djurdjura. Les deux autres chapitres ne contiennent pas encore leur parcours ni l'ensemble des liens ; le MVP.05 doit les compléter. Il n'y a pas d'ennemi placé dans la scène de prototypage fournie, même si les objets et événements ennemis existent.

## 2. Ajustements validés pour le périmètre final

| Paramètre | Avant les derniers ajustements | Après |
|---|---:|---:|
| JumpSpeed | 650 | 835 |
| JumpSustainTime | 0,10 s | 0,13 s |
| DashSpeed | 850 px/s | 950 px/s |
| DashDuration | 0,20 s | 0,32 s |
| DashCooldown | 0,90 s | 1,20 s |
| Protection de contact pendant le dash | Non | Oui |
| Durée de CollectionEffect | 0,30 s | 0,16 s |

Les réglages précédemment validés du saut (environ +65 % théorique en hauteur), du pont et du vent sont conservés.

### Dash

Shift gauche ou droite, GameState = Playing, pouvoir du vent débloqué, DashActive = False, état Idle/Run/Jump/Fall et cooldown atteint. Le mouvement conserve la direction Facing. Distance horizontale théorique sans obstacle : 950 × 0,32 = 304 px (la distance effective dépend des collisions et de la fréquence d'exécution).

Le contrôle supplémentaire dans PlayerEvents exclut les dégâts de contact quand DashActive=True, State=Dash et dash_duration < DashDuration. Les demandes de dégâts non appliquées sont remises à zéro par le traitement existant. Un contact après expiration de la durée redevient dommageable, sauf invulnérabilité ordinaire. La chute reste prioritaire et peut enlever un PV/entraîner la défaite. Le dash ne désactive ni le comportement PlatformerObject ni les collisions des plateformes. La gravité n'est pas modifiée. Le délai de 1,20 s est mesuré depuis le début du dash.

Les deux frames Dash sont réglées à 0,16 s chacune. Le nettoyage en état Defeat retire AncestralWind et remet DashActive à False sans réactiver le joueur. En pause et grimoire, l'échelle temporelle reste nulle.

### Effet de collecte

Le visuel collection.png est une seule image de 1536 × 1024. Il n'y a donc pas de suite de frames à accélérer. L'objet CollectionEffect reçoit le comportement natif Tween. Lors de chaque collecte :

1. La règle de collecte, le score ou la demande de soin sont appliqués sans délai d'attente.
2. Le visuel est créé sur VFX, centré sur le collectible (216 × 144).
3. Deux tweens simultanés : expansion centrée vers 270 × 180, easing easeOutQuad ; opacité de 255 à 0, easing linear.
4. Le chronomètre collection_fx supprime l'instance après 0,16 s de jeu.

Les cinq chemins de création sont couverts. La disparition du collectible, les points, les fragments, les souvenirs et les conditions de soin sont préservés.

### Pont et vent

- Restauration par E à proximité sans consommation de fragments, de charge ou de cristal.
- Le pont restauré s'aligne sur la portée et la hauteur de marche de son état détruit grâce à sa géométrie capturée au début du chapitre.
- UnlocksWind = False par défaut pour les pierres ; l'instance spéciale de Djurdjura vaut True.
- Le pont ne débloque pas le vent.
- Le système de charges ancestrales reste une idée non implémentée.

### Extension des paysages

Reportée au MVP.05 : prolongement des paysages par duplication/modularité, conservation des proportions, traitement des raccords, parallaxe et limites de caméra. Aucune scène, ressource graphique ni position d'instance n'est modifiée par ce dernier patch.

## 3. Vérifications statiques

Exécutées sur une copie du ZIP fourni avec les fichiers correctifs :

```powershell
python -B -m unittest discover -s tests -p "test_mvp04_static.py" -v
```

Résultat : **10/10 contrôles réussis**. Les 32 combinaisons booléennes des protections et des chutes ont également été évaluées dans le contrôle du filtrage des dégâts.

- JSON lisibles et références multifichiers résolues.
- 78/78 ressources déclarées présentes ; références de sprites valides.
- Liens des scènes et références d'objets vérifiés.
- Réglages du saut, du dash et existence des conditions de nettoyage vérifiés.
- Pierre spéciale, pont et conditions de restauration conservés.
- Cinq chemins de collecte, deux tweens et durée de suppression vérifiés.
- Paramètres des trois chronomètres de chapitre et contrat de progression vérifiés.
- Comparaison avec le ZIP initial : aucune modification des layouts, CameraEvents, autres systèmes ou des PNG.

Le moteur de développement enregistré dans AZRU.json est GDevelop 5.7.290 (version initiale 5.6.289). Ces contrôles ne font pas tourner le jeu et ne remplacent donc pas une observation du rendu ou de la physique. La documentation est livrée dès maintenant, sans attendre un retour de recette.

## 4. Référence de recette fonctionnelle

Ces résultats sont ceux attendus dans GDevelop ; aucune observation d'exécution supplémentaire n'est revendiquée.

| Scénario | Comportement attendu |
|---|---|
| Shift avant restauration de la pierre spéciale | Dash indisponible |
| Restauration de la pierre spéciale | Déblocage du vent ; dash disponible |
| Dash gauche/droite, au sol/en l'air | Mouvement rapide, durée 0,32 s, direction conservée |
| Contact ennemi/piège pendant dash | Pas de PV perdu |
| Contact après expiration du dash | Dégâts normaux si aucune autre protection |
| Chute pendant dash | Dégâts, respawn ou défaite selon les PV |
| Dash contre un obstacle solide | Pas de passage volontaire au travers |
| Pause/grimoire pendant dash ou VFX | Temps de jeu figé, reprise cohérente |
| Collecte fragment, page et talisman | Retour visuel bref et fluide ; données inchangées |
| Nouvelle partie | WindUnlocked False ; record chargé |
| Restauration du pont | Portée et surface conservées ; aucun coût |
| Passage du portail | Trois fragments, collision et E |

## 5. Passage au MVP.05

Le binôme peut intégrer le correctif et la documentation sur feat/mvp04-progression, fusionner par Pull Request vers main puis synchroniser les deux postes. Le tag `mvp.04` doit porter sur la version intégrée effective. La documentation et les contrôles peuvent être utilisés immédiatement ; les anomalies d'exécution signalées ultérieurement feront l'objet de correctifs ciblés.

MVP.05 : création effective des chapitres, réutilisation des systèmes, niveaux plus longs, extension des paysages et limites adaptées de caméra. Les ressources sonores et le rendu final de l'interface ne sont pas inclus dans le dernier ajustement MVP.04.
