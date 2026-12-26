"""Vérifie le périmètre Git d'un chapitre avant commit ou Pull Request.

Usage : py -B tests/check_chapter_scope.py tassili
        py -B tests/check_chapter_scope.py citadelle --base mvp.06-07-setup
Le commit de base doit être ancêtre de HEAD. Aucune modification de fichier,
aucun checkout et aucun reset ne sont effectués par cet outil.
"""
import argparse
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = "mvp.06-07-setup"


def allowed(path, chapter):
    """Un chemin relatif Git, avec /, ne peut appartenir qu'à un chapitre."""
    if chapter == "tassili":
        exact = {"game/layouts/tassili.json", "docs/MVP06.md", "tests/RECETTE_MVP06.md"}
        prefix = "tests/test_mvp06_tassili"
    elif chapter == "citadelle":
        exact = {"game/layouts/citadelle.json", "game/externalEvents/bossevents.json",
                 "docs/MVP07.md", "tests/RECETTE_MVP07.md"}
        prefix = "tests/test_mvp07_citadelle"
    else:
        raise ValueError("Chapitre inconnu")
    if path in exact:
        return True
    return (path.startswith(prefix) and path.endswith(".py") and
            "/" not in path[len("tests/"):])


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args],
                          check=True, stdout=subprocess.PIPE).stdout


def paths(*args):
    return {os.fsdecode(p) for p in git(*args).split(b"\0") if p}


def changed_files(base):
    # Résoudre le commit avant de le passer aux commandes de comparaison.
    commit = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").decode().strip()
    git("merge-base", "--is-ancestor", commit, "HEAD")
    options = ("--name-only", "--no-renames", "-z")
    # Distinguer les commits, l'index et le worktree pour ne pas masquer
    # une modification staged qui serait annulée seulement dans le worktree.
    return (paths("diff", *options, commit, "HEAD", "--") |
            paths("diff", "--cached", *options, "--") |
            paths("diff", *options, "--") |
            paths("ls-files", "--others", "--exclude-standard", "-z"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter", choices=("tassili", "citadelle"))
    parser.add_argument("--base", default=BASE,
                        help="Tag du socle ou commit coordonné déjà intégré à la branche")
    args = parser.parse_args()
    try:
        changes = sorted(changed_files(args.base))
    except (OSError, subprocess.CalledProcessError):
        parser.exit(2, "Impossible de vérifier Git : vérifier le tag et l'ascendance du commit de base.\n")
    forbidden = [p for p in changes if not allowed(p, args.chapter)]
    for p in changes:
        print(("HORS PERIMETRE" if p in forbidden else "OK") + " : " + p)
    if forbidden:
        parser.exit(1, "Périmètre non respecté : inspecter les fichiers avant tout commit/PR.\n")
    print(f"Périmètre {args.chapter} respecté : {len(changes)} chemin(s).")


if __name__ == "__main__":
    main()
