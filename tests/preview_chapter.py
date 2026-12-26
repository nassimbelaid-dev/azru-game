"""Crée une copie de prévisualisation GDevelop hors du dépôt, sans toucher aux sources.

Usage depuis la racine :
  py -B tests/preview_chapter.py tassili --wind on --health 3 --score 750 --memories djurdjura
  py -B tests/preview_chapter.py citadelle --wind on --health 2 --score 1200 --memories djurdjura tassili
  py -B tests/preview_chapter.py tassili --recipe --wind on --health 3 --score 750 --memories djurdjura

Ouvrir le AZRU.json indiqué et prévisualiser la scène choisie directement.
Ne pas entrer dans MainMenu dans cette copie (MainMenu rétablit ScoreStorage=AZRU).
--recipe est réservé au socle SETUP.05, pas aux niveaux en cours de construction.
Python standard uniquement.
"""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = ("djurdjura", "tassili", "citadelle")
FIXTURES = ROOT / "tests" / "setup05_transition_fixtures.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
                     .replace("\n", "\r\n").encode("utf-8"))


def configure_profile(project, *, wind, health, score, memories, storage):
    """Retourne un projet copié ; les définitions/UUID restent inchangés."""
    result = deepcopy(project)
    variables = {v["name"]: v for v in result["variables"]}
    if type(health) is not int or not 1 <= health <= variables["MaxHealth"]["value"]:
        raise ValueError("Health doit être un entier entre 1 et MaxHealth.")
    if type(score) is not int or score < 0:
        raise ValueError("Score doit être un entier positif ou nul.")
    if type(wind) is not bool or not set(memories) <= set(CHAPTERS):
        raise ValueError("Profil de vent ou de souvenirs invalide.")
    if not storage.startswith("AZRU_PREVIEW_"):
        raise ValueError("Utiliser un stockage de record isolé pour la prévisualisation.")
    values = {
        "Health": health, "Score": score, "WindUnlocked": wind,
        "MemoryDjurdjura": "djurdjura" in memories,
        "MemoryTassili": "tassili" in memories,
        "MemoryCitadelle": "citadelle" in memories,
        "RunResult": "InProgress", "BestScore": 0, "ScoreStorage": storage,
    }
    for name, value in values.items():
        variables[name]["value"] = value
    return result


def restore_recipe(scene, recipe):
    """Remet les placements validés SETUP.03/04 sur une copie du socle propre."""
    result = deepcopy(scene)
    name = result["name"]
    instances = result["instances"]
    counts = Counter(i["name"] for i in instances)
    hud = {"HUDHeart": 5, "HUDFragment": 3, "SessionOverlay": 1,
           "HUDTimerIcon": 1, "HUDTimerText": 1, "HUDFragmentCount": 1,
           "HUDScoreText": 1, "HUDPauseIcon": 1, "HUDPauseKey": 1,
           "HUDGrimoireIcon": 1, "HUDGrimoireKey": 1}
    expected = Counter({**hud, "Itri": 1, name + "GroundSprite": 2})
    v = {v["name"]: v for v in result["variables"]}
    ground = sorted((i for i in instances if i["name"] == name + "GroundSprite"), key=lambda i: i["x"])
    spawn = next((i for i in instances if i["name"] == "Itri"), None)
    if (name not in ("Tassili", "Citadelle") or counts != expected or
            v["LevelLeft"]["value"] != 0 or v["LevelRight"]["value"] != 1920 or
            spawn is None or (spawn["x"], spawn["y"]) != (270, 575) or
            [(i["x"], i["width"], i["height"]) for i in ground] != [(0, 960, 320), (960, 960, 320)]):
        raise ValueError(f"{name} n'est plus le squelette SETUP.05 : --recipe refusé.")
    extras = deepcopy(recipe["instances"])
    expected_extras = Counter({"MemoryFragment": 3, "GrimoirePage": 1,
                               "Checkpoint": 1, "HealthTalisman": 1, "Portal": 1})
    if Counter(i["name"] for i in extras) != expected_extras or recipe["level_right"] != 2200:
        raise ValueError("Fichier des placements de recette invalide.")
    ids = [i["persistentUuid"] for i in instances + extras]
    if len(set(ids)) != len(ids):
        raise ValueError("Identifiants d'instances en double dans la recette.")
    memory = next(i for i in extras if i["name"] == "GrimoirePage")
    if not any(x["name"] == "MemoryChapter" and x["value"] == name
               for x in memory["initialVariables"]):
        raise ValueError("Souvenir de recette associé au mauvais chapitre.")
    # Insertion originale : le gameplay précède les instances UI.
    at = next(i for i, inst in enumerate(instances) if inst["layer"] == "UI")
    instances[at:at] = extras
    v["LevelRight"]["value"] = recipe["level_right"]
    return result


