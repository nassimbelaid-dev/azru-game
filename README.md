# AZRU — La mémoire des pierres

Jeu original de plateforme, réflexion et action-aventure 2D à défilement horizontal, inspiré du patrimoine culturel algérien et amazigh. Itri, gardien ancestral, doit restaurer la mémoire des pierres à travers le Djurdjura, le Tassili et la Citadelle.

## Démarrage

- GDevelop Desktop **5.7.290** (même version pour les deux membres).
- Git et accès au dépôt GitHub privé `azru-game`.

```powershell
git clone https://github.com/nassimbelaid-dev/azru-game.git
cd azru-game
```

Si le dépôt est déjà cloné, fermer GDevelop, se placer sur `main` avec `git switch main`, puis effectuer `git pull`.

1. Ouvrir `game/AZRU.json` dans GDevelop Desktop.
2. Sélectionner une scène et cliquer sur **Preview**.
3. Sauvegarder les modifications et fermer GDevelop avant toute opération Git qui change les fichiers du projet.

La résolution logique est de 1280 × 720 (16:9), le moteur utilise le mode de sauvegarde multifichier et les ressources sont conservées localement dans `game/assets/`.


## État du projet

- MVP.01 — Initialisation et architecture technique : terminé.
- MVP.02 — Préparation des ressources graphiques : terminé.
- MVP.03 — Fondations techniques et personnage : terminé.
- MVP.04 — Mécaniques et systèmes communs : terminé (tag `mvp.04`).
- MVP.05 — Vertical Slice du Djurdjura : parcours de 14 000 px, mécaniques, décorations, tutoriel et HUD V3 sans encadrés intégré ; 69 contrôles statiques réussis. Recette sur les deux postes, fusion et tag `mvp.05` à réaliser.
- MVP.06 — Construction du Tassili : prochaine étape après validation du Djurdjura.
- MVP.07 à MVP.10 — Citadelle et boss, interface/navigation/narration, audio/ambiance/feedback, puis validation globale.

Version enregistrée dans le projet : GDevelop Desktop 5.7.290 (version initiale : 5.6.289). Utiliser la même version sur les deux postes.

## Commandes de jeu

- Flèches gauche/droite : déplacement ; Espace : saut ; F : attaque.
- E : restauration et interaction ; Shift : dash après déblocage du vent.
- Échap : pause/reprise ; G : grimoire ; Entrée : navigation depuis les menus et écrans de résultat.

## Contrôles statiques

En option, à la racine du dépôt, avec Python 3 (sans dépendance externe) :

```powershell
python -B -m unittest discover -s tests -p "test_mvp*_static.py" -v
```

La recette de référence est détaillée dans [tests/RECETTE_MVP05.md](tests/RECETTE_MVP05.md). Les contrôles statiques vérifient les fichiers et les contrats JSON, pas la physique ni le rendu à l’exécution.

## Documentation

- [Architecture technique](docs/ARCHITECTURE.md)
- [Guide de contribution](docs/CONTRIBUTING.md)
- [Feuille de route](docs/ROADMAP.md)
- [MVP.04 — Mécaniques, ajustements et validation](docs/MVP04.md)
- [MVP.05 — Level design et configuration du Djurdjura](docs/MVP05.md)
- [MVP.05 — Recette fonctionnelle sur les deux postes](tests/RECETTE_MVP05.md)

Projet universitaire en binôme — module Conception de jeux vidéo, Génie Logiciel. Les ressources intégrées doivent être originales, générées par IA ou accompagnées d'une licence compatible.
