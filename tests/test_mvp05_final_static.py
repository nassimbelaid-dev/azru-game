"""MVP.05.10 — contrats d'intégration du Djurdjura avant la recette.
Vérifie les données et l'ordre d'exécution, pas la physique ni le rendu GDevelop.
"""
import json
import unittest

from test_mvp05_terrain_static import GAME, read
from test_mvp05_tutorial_static import group, has, walk


class TestMVP0510Final(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scene = read("layouts/djurdjura.json")
        cls.progression = read("externalEvents/progressionevents.json")

    def test_01_development_probe_removed(self):
        data = json.dumps(self.scene, ensure_ascii=False)
        self.assertNotIn("TerrainProbe", data)
        self.assertNotIn("Terrain — Temporary Jump Measurement", data)
        self.assertEqual(sum(i["name"] == "TafsutGuide" for i in self.scene["instances"]), 1)

    def test_02_sequence_of_common_and_local_events(self):
        names = [e.get("name", e.get("target")) for e in self.scene["events"]]
        # A local bridge group must surround PowerEvents; the UI is updated
        # after damage, collectibles, powers and progression.
        expected = [
            "Environment — Initialize Decorations", "GameSessionEvents", "ScoreEvents",
            "CombatEvents", "EnemyEvents", "HazardEvents", "PlayerEvents",
            "CollectibleEvents", "Bridge — Capture Inactive Geometry",
            "Power — Bridge Restoration", "PowerEvents",
            "Bridge — Align Restored Geometry", "ProgressionEvents",
            "Terrain — Horizontal Bounds", "CameraEvents", "UI — Session Status",
            "Tutorial — Contextual messages", "Tutorial — Display",
        ]
        self.assertEqual([n for n in names if n in expected], expected)
        self.assertEqual(len(set(names)), len(names))

    def test_03_transition_records_time_bonus_once_without_resetting_globals(self):
        root = group(self.progression, "Progression — Chapter Transition")["events"][0]
        self.assertTrue(has(root, "conditions", "StringVariable", ["GameState", "=", '"Playing"']))
        self.assertTrue(has(root, "conditions", "NumberVariable", ["Health", ">", "0"]))
        self.assertTrue(has(root, "conditions", "NumberVariable", ["FragmentsCollected", ">=", "FragmentsRequired"]))
        self.assertTrue(has(root, "conditions", "KeyFromTextJustPressed", ["", '"e"']))
        self.assertTrue(has(root, "conditions", "BooleanVariable", ["InteractionConsumed", "False", ""]))
        self.assertTrue(has(root, "conditions", "CollisionNP", ["Portal", "Itri", "", "", "no"]))
        self.assertEqual(root["actions"][1]["parameters"], ["GameState", "=", '"Transition"'])
        self.assertEqual(root["actions"][2]["parameters"], ["Score", "+", "floor(max(0, TimeRemaining))"])
        actions = [a for e in walk([root]) for a in e.get("actions", [])]
        self.assertEqual(sum(a["parameters"][:2] == ["Score", "+"] for a in actions), 1)
        self.assertTrue(any(a["type"]["value"] == "Scene" and a["parameters"] == ["", "NextScene", "no"] for a in actions))
        self.assertFalse(any(a["parameters"] and a["parameters"][0] in {"Health", "WindUnlocked", "MemoryDjurdjura", "BestScore", "FragmentsCollected"} for a in actions))
        v = {v["name"]: v["value"] for v in self.scene["variables"]}
        self.assertEqual((v["NextScene"], v["FragmentsRequired"], v["TimeLimit"]), ("Tassili", 3, 300))
        self.assertTrue((GAME / "layouts/tassili.json").is_file())

    def test_04_reward_values_and_optional_memory(self):
        def score_actions(file):
            return [a["parameters"] for e in walk(read("externalEvents/" + file)["events"])
                    for a in e.get("actions", []) if a["type"]["value"] == "SetNumberVariable"
                    and a["parameters"][:2] == ["Score", "+"]]
        objs = {o["name"]: o for o in self.project["objects"]}
        self.assertEqual(next(v["value"] for v in objs["MemoryFragment"]["variables"] if v["name"] == "ScoreValue"), 100)
        self.assertEqual(score_actions("powerevents.json"), [["Score", "+", "50"]])
        bridge = group(self.scene, "Power — Bridge Restoration")
        bridge_score = [a["parameters"] for e in walk([bridge])
                        for a in e.get("actions", [])
                        if a["type"]["value"] == "SetNumberVariable"
                        and a["parameters"][:2] == ["Score", "+"]]
        self.assertEqual(bridge_score, [["Score", "+", "50"]])
        self.assertEqual(score_actions("enemyevents.json"), [["Score", "+", "100"]])
        self.assertEqual(score_actions("collectibleevents.json").count(["Score", "+", "150"]), 3)
        transition = group(self.progression, "Progression — Chapter Transition")
        self.assertNotIn("MemoryDjurdjura", json.dumps(transition))
        self.assertEqual(sum(i["name"] == "MemoryFragment" for i in self.scene["instances"]), 3)

    def test_05_native_events_and_registered_ui(self):
        for events in [self.scene["events"]] + [read("externalEvents/" + f.name)["events"] for f in (GAME / "externalEvents").glob("*.json")]:
            self.assertFalse(any("javascript" in e["type"].lower() for e in walk(events)))
        # Record remains a global value and is shown by both result scenes;
        # removing the in-game label must not remove the retained record.
        self.assertIn("BestScore", [v["name"] for v in self.project["variables"]])
        for name in ("victory", "gameover"):
            scene = read("layouts/" + name + ".json")
            self.assertTrue(any(e.get("target") == "ScoreEvents" for e in scene["events"]))
            self.assertIn("ToString(BestScore)", json.dumps(scene))


if __name__ == "__main__":
    unittest.main()
