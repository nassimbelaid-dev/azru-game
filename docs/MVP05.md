# MVP.05 — Vertical Slice : Djurdjura

Date de mise à jour : 25 décembre 2026.

**État :** construction et correctifs de finition intégrés sur la copie de contrôle ; recette GDevelop, fusion sur main et tag `mvp.05` à réaliser par le binôme. Cette étape ne valide pas encore le jeu complet.

## 1. Objectif et périmètre

Djurdjura est le premier chapitre d'AZRU et sa vertical slice : un parcours complet mettant en pratique les systèmes du MVP.04, une direction artistique représentative, une difficulté progressive et une transition vers le chapitre suivant. Le joueur apprend en avançant, puis combine les actions déjà découvertes. Tassili et Citadelle restent à construire lors des MVP.06 et MVP.07.

| Étape | Réalisation |
|---|---|
| 05.01 | Audit du projet et préservation du socle commun. |
| 05.02 | Plan semi-linéaire de 14 000 px, six zones, passage secondaire et progression révisée. |
| 05.03 | Extension des paysages sans étirement horizontal, parallaxe, décorations. |
| 05.04 | Terrain, plateformes et reliefs ; suppression des doubles bandes de sol superposées ; réduction du ravin après le premier checkpoint. |
| 05.05 | Pierre de restauration, déblocage du vent, pont, checkpoints et portail ; correction de l'interaction E avec le pont. |
| 05.06 | Deux rotors de taille et difficulté progressives ; un seul Stone Guardian renforcé, près des ruines. |
| 05.07 | Trois fragments en hauteur, un souvenir optionnel, deux talismans et progression. |
| 05.08 | Tafsut et tutoriel contextuel ; guide réduit, dialogue en haut à droite ; colonnes réservées à la Citadelle, maisons et sanctuaires enrichis de plantes. |
| 05.09 | Affinage des recouvrements visuels, purification, disparition des conseils devenus inutiles, HUD graphique, HUD V2 puis HUD V3 sans encadrés. |
| 05.10 | Suppression de la mesure temporaire du saut (T), tests de non-régression, documentation et recette à effectuer. |

## 2. Level design : six zones contiguës

Repère : X croît vers la droite, Y croît vers le bas, coordonnées en pixels du monde. Limites X=0 à X=14 000. Itri commence à (320, 620). Les limites de zones ci-dessous sont les repères de conception, non six scènes distinctes ni des murs invisibles.

| Zone | Intervalle X | Intention et contenu |
|---|---:|---|
| 1. Éveil d'Itri | 0–1 600 | Village paisible, rencontre de Tafsut (X=650), déplacement et saut, premières variations d'altitude. |
| 2. Forêt ancestrale | 1 600–4 000 | Premier rotor (2 100), ravin de 180 px, plateforme et fragment I (2 900), talisman (3 400). |
| 3. Sanctuaire du vent | 4 000–6 500 | Pierre spéciale (centre utile X≈4 910), déblocage de Shift, checkpoint I (5 740), ravin de 400 px (saut + Dash), plantes et sanctuaires. |
| 4. Pont détruit | 6 500–9 800 | Pont à restaurer ou à franchir par saut + Dash, fragment II au-dessus de deux plateformes de montée, checkpoint II (9 650). |
| 5. Ruines corrompues | 9 800–12 800 | Ravin de 180 px, rotor II, talisman II, voie haute vers le souvenir optionnel, Stone Guardian, étapes de montée vers le fragment III. |
| 6. Portail ancestral | 12 800–14 000 | Retour au calme, portail (13 650), trois fragments vérifiés, bonus temporel et transition vers Tassili. |

### Chemin et choix

```text
Départ → saut → rotor I → fragment I → pierre/vent → CP1 → ravin
   → pont restauré (E) OU pont détruit (saut + Dash)
   → fragment II / CP2 → rotor II → ruines → fragment III → portail
                                         └─ voie haute : souvenir (optionnel)
```

Le pont est recommandé, pas imposé par un verrou artificiel. Le gardien peut être purifié ou esquivé ; le portail exige les trois fragments, pas sa défaite ni le souvenir. L'absence de Flying Spirit, CorruptedOrb et CorruptionWave dans ce premier chapitre est volontaire : les objets et leurs événements communs restent disponibles pour les chapitres suivants. Les colonnes antiques et brisées ne sont pas placées dans Djurdjura afin de préserver l'identité visuelle de la Citadelle.

## 3. Terrain et placements de référence

### Surfaces praticables

Les intervalles sont issus des masques de collision des sprites, et non du rectangle d'image complet. Les modules de même altitude jointifs sont regroupés.

| Sol X (début–fin) | Y de surface |
|---|---:|
| 0–1 400 | 620 |
| 1 400–1 800 | 540 |
| 1 800–2 440 | 600 |
| 2 620–3 130 | 550 |
| 3 130–3 650 | 625 |
| 3 650–4 650 | 575 |
| 4 650–5 300 | 535 |
| 5 300–6 040 | 575 |
| 6 440–6 950 | 575 |
| 9 250–10 600 | 575 |
| 10 780–11 650 | 535 |
| 11 650–12 400 | 605 |
| 12 400–14 000 | 575 |

