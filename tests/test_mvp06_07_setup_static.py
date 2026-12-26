"""MVP.06-07-SETUP.02 : contrats statiques des systèmes communs.

Exécution : python -B -m unittest discover -s tests -v
Ces tests inspectent les événements natifs ; ils ne simulent pas GDevelop.
"""
import json
import re
import unittest

from test_mvp05_terrain_static import read
from test_mvp05_tutorial_static import group, has, walk


COMMON = (
    "GameSessionEvents", "ScoreEvents", "CombatEvents", "EnemyEvents",
    "HazardEvents", "PlayerEvents", "CollectibleEvents", "PowerEvents",
    "ProgressionEvents", "CameraEvents",
)


def variable(scene, name):
    return next(v for v in scene["variables"] if v["name"] == name)


def evaluate_portal_condition(condition, fragments, granted, state):
    """Modèle des seules conditions natives du groupe d'affichage du portail."""
    kind = condition["type"]["value"]
    params = condition["parameters"]
    if kind == "StringVariable" and params == ["GameState", "=", '"Playing"']:
        return state == "Playing"
    if kind == "NumberVariable" and params[0] == "FragmentsCollected" and params[2] == "FragmentsRequired":
        if params[1] == "<":
            return fragments < 3
        if params[1] == ">=":
            return fragments >= 3
    if kind == "BooleanVariable" and params[0] == "PortalAccessGranted" and params[2] == "":
        if params[1] in ("True", "False"):
            return granted == (params[1] == "True")
    raise AssertionError(f"Condition inattendue : {condition}")


