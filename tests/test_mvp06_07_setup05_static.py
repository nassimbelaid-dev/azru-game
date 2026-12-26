"""Contrats de stabilisation et outils de test isolés SETUP.05.

Les tests portent sur les données et les événements natifs, pas sur le moteur.
Aucun test n'impose les placements futurs de Tassili ou de Citadelle.
"""
from copy import deepcopy
from collections import Counter
import unittest

from test_mvp05_terrain_static import read
from test_mvp05_tutorial_static import group, has, walk
from preview_chapter import configure_profile, restore_recipe, load, FIXTURES
from check_chapter_scope import allowed


def values(data):
    return {v["name"]: v["value"] for v in data["variables"]}


def actions(event):
    return [a for e in walk([event]) for a in e.get("actions", [])]


def writes(event, keys):
    return [a for a in actions(event) if a.get("parameters", [None])[0] in keys]


class TestMVP0607Setup05(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scenes = {n: read(f"layouts/{n}.json") for n in ("djurdjura", "tassili", "citadelle")}
        cls.score = read("externalEvents/scoreevents.json")
        cls.session = read("externalEvents/gamesessionevents.json")
        cls.progression = read("externalEvents/progressionevents.json")
        cls.player = read("externalEvents/playerevents.json")
        cls.globals = set(values(cls.project))

    def test_01_production_global_defaults_preserved(self):
        self.assertEqual(values(self.project), {
            "Score": 0, "BestScore": 0, "Health": 5, "MaxHealth": 5,
            "WindUnlocked": False, "MemoryDjurdjura": False, "MemoryTassili": False,
            "MemoryCitadelle": False, "RunResult": "InProgress", "ScoreStorage": "AZRU",
        })
        self.assertEqual(self.project["firstLayout"], "")
        self.assertEqual(self.project["layouts"][0]["referenceTo"], "/layouts/mainmenu")

    def test_02_new_run_reset_is_guarded_by_prologue(self):
        reset = group(self.score, "Score — New Run Initialization")
        events = reset["events"]
        self.assertEqual(len(events), 2)
        menu, new_run = events
        for e, name in ((menu, "MainMenu"), (new_run, "Prologue")):
            self.assertTrue(has(e, "conditions", "SceneJustBegins", [""]))
            self.assertTrue(has(e, "conditions", "BuiltinCommonInstructions::CompareStrings",
                                ["CurrentSceneName()", "=", '"' + name + '"']))
        self.assertEqual([a["parameters"] for a in menu["actions"]],
                         [["ScoreStorage", "=", '"AZRU"']])
        self.assertEqual({a["parameters"][0] for a in new_run["actions"]},
                         {"Score", "Health", "WindUnlocked", "MemoryDjurdjura",
                          "MemoryTassili", "MemoryCitadelle", "RunResult"})
        for name in ("WindUnlocked", "MemoryDjurdjura", "MemoryTassili", "MemoryCitadelle"):
            self.assertTrue(has(new_run, "actions", "SetBooleanVariable", [name, "False", ""]))
        self.assertTrue(has(new_run, "actions", "SetNumberVariable", ["Health", "=", "MaxHealth"]))
        self.assertTrue(has(new_run, "actions", "SetNumberVariable", ["Score", "=", "0"]))
        self.assertTrue(has(new_run, "actions", "SetStringVariable", ["RunResult", "=", '"InProgress"']))
        prologue = read("layouts/prologue.json")
        self.assertTrue(any(e.get("target") == "ScoreEvents" for e in prologue["events"]))

    def test_03_entry_restarts_local_state_without_resetting_globals(self):
        entry = group(self.session, "Game Session — Chapter Initialization")["events"][0]
        self.assertTrue(has(entry, "conditions", "SceneJustBegins", [""]))
        self.assertEqual(writes(entry, self.globals), [])
        for name, expression in (("FragmentsCollected", "0"), ("CheckpointX", "Itri.X()"),
                                 ("CheckpointY", "Itri.Y()"), ("TimeRemaining", "max(0, TimeLimit)"),
                                 ("DamageRequest", "0"), ("HealRequest", "0")):
            self.assertTrue(has(entry, "actions", "SetNumberVariable", [name, "=", expression]))
        for name in ("FallRequested", "RespawnRequested", "InteractionConsumed"):
            self.assertTrue(has(entry, "actions", "SetBooleanVariable", [name, "False", ""]))
        self.assertTrue(has(entry, "actions", "ResetTimer", ["", '"chapter_timer"']))
        self.assertTrue(has(entry, "actions", "ChangeTimeScale", ["", "1"]))
        self.assertTrue(has(entry, "actions", "SetStringVariable", ["GameState", "=", '"Playing"']))

    def test_04_chapter_destinations_and_gate_contract(self):
        for chapter, time, target, access in (
            ("djurdjura", 300, "Tassili", True),
            ("tassili", 420, "Citadelle", True),
            ("citadelle", 540, "Victory", False),
        ):
            scene = self.scenes[chapter]
            v = values(scene)
            self.assertEqual((v["TimeLimit"], v["TimeRemaining"]), (time, time))
            self.assertEqual((v["FragmentsRequired"], v["FragmentsCollected"]), (3, 0))
            self.assertEqual(v["NextScene"], target)
            self.assertIs(v["PortalAccessGranted"], access)

    def test_05_transition_only_adds_time_bonus_and_sets_final_result(self):
        transition = group(self.progression, "Progression — Chapter Transition")
        global_actions = writes(transition, self.globals)
        self.assertEqual([a["parameters"] for a in global_actions],
                         [["Score", "+", "floor(max(0, TimeRemaining))"],
                          ["RunResult", "=", '"Victory"']])
        victory_events = [e for e in walk([transition])
                          if has(e, "actions", "SetStringVariable", ["RunResult", "=", '"Victory"'])]
        self.assertEqual(len(victory_events), 1)
        self.assertTrue(has(victory_events[0], "conditions", "StringVariable",
                            ["NextScene", "=", '"Victory"']))
        self.assertTrue(any(has(e, "actions", "Scene", ["", "NextScene", "no"])
                            for e in walk([transition])))

    def test_06_checkpoint_respawn_does_not_restart_chapter_or_run(self):
        checkpoint = group(self.progression, "Progression — Checkpoints")
        respawn = group(self.player, "Player — Respawn")
        preserved = self.globals | {"TimeRemaining", "FragmentsCollected", "PortalAccessGranted",
                                    "BossPurified", "TafsutFinalShown"}
        self.assertEqual(writes(checkpoint, preserved), [])
        self.assertEqual(writes(respawn, preserved), [])
        self.assertFalse(any(a["type"]["value"] == "Scene" for a in actions(respawn)))
        self.assertTrue(any(has(e, "actions", "SetXY", ["Itri", "=", "CheckpointX", "=", "CheckpointY"])
                            for e in walk([respawn])))

    def test_07_preview_profile_isolated_and_typed(self):
        before = deepcopy(self.project)
        profile = configure_profile(self.project, wind=True, health=3, score=750,
                                    memories=["djurdjura", "tassili"], storage="AZRU_PREVIEW_test")
        self.assertEqual(self.project, before)
        self.assertEqual({k: v for k, v in profile.items() if k != "variables"},
                         {k: v for k, v in before.items() if k != "variables"})
        self.assertEqual([v["persistentUuid"] for v in profile["variables"]],
                         [v["persistentUuid"] for v in before["variables"]])
        v = values(profile)
        self.assertEqual((v["Health"], v["MaxHealth"], v["Score"]), (3, 5, 750))
        self.assertIs(v["WindUnlocked"], True)
        self.assertIs(v["MemoryDjurdjura"], True)
        self.assertIs(v["MemoryTassili"], True)
        self.assertIs(v["MemoryCitadelle"], False)
        self.assertEqual(v["ScoreStorage"], "AZRU_PREVIEW_test")
        self.assertEqual(v["RunResult"], "InProgress")

    def test_08_preview_profile_invalid_values_rejected(self):
        good = dict(wind=False, health=5, score=0, memories=[], storage="AZRU_PREVIEW_test")
        for invalid in ({"health": 0}, {"health": 6}, {"score": -1}, {"wind": "on"},
                        {"memories": ["invalid"]}, {"storage": "AZRU"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                configure_profile(self.project, **{**good, **invalid})

    def test_09_recipe_fixtures_are_complete_and_independent(self):
        fixtures = load(FIXTURES)
        self.assertEqual(set(fixtures), {"tassili", "citadelle"})
        ids = []
        for key, data in fixtures.items():
            self.assertEqual(data["level_right"], 2200)
            self.assertEqual(Counter(i["name"] for i in data["instances"]),
                             {"MemoryFragment": 3, "GrimoirePage": 1, "Checkpoint": 1,
                              "HealthTalisman": 1, "Portal": 1})
            ids.extend(i["persistentUuid"] for i in data["instances"])
            page = next(i for i in data["instances"] if i["name"] == "GrimoirePage")
            memory = next(v for v in page["initialVariables"] if v["name"] == "MemoryChapter")
            self.assertEqual(memory["value"], key.capitalize())
        self.assertEqual(len(ids), len(set(ids)))

    def test_10_recipe_refuses_modified_scaffolds(self):
        # No assumptions on future placements: deliberately corrupt a copy.
        scene = deepcopy(self.scenes["tassili"])
        next(v for v in scene["variables"] if v["name"] == "LevelRight")["value"] = 9000
        saved = deepcopy(scene)
        with self.assertRaises(ValueError):
            restore_recipe(scene, load(FIXTURES)["tassili"])
        self.assertEqual(scene, saved)

    def test_11_git_scopes_disjoint_and_shared_paths_denied(self):
        a = ("game/layouts/tassili.json", "docs/MVP06.md",
             "tests/RECETTE_MVP06.md", "tests/test_mvp06_tassili_static.py")
        b = ("game/layouts/citadelle.json", "game/externalEvents/bossevents.json",
             "docs/MVP07.md", "tests/RECETTE_MVP07.md", "tests/test_mvp07_citadelle_static.py")
        for path in a:
            self.assertTrue(allowed(path, "tassili"))
            self.assertFalse(allowed(path, "citadelle"))
        for path in b:
            self.assertTrue(allowed(path, "citadelle"))
            self.assertFalse(allowed(path, "tassili"))
        for path in ("game/AZRU.json", "game/layouts/djurdjura.json",
                     "game/externalEvents/powerevents.json", "game/assets/new.png",
                     "docs/MVP06-07-SETUP.md", "docs/ARCHITECTURE.md",
                     "tests/test_mvp06_07_setup05_static.py", "tests/preview_chapter.py",
                     "tests/setup05_transition_fixtures.json", "tests/check_chapter_scope.py",
                     "tests/test_mvp06_tassili/subfile.py"):
            self.assertFalse(allowed(path, "tassili"), path)
            self.assertFalse(allowed(path, "citadelle"), path)


if __name__ == "__main__":
    unittest.main()
