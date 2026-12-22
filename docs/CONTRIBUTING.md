# Contribution au projet AZRU

## 1. Workflow

`main` contient l'état stable. Développer chaque tâche sur une branche dédiée et fusionner après une revue croisée. MVP.01 a utilisé une branche d'intégration temporaire ; après sa fusion, les tâches partent de main.

Avant de changer de branche ou de récupérer des modifications, sauvegarder et fermer GDevelop. Vérifier l'état des fichiers.

```powershell
git switch main
git pull --ff-only
git status
git switch -c feat/player-movement
git branch --show-current
```

Développer et prévisualiser dans GDevelop, sauvegarder, fermer l'éditeur, puis :

```powershell
git branch --show-current
git status --short
git diff
# Ajouter explicitement les fichiers sources et ressources concernés.
git add -- game/layouts/djurdjura.json
git diff --cached --name-status
git commit -m "feat(player): ajouter les deplacements"
git push -u origin feat/player-movement
```

Adapter le chemin et le message à la tâche réelle. Ne pas commiter si la branche active n'est pas celle attendue. Ouvrir une Pull Request vers main, faire relire par l'autre membre, vérifier les fichiers modifiés et prévisualiser le projet si nécessaire. Utiliser un merge commit pour conserver les contributions ; supprimer la branche distante après fusion. Puis les deux membres retournent sur main et récupèrent la version stable.

```powershell
git switch main
git pull --ff-only
```

## 2. Conventions Git

Branches : feat/, fix/, chore/, docs/, refactor/, assets/. Noms descriptifs en kebab-case (ex. feat/djurdjura-level).

Commits : `type(scope): description`, en français, une intention par commit.

- chore(project): configurer le projet
- feat(player): ajouter le saut
- fix(camera): corriger le suivi
- assets(itri): integrer les animations
- docs(architecture): actualiser le socle technique

Configuration locale commune : `git config --local pull.ff only`. Pas de push forcé sur les branches partagées, ni de développement direct sur main.

## 3. Répartition et conflits

| Élément | Règle |
|---|---|
| Scènes distinctes | Travail parallèle autorisé (testé) |
| Même scène et même feuille d'événements | Un responsable à la fois |
| External Events distincts | Parallélisme à valider |
| AZRU.json, objets/variables globales, catalogue de ressources | Coordination obligatoire |
| Même fichier binaire | Un responsable à la fois |
| Documents distincts | Travail parallèle autorisé |

Signaler à l'autre membre toute tâche qui touche le fichier principal ou les définitions globales. Synchroniser avant de changer de responsabilité.

En cas de divergence : ne pas forcer le push. Fermer GDevelop, utiliser git fetch et git status, identifier les commits locaux/distants, puis décider ensemble de la fusion ou de la réapplication des modifications. Si la version distante est la référence et qu'il faut réaligner une branche locale, sauvegarder d'abord les commits locaux sur une branche de secours. Ne jamais résoudre un conflit JSON automatiquement sans comprendre les données concernées. Vérifier le projet dans GDevelop après chaque fusion.

## 4. Médias et fichiers temporaires

Importer uniquement depuis game/assets, avec un nom stable et une licence compatible. Ne jamais ignorer les JSON sources ou médias nécessaires au jeu ; ignorer les sauvegardes automatiques, exports, builds et fichiers propres à la machine.

Git LFS n'est pas retenu pour l'initialisation. Avant l'import massif, inventorier la taille des fichiers. Les fichiers dépassant 50 Mio nécessitent une attention particulière et GitHub bloque les fichiers dépassant 100 Mio dans Git classique. Si des médias dépassent la limite ou si les binaires deviennent trop volumineux, évaluer Git LFS avant de les commiter.

## 5. Revue minimale avant fusion

- [ ] Branche et Pull Request correctement ciblées.
- [ ] Modifications limitées à la tâche annoncée.
- [ ] Fichiers et ressources nécessaires versionnés, chemins portables.
- [ ] Projet ouvert et prévisualisé sans erreur.
- [ ] Comportement concerné testé (lorsqu'il est implémenté).
- [ ] Revue par l'autre membre.

Le dossier tests/ accueillera les scénarios et résultats de vérifications manuelles, puis d'éventuels tests supplémentaires justifiés par le projet.