class TestMVP0607Setup02(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scenes = {n: read(f"layouts/{n}.json") for n in ("djurdjura", "tassili", "citadelle")}
        cls.common = {n: read(f"externalEvents/{n.lower()}.json") for n in COMMON}
        cls.dj = cls.scenes["djurdjura"]
        cls.progression = cls.common["ProgressionEvents"]

    def test_01_no_djurdjura_local_object_or_global_terrain_dependency(self):
        local_names = {o["name"] for o in self.dj["objects"]}
        terrain_names = {"Ground", "GroundSprite", "JumpThroughPlatform"}
        for name, sheet in self.common.items():
            data = json.dumps(sheet["events"], ensure_ascii=False)
            for ref in local_names | terrain_names:
                self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])" + re.escape(ref) + r"(?![A-Za-z0-9_])", data),
                                  (name, ref))

    def test_02_bridge_is_local_and_keeps_priority_and_shared_restoration(self):
        names = [e.get("name", e.get("target")) for e in self.dj["events"]]
        span = [
            "Bridge — Capture Inactive Geometry", "Power — Bridge Restoration",
            "PowerEvents", "Bridge — Align Restored Geometry",
        ]
        start = names.index(span[0])
        self.assertEqual(names[start:start + len(span)], span)
        self.assertEqual(names.count(span[1]), 1)
        self.assertEqual([e["target"] for e in self.dj["events"] if "target" in e], list(COMMON))
        shared = group(self.common["PowerEvents"], "Power — Restoration")["events"][0]
        bridge = group(self.dj, span[1])["events"][0]
        for event in (shared, bridge):
            self.assertTrue(has(event, "conditions", "BooleanVariable", ["InteractionConsumed", "False", ""]))
            self.assertTrue(has(event, "actions", "SetBooleanVariable", ["InteractionConsumed", "True", ""]))
        self.assertTrue(has(shared, "conditions", "BooleanObjectVariable", ["RestorableObjects", "Restored", "False", ""]))

    def test_03_access_gate_is_local_and_has_safe_chapter_defaults(self):
        self.assertNotIn("PortalAccessGranted", {v["name"] for v in self.project["variables"]})
        uuids = set()
        for scene, default in (("djurdjura", True), ("tassili", True), ("citadelle", False)):
            entries = [v for v in self.scenes[scene]["variables"] if v["name"] == "PortalAccessGranted"]
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["type"], "boolean")
            self.assertIs(entries[0]["value"], default)
            self.assertNotIn(entries[0]["persistentUuid"], uuids)
            uuids.add(entries[0]["persistentUuid"])

    def test_04_visual_portal_truth_table(self):
        events = group(self.progression, "Progression — Portal State")["events"]
        for state in ("Playing", "Paused", "Grimoire", "Dialogue", "Defeat", "Transition", "Victory"):
            for fragments in (0, 1, 2, 3, 4):
                for granted in (False, True):
                    active = [
                        event for event in events
                        if all(evaluate_portal_condition(c, fragments, granted, state)
                               for c in event["conditions"])
                    ]
                    with self.subTest(state=state, fragments=fragments, access=granted):
                        if state != "Playing":
                            self.assertEqual(active, [])
                            continue
                        self.assertEqual(len(active), 1)
                        expected = '"Open"' if fragments >= 3 and granted else '"Closed"'
                        self.assertEqual(len(active[0]["actions"]), 1)
                        self.assertTrue(has(active[0], "actions",
                                            "AnimatableCapability::AnimatableBehavior::SetName",
                                            ["Portal", "Animation", "=", expected]))

    def test_05_transition_cannot_bypass_access_via_e_or_victory(self):
        transition_group = group(self.progression, "Progression — Chapter Transition")
        self.assertEqual(len(transition_group["events"]), 1)
        event = transition_group["events"][0]
        for kind, params in (
            ("StringVariable", ["GameState", "=", '"Playing"']),
            ("NumberVariable", ["Health", ">", "0"]),
            ("NumberVariable", ["FragmentsCollected", ">=", "FragmentsRequired"]),
            ("BooleanVariable", ["PortalAccessGranted", "True", ""]),
            ("KeyFromTextJustPressed", ["", '"e"']),
            ("BooleanVariable", ["InteractionConsumed", "False", ""]),
            ("CollisionNP", ["Portal", "Itri", "", "", "no"]),
        ):
            self.assertTrue(has(event, "conditions", kind, params))
        self.assertEqual(sum(a["type"]["value"] == "Scene" for e in walk([event])
                             for a in e.get("actions", [])), 1)
        self.assertTrue(any(has(e, "actions", "SetStringVariable", ["RunResult", "=", '"Victory"'])
                            for e in event["events"]))
        self.assertTrue(any(has(e, "actions", "Scene", ["", "NextScene", "no"]) for e in event["events"]))

    def test_06_option_c_no_wind_requirement_and_no_common_gate_override(self):
        self.assertIs(variable(self.dj, "PortalAccessGranted")["value"], True)
        self.assertNotIn("WindUnlocked", json.dumps(self.progression["events"]))
        for name, sheet in self.common.items():
            for e in walk(sheet["events"]):
                for action in e.get("actions", []):
                    self.assertFalse(action.get("parameters", []) and
                                     action["parameters"][0] == "PortalAccessGranted",
                                     (name, action))
        # The Djurdjura tutorial does not modify the gate either.
        for e in walk(self.dj["events"]):
            for action in e.get("actions", []):
                self.assertFalse(action.get("parameters", []) and
                                 action["parameters"][0] == "PortalAccessGranted")

    def test_07_restoration_and_dash_remain_available_for_local_scene_groups(self):
        shared_restore = group(self.common["PowerEvents"], "Power — Restoration")["events"][0]
        self.assertTrue(has(shared_restore, "conditions", "Distance", ["RestorableObjects", "Itri", "350", ""]))
        self.assertTrue(has(shared_restore, "actions", "SetObjectVariableAsBoolean",
                            ["RestorableObjects", "Restored", "True"]))
        dash = group(self.common["PowerEvents"], "Power — Dash")["events"][0]
        self.assertTrue(has(dash, "conditions", "BooleanVariable", ["WindUnlocked", "True", ""]))
        for object_group in ("Enemies", "Hazards", "RestorableObjects"):
            self.assertIn(object_group, {g["name"] for g in self.dj["objectsGroups"]})


if __name__ == "__main__":
    unittest.main()