17 instances de GroundSprite couvrent ces 13 surfaces, sans doublage visible de bandes rocheuses. Le sol ne remplit pas les ravins ; le seuil de chute est Y=1 000. Le pont est distinct du terrain.

Plateformes traversables par le dessous (X début–fin, Y de surface) : 2 750–3 050 à 410 ; 9 250–9 460 à 445 ; 9 435–9 700 à 325 ; 11 390–11 670 à 400 ; 11 790–12 140 à 315 ; 12 480–12 610 à 440 ; 12 660–12 800 à 315.

### Instances de gameplay

| Objet | Position | Paramètre / rôle |
|---|---|---|
| Itri | (320, 620) | Apparition initiale. |
| RestorationStone | origine (4 688 ; 119,33), corps X≈4 836–4 977 | UnlocksWind=True, restauration E. |
| Checkpoint I | (5 740, 575) | Avant le ravin du vent. |
| RestorationBridge | tablier utile X≈6 900–9 300, Y=575 | Détruit : ouverture centrale X≈7 878–8 303 (≈424 px) ; restauré : tablier continu. |
| Checkpoint II | (9 650, 575) | Après le pont et sous les plateformes. |
| CorruptedRotor I | (2 100, 535) | 95 × 95 px ; 90°/s ; 1 PV de dommage. |
| CorruptedRotor II | (11 050, 470) | 115 × 115 px ; 145°/s ; 1 PV de dommage. |
| StoneGuardian | (12 200, 605) | 4 PV ; 110 px/s ; patrouille ±120 px ; 1 PV par contact. |
| MemoryFragment I / II / III | (2 900, 280) ; (9 580, 205) ; (12 740, 195) | Tous élevés, obligatoires ; 100 pts chacun. |
| GrimoirePage | (12 020, 225) | Souvenir Djurdjura optionnel ; 150 pts. |
| HealthTalisman I / II | (3 400, 530) ; (11 690, 515) | +1 PV, consommé uniquement si vie non pleine. |
| Portal | (13 650, 575) | E en collision, au sol, 3 fragments, vie positive. |

Les positions des sprites à origine personnalisée sont distinguées de leur surface ou corps de collision. Les distances des ravins doivent être vérifiées en jeu ; la portée effective ne se déduit pas uniquement de la vitesse du Dash.

## 4. Configuration et règles

- Itri : 5 PV max, vitesse 300 px/s, gravité 1 500 px/s², saut 835 px/s et maintien 0,13 s.
- Attaque F : durée 0,40 s, fenêtre active 0,10–0,30 s, cooldown 0,60 s ; une touche par attaque et par ennemi.
- Protection après dégât normal : 1,20 s. Dash : Shift après restauration de la pierre, vitesse 950 px/s, durée 0,32 s, cooldown 1,20 s ; protection pendant le Dash contre le contact, pas contre la chute.
- Restauration E depuis Idle/Run, proximité nécessaire. La pierre débloque le vent ; le pont ne le débloque pas. Aucun coût en fragments ou en charges. Activation unique ; le pont prend en compte la proximité du tablier et de ses bords.
- Chute : perte de vie, reprise au dernier checkpoint si vie positive. La progression acquise, le temps et le score ne sont pas réinitialisés par le respawn.
- Temps : 300 s (05:00) ; pause et grimoire suspendent le temps de jeu ; expiration = défaite.
- Le portail exige 3 fragments, E et collision ; le temps restant entier est ajouté au score à la transition. L'état Transition et le verrou d'interaction évitent une double récompense.
- Score d'un parcours complet avec les trois fragments, les deux restaurations, le gardien purifié et le souvenir : 300 + 100 + 100 + 150 = **650 points avant bonus de temps**. Les talismans et checkpoints ne rapportent pas de points. Le gardien, le pont restauré et le souvenir restent optionnels.
- Record local : conservé hors HUD, affiché dans Victory et GameOver ; mise à jour lors de la victoire finale uniquement. Une simple fin du Djurdjura ne constitue pas une victoire de la partie complète.

## 5. Décors, caméra, tutoriel et HUD