def create_preview(game, *, wind, health, score, memories, recipe=False):
    """Copie un projet complet dans un nouveau dossier temporaire du système."""
    initial = load(game / "AZRU.json")
    prepared = {}
    if recipe:
        data = load(FIXTURES)
        boss = load(game / "externalEvents" / "bossevents.json")
        if any(g.get("type") != "BuiltinCommonInstructions::Group" or g["events"]
               for g in boss["events"]):
            raise ValueError("BossEvents n'est plus vide : utiliser le commit de SETUP.05.")
        for chapter in ("tassili", "citadelle"):
            path = Path("layouts") / (chapter + ".json")
            prepared[path] = restore_recipe(load(game / path), data[chapter])
    # Valider le profil avant de créer une copie coûteuse.
    configure_profile(initial, wind=wind, health=health, score=score,
                      memories=memories, storage="AZRU_PREVIEW_validation")
    target = Path(tempfile.mkdtemp(prefix="AZRU-preview-")).resolve()
    # Ne jamais écrire les variantes dans le dépôt, même si TEMP a été reconfiguré.
    if ROOT == target or ROOT in target.parents:
        target.rmdir()
        raise ValueError("Le dossier temporaire doit être extérieur au dépôt.")
    try:
        dest = target / "game"
        shutil.copytree(game, dest, ignore=shutil.ignore_patterns(
            "*.autosave", "*.bak", "__pycache__", ".git"))
        profile = configure_profile(initial, wind=wind, health=health, score=score,
                                    memories=memories, storage="AZRU_PREVIEW_" + target.name)
        write(dest / "AZRU.json", profile)
        for path, scene in prepared.items():
            write(dest / path, scene)
        return dest / "AZRU.json"
    except Exception:
        # Ne supprimer que le nouveau dossier que mkdtemp vient de créer.
        shutil.rmtree(target, ignore_errors=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("chapter", choices=CHAPTERS)
    parser.add_argument("--wind", choices=("on", "off"), default="off")
    parser.add_argument("--health", type=int, default=5)
    parser.add_argument("--score", type=int, default=0)
    parser.add_argument("--memories", nargs="*", choices=CHAPTERS, default=[])
    parser.add_argument("--recipe", action="store_true",
                        help="Replacer les instances de recette dans la copie du socle SETUP.05.")
    args = parser.parse_args()
    try:
        project = create_preview(ROOT / "game", wind=args.wind == "on",
                                 health=args.health, score=args.score,
                                 memories=args.memories, recipe=args.recipe)
    except (OSError, ValueError, KeyError) as err:
        parser.exit(1, f"Prévisualisation non créée : {err}\n")
    print("Projet temporaire :", project)
    print("Scène à prévisualiser directement :", args.chapter.capitalize())
    print("Mode :", "recette de transition" if args.recipe else "profil indépendant")
    print("Ne pas ouvrir MainMenu ni enregistrer de modifications du projet réel.")
    print("Après fermeture de GDevelop, supprimer uniquement ce dossier temporaire :")
    print(project.parent.parent)


if __name__ == "__main__":
    main()
