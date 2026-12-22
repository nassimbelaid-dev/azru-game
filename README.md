# AZRU — La mémoire des pierres

Jeu original de plateforme, réflexion et action-aventure 2D à défilement horizontal, inspiré du patrimoine culturel algérien et amazigh. Itri, gardien ancestral, doit restaurer la mémoire des pierres à travers le Djurdjura, le Tassili et la Citadelle.

## Démarrage

- GDevelop Desktop **5.6.289** (même version pour les deux membres).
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

MVP.01 — socle technique : sept scènes, six calques dans chacun des trois chapitres, ressources portables, variables Score et BestScore, workflow Git collaboratif testé. Le gameplay, les transitions, les sauvegardes de progression et le contenu des niveaux restent à implémenter.

## Documentation

- [Architecture technique](docs/ARCHITECTURE.md)
- [Guide de contribution](docs/CONTRIBUTING.md)
- [Feuille de route](docs/ROADMAP.md)

Projet universitaire en binôme — module Conception de jeux vidéo, Génie Logiciel. Les ressources intégrées doivent être originales, générées par IA ou accompagnées d'une licence compatible.