- Six calques : BG (0,2), BG_Near (0,5), Base natif (1), VFX (1), FG (1,1), UI fixé à l'écran. Caméra bornée entre X=0 et X=14 000 ; remontée verticale plafonnée par CameraRiseLimit=300.
- 3 modules de montagnes, 4 modules de forêt, 1 paysage de village, 9 maisons kabyles, 3 sanctuaires et 51 fougères dont certaines au premier plan. Les ressources sont dupliquées/mises en miroir ; les objets décoratifs n'ajoutent pas de collision.
- Le gardien purifié déclenche PurificationEffect puis disparaît ; score unique. CollectionEffect (Tween), restauration, impact et vent utilisent les VFX existants.
- Tafsut : guide local de 84 px de largeur, portrait animé, 16 messages conditionnés par la zone et les données utiles (collectibles, vent, pont, gardien et portail). Le texte ne bloque ni les commandes ni le chronomètre. Le dialogue est aligné en haut à droite ; en prévisualisation suffisamment étroite (largeur logique inférieure à 1 170), il descend pour éviter la collision avec le HUD.
- HUD V3 : commandes (Échap/G), temps/score, cinq cœurs et trois fragments directement sur le décor, compteur de fragments. Les deux encadrés sont retirés ; textes blancs avec contour noir de 2 px, et panneau de dialogue de Tafsut conservé. Les objets HUD sont globaux, groupés dans le dossier GameplayHUD, sans comportement de gameplay ; les événements de placement/affichage résident dans UI — Session Status.
- Le panneau de mesure de saut activable par T a été retiré du candidat final, sans changer la physique, les obstacles ni les valeurs d'Itri. Utiliser la prévisualisation et le débogueur GDevelop en cas de nouvelle mesure.

## 6. Principes de conception mobilisés

Référence : référentiel des 65 principes de conception du projet (cours 01 à 06). Le tableau indique les applications concrètes, pas des points d'évaluation automatiquement acquis.

| Principe | Application dans Djurdjura |
|---|---|
| P36–P37 — actions et géométrie | Reliefs et plateformes exploitant saut, vent et restauration ; ravin de 400 px ajusté après essai. |
| P38–P39 — caméra et anticipation | Limites de caméra, visibilité des rotors et des ravins, cadrage à contrôler sur les deux PC. |
| P40–P41 — guidage et affordance | Fragments perchés qui invitent à monter, pierre et pont visuellement distincts. |
| P42 — enseignement progressif | Apprendre le saut au village, l'utiliser au ravin, débloquer le vent, combiner avant les ruines. |
| P43–P44 — structure et rythme | Six zones semi-linéaires, alternance village/calme, obstacles, sanctuaire, pont, ruines et sortie. |
| P45 — curiosité et risque | Souvenir sur la voie haute, pont optionnel, talismans. |
| P47–P48 — checkpoints et contexte | Deux reprises stratégiques, conseils Tafsut selon position et état. |
| P50 — tests et ajustements | Ajustements documentés des distances, proportions, danger et HUD ; recette à compléter. |
| P51–P56 — information et lisibilité UI | Cœurs et véritables fragments selon leur état, sablier, score, espaces de jeu dégagés. |
| P60–P61 — feedback visuel dosé | Effet bref de collecte, purification du gardien, effets du vent et restauration. |

## 7. Validation et réutilisation

Contrôles exécutés sur une copie reconstruite à partir du projet de référence MVP.04 et des archives successives MVP.05 jusqu'au HUD V2, du nettoyage final puis du correctif HUD V3 : **69/69 tests statiques réussis** (10 MVP.04, 59 MVP.05), 96 ressources déclarées présentes, 7 scènes, 10 feuilles externes et 6 calques de gameplay. Les trois comportements natifs (plateforme, personnage plateformer, Tween) sont présents. Les groupes d'événements et les différents niveaux de variables sont en place.

```powershell
python -B -m unittest discover -s tests -p "test_mvp*_static.py" -v
```

Ces tests ne simulent pas GDevelop : aucune mesure de temps de partie, aucun franchissement réel ni rendu d'exécution n'est attesté par eux. L'objectif 2 min 30 à 3 min 30 pour une première réussite reste une cible d'équilibrage, non une valeur mesurée. Voir [RECETTE_MVP05.md](../tests/RECETTE_MVP05.md) pour les vérifications sur les deux postes.

Tassili et Citadelle sont encore préparatoires. Le portail de Djurdjura doit bien charger Tassili, mais son parcours, les liens d'événements, son HUD en jeu et la mise en œuvre de son chronomètre de 420 s seront réalisés au MVP.06. Le socle d'initialisation commun prévoit la remise à zéro des fragments locaux au début d'un chapitre, pas celle de la santé, du score, du vent ou des souvenirs globaux. Ne pas présumer que cette initialisation tourne déjà dans le squelette Tassili. Au MVP.07, appliquer la configuration 540 s et construire la Citadelle. Préserver l'ordre des feuilles communes et l'identité artistique/difficulté croissante.

Critères pédagogiques : architecture de sept scènes, trois comportements distincts, événements regroupés, trois portées de variables, six calques, animations joueur/ennemis et écran de résultat interactif prévus/présents dans le socle. Le deuxième niveau jouable, les trois sons minimum, le GDD global et les tests complets du jeu restent à finaliser aux étapes suivantes ; la note finale n'est pas déduite de ces contrôles.

Après recette positive, intégrer la branche `feat/mvp05-level-gameplay` sur main, prévisualiser sur les deux ordinateurs et créer `mvp.05` sur le commit intégré. Ne pas créer le tag sur une branche non fusionnée ni déclarer la recette réussie avant les essais.
