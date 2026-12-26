# Recette finale — MVP.06-07-SETUP

GDevelop Desktop 5.7.290 sur les deux postes. À réaliser après application du ZIP SETUP.05, puis vérifier la version intégrée sur main. Ne pas cocher un cas non exécuté. Les validations SETUP.02/03/04 ont été annoncées par le binôme ; cette recette vérifie le socle nettoyé avant la séparation et ne remplace pas les tests moteur.

## Préparation

Fermer GDevelop avant le remplacement. Exécuter à la racine :

```powershell
git branch --show-current
git status --short
py -B -m unittest discover -s tests -v
```

Attendu : 106 tests réussis. Le vrai game/AZRU.json n'a pas changé à SETUP.05 ; main démarre dans MainMenu. Ouvrir et prévisualiser les scènes directement pour les contrôles sans profil. Pour les scénarios temporaires, utiliser la procédure détaillée dans [MVP06-07-SETUP.md](../docs/MVP06-07-SETUP.md).

| ID | Essai | Attendu | A | B |
|---|---|---|---|---|
| S01 | Ouvrir le projet réel, inspecter Tassili/Citadelle | 20 instances chacune : 1 Itri, 2 sols, 17 UI. Aucune instance de recette (fragment, page, talisman, checkpoint, portail). Ressources chargées, BossEvents présent seulement dans Citadelle. | — | — |
| S02 | Prévisualiser Tassili directement | Spawn stable, déplacement/saut/attaque, HUD 07:00, score 0, 5 PV, 0/3. Vent verrouillé ; aucun Tafsut. Pause et grimoire fonctionnels. | — | — |
| S03 | Prévisualiser Citadelle directement | Même socle, HUD 09:00, 0/3, aucun boss ni dialogue placé. BossPurified=false, TafsutFinalShown=false, PortalAccessGranted=false. | — | — |
| S04 | Déplacement jusqu'aux bords des deux squelettes | Limites X=0–1920 ; pas de marge de chute de recette à droite. Le terrain, les limites et les positions de départ restent à ajuster pendant les futurs MVP. | — | — |
| S05 | Profil Tassili (commande ci-dessous), aperçu direct | 3 PV, score 750, vent acquis, souvenir Djurdjura seulement. Dash fonctionne ; chronomètre et fragments repartent à 420 et 0. | — | — |
| S06 | Profil Citadelle (commande ci-dessous), aperçu direct | 2 PV, score 1200, vent acquis, souvenirs Djurdjura et Tassili seulement, 540 s et 0/3. Aucun besoin de terminer Tassili. | — | — |
| S07 | Recette isolée : prévisualiser Tassili, collecter 2 fragments et tenter E sur portail, revenir chercher le 3e | Portail fermé à 2/3, ouvert à 3/3 ; 100 pts par fragment, page Tassili optionnelle +150 une fois. Aucun changement de données globales forcé. | — | — |
| S08 | Même recette : passer portail après 3 fragments | Arrivée Citadelle avec santé, score + bonus temporel, WindUnlocked, souvenirs conservés ; 0/3, 540 s et checkpoint au spawn. La page Citadelle complète le grimoire. | — | — |
| S09 | Même recette : collecter 3 fragments Citadelle, E devant portail | Portail reste fermé et Victory impossible. Aucun événement boss simulé, BossPurified et TafsutFinalShown restent false. | — | — |
| S10 | Recette isolée : checkpoint puis chute au-delà de X=1920 ; tester aussi pause/grimoire | Perte d'un PV et retour au checkpoint ; score, fragments, vent, souvenirs et temps non réinitialisés. Retour normal après pause/grimoire. | — | — |
| S11 | Projet réel : MainMenu → Prologue → Djurdjura ; rejouer recette de référence | Nouvelle partie à 5 PV, score 0, vent et souvenirs initialisés. Vérifier pont, gardien, rotors, checkpoints, HUD V3 et passage du portail vers Tassili ; aucun nouveau verrou de vent. | — | — |
| S12 | Supprimer les copies temporaires après fermeture de GDevelop ; vérifier état Git | Aucune fixture importée dans le vrai jeu, aucun profil actif, aucun fichier temporaire à commiter. Après fusion, même commit et mêmes 106 tests sur les deux postes avant création des branches. | — | — |

### Profils et recette

```powershell
py -B tests/preview_chapter.py tassili --wind on --health 3 --score 750 --memories djurdjura
py -B tests/preview_chapter.py citadelle --wind on --health 2 --score 1200 --memories djurdjura tassili
py -B tests/preview_chapter.py tassili --recipe --wind on --health 3 --score 750 --memories djurdjura
```

Ouvrir à chaque fois le chemin temporaire affiché, sélectionner la scène demandée et lancer directement son aperçu. Ne pas entrer dans MainMenu de la copie : le stockage du record serait rétabli à AZRU. Ne pas enregistrer de variante dans le dépôt. Pour le test de transfert complet depuis Djurdjura jusqu'à Citadelle, utiliser la même commande avec djurdjura --recipe (sans profil de progression) puis suivre le parcours normal ou lancer directement le jeu réel jusqu'au Tassili nettoyé (pas de portail placé après nettoyage). Noter juste avant la transition la santé, le score, le temps entier restant et les souvenirs, car le talisman de recette peut modifier la santé au passage. Le bonus est calculé à partir de la valeur réelle du chronomètre au moment de la transition.

Pour S11, utiliser les 26 scénarios historiques de [RECETTE_MVP05.md](RECETTE_MVP05.md), mais suivre les instructions de ce document pour la préparation (106 tests, archive SETUP.05, Tassili possède désormais le HUD et le sol de départ). Les contraintes du premier chapitre demeurent identiques.

### Clôture (à renseigner par le binôme)

- Date et version GDevelop sur les deux postes :
- Révision de la branche commune testée :
- Scénarios KO / anomalies :
- Validation commune :
- Commit de main après fusion :
- Hash du tag mvp.06-07-setup :
- Hash initial de feat/mvp06-tassili :
- Hash initial de feat/mvp07-citadelle :

Les trois derniers hashes doivent être identiques (le tag est résolu vers le commit).
