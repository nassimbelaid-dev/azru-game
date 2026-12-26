"""Vérification structurelle du terrain Djurdjura (MVP.05.04).

Exécution : python -B -m unittest discover -s tests -p "test_mvp05_terrain_static.py" -v
Ne simule pas la physique ni le moteur GDevelop.
"""
import json
import math
import struct
import unittest
from pathlib import Path

GAME = Path(__file__).resolve().parents[1] / "game"
SURFACES = [
    (0, 1400, 620), (1400, 1800, 540), (1800, 2440, 600),
    (2620, 3130, 550), (3130, 3650, 625), (3650, 4650, 575),
    (4650, 5300, 535), (5300, 6040, 575), (6440, 6950, 575),
    (9250, 10600, 575), (10780, 11650, 535), (11650, 12400, 605),
    (12400, 14000, 575),
]
FLOATING = [
    (2750, 3050, 410), (9250, 9460, 445), (9435, 9700, 325),
    (11390, 11670, 400), (11790, 12140, 315),
    (12480, 12610, 440), (12660, 12800, 315),
]


def read(path):
    return json.loads((GAME / path).read_text(encoding="utf-8-sig"))


def png_size(path):
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError(f"Not a PNG: {path}")
    return struct.unpack(">II", header[16:24])


def sprite(obj, animation=0):
    return obj["animations"][animation]["directions"][0]["sprites"][0]


def polygons(instance, obj, animation=0):
    sp = sprite(obj, animation)
    width, height = png_size(GAME / sp["image"])
    scale_x, scale_y = instance["width"] / width, instance["height"] / height
    ox, oy = sp["originPoint"]["x"], sp["originPoint"]["y"]
    return [
        [(instance["x"] + (q["x"] - ox) * scale_x,
          instance["y"] + (q["y"] - oy) * scale_y) for q in shape]
        for shape in sp["customCollisionMask"]
    ]


def bounds(poly):
    xx, yy = zip(*poly)
    return min(xx), max(xx), min(yy), max(yy)


def close(a, b):
    return math.isclose(a, b, rel_tol=0, abs_tol=0.001)


class TestMVP0504Terrain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scene = read("layouts/djurdjura.json")
        cls.objects = {o["name"]: o for o in cls.project["objects"] + cls.scene["objects"]}
        cls.solids = [i for i in cls.scene["instances"] if i["name"] == "GroundSprite"]
        cls.jumps = [i for i in cls.scene["instances"] if i["name"] == "JumpThroughPlatform"]
        cls.variables = {v["name"]: v["value"] for v in cls.scene["variables"]}

    def rect(self, instance):
        return bounds(polygons(instance, self.objects[instance["name"]])[0])

    def assert_rect(self, actual, expected):
        for a, b in zip(actual, expected):
            self.assertTrue(close(a, b), (actual, expected))

    def test_01_native_platform_contracts_and_proportions(self):
        for name, typ in (("GroundSprite", "NormalPlatform"),
                          ("JumpThroughPlatform", "Jumpthru"),
                          ("RestorationBridge", "NormalPlatform")):
            behavior = next(b for b in self.objects[name]["behaviors"] if b["name"] == "Platform")
            self.assertEqual(behavior["type"], "PlatformBehavior::PlatformBehavior")
            self.assertEqual(behavior["platformType"], typ)
        for i in self.solids + self.jumps:
            self.assertEqual(i["layer"], "")
            self.assertEqual(i["angle"], 0)
            self.assertTrue(i["customSize"])
            if i["name"] == "JumpThroughPlatform":
                self.assertTrue(math.isclose(i["width"] / i["height"], 3, rel_tol=1e-6))
            else:
                # A single rock face reaches below the visible screen without
                # duplicate lower sprites. Only necessary vertical scaling is used.
                self.assertGreaterEqual(i["height"] + .001, i["width"] / 3)
                self.assertLessEqual(i["height"] / (i["width"] / 3), 2.1)

    def test_02_all_main_collision_surfaces(self):
        surfaces = sorted((self.rect(i) for i in self.solids if i["zOrder"] == 6),
                          key=lambda r: r[0])
        merged = []
        for left, right, top, bottom in surfaces:
            if merged and close(merged[-1][1], left) and close(merged[-1][2], top):
                merged[-1] = (merged[-1][0], right, top)
            else:
                merged.append((left, right, top))
        self.assertEqual(len(merged), len(SURFACES))
        for actual, expected in zip(merged, SURFACES):
            self.assert_rect(actual, expected)
        self.assertEqual(self.variables["FallLimitY"], 1000)

    def test_03_single_rock_faces_cover_visible_screen_without_filling_ravines(self):
        # The camera never follows the player below its normal Y=360 center.
        # Extend each single rock face to at least Y=740; no visible stacked strips.
        self.assertTrue(all(i["zOrder"] == 6 for i in self.solids))
        self.assertEqual(len(self.solids), 17)
        for i in self.solids:
            l, r, top, bottom = self.rect(i)
            self.assertGreaterEqual(bottom + .001, 740)
            for a, b in ((2440, 2620), (6040, 6440), (6950, 9250), (10600, 10780)):
                self.assertFalse(l < b - .001 and r > a + .001,
                                 (i["persistentUuid"], a, b))

    def test_04_floating_platform_collision_span_and_height(self):
        actual = sorted((self.rect(i) for i in self.jumps), key=lambda r: r[0])
        self.assertEqual(len(actual), len(FLOATING))
        for rect, expected in zip(actual, FLOATING):
            self.assert_rect(rect[:3], expected)

    def test_05_bridge_overlaps_banks_and_preserves_gap(self):
        i = next(i for i in self.scene["instances"] if i["name"] == "RestorationBridge")
        rects = sorted((bounds(poly) for poly in polygons(i, self.objects[i["name"]])),
                       key=lambda r: r[0])
        self.assertEqual(len(rects), 2)
        self.assertLess(rects[0][0], 6950)
        self.assertGreater(rects[1][1], 9250)
        self.assertGreater(rects[1][0], rects[0][1])
        self.assertTrue(close(rects[0][2], 575) and close(rects[1][2], 575))
        self.assertTrue(math.isclose(i["width"] / i["height"], 3, rel_tol=1e-6))

    def test_06_spawn_and_checkpoints_on_solid_walkable_surfaces(self):
        decks = [self.rect(i) for i in self.solids if i["zOrder"] == 6]
        player = [i for i in self.scene["instances"] if i["name"] == "Itri"]
        self.assertEqual(len(player), 1)
        for i in player + [i for i in self.scene["instances"] if i["name"] == "Checkpoint"]:
            self.assertTrue(any(l <= i["x"] <= r and close(top, i["y"])
                                for l, r, top, bottom in decks), i["name"])

    def test_07_horizontal_level_limits_use_native_actions(self):
        g = next(e for e in self.scene["events"] if e.get("name") == "Terrain — Horizontal Bounds")
        self.assertEqual(len(g["events"]), 2)
        for e, op, variable in zip(g["events"], ("<", ">"), ("LevelLeft", "LevelRight")):
            args = e["conditions"][1]["parameters"]
            self.assertEqual(args[:2], ["Itri.X()", op])
            self.assertIn(variable, args[2])
            self.assertEqual(e["actions"][0]["type"]["value"], "SetX")
            self.assertEqual(e["actions"][1]["parameters"][-1], "0")


    def test_08_bridge_interaction_is_deck_based_and_prioritized(self):
        power = read("externalEvents/powerevents.json")
        self.assertNotIn("Power — Bridge Restoration", [g.get("name") for g in power["events"]])
        self.assertIn("Power — Restoration", [g.get("name") for g in power["events"]])
        names = [e.get("name", e.get("target")) for e in self.scene["events"]]
        self.assertLess(names.index("Bridge — Capture Inactive Geometry"), names.index("Power — Bridge Restoration"))
        self.assertLess(names.index("Power — Bridge Restoration"), names.index("PowerEvents"))
        group = next(g for g in self.scene["events"] if g.get("name") == "Power — Bridge Restoration")
        self.assertEqual(len(group["events"]), 1)
        event = group["events"][0]
        self.assertEqual(event["type"], "BuiltinCommonInstructions::ForEach")
        self.assertEqual(event["object"], "RestorationBridge")
        conditions = [(c["type"]["value"], c["parameters"]) for c in event["conditions"]]
        self.assertIn(("KeyFromTextJustPressed", ["", '"e"']), conditions)
        self.assertIn(("StringVariable", ["GameState", "=", '"Playing"']), conditions)
        self.assertIn(("BooleanVariable", ["InteractionConsumed", "False", ""]), conditions)
        self.assertIn(("BooleanObjectVariable", ["RestorationBridge", "Restored", "False", ""]), conditions)
        self.assertIn(("VarObjet", ["RestorationBridge", "DeckSpan", ">", "0"]), conditions)
        self.assertNotIn("Distance", [t for t, _ in conditions])
        self.assertIn(("BuiltinCommonInstructions::CompareNumbers", [
            "Itri.X()", ">=", "RestorationBridge.Variable(DeckLeft) - 140"]), conditions)
        self.assertIn(("BuiltinCommonInstructions::CompareNumbers", [
            "Itri.X()", "<=", "RestorationBridge.Variable(DeckLeft) + RestorationBridge.Variable(DeckSpan) + 140"]), conditions)
        self.assertIn(("BuiltinCommonInstructions::CompareNumbers", [
            "abs(Itri.Y() - RestorationBridge.Variable(DeckY))", "<=", "80"]), conditions)
        states = next(c for c in event["conditions"] if c["type"]["value"] == "BuiltinCommonInstructions::Or")
        self.assertEqual([c["parameters"][-1] for c in states["subInstructions"]], ['"Idle"', '"Run"'])

    def test_09_bridge_interaction_reaches_both_walkable_banks(self):
        i = next(i for i in self.scene["instances"] if i["name"] == "RestorationBridge")
        rects = sorted((bounds(poly) for poly in polygons(i, self.objects[i["name"]])),
                       key=lambda r: r[0])
        left, right, deck = rects[0][0], rects[1][1], rects[0][2]
        # The native event uses the captured deck extents and Itri's feet/origin.
        def in_range(x, y):
            return left - 140 <= x <= right + 140 and abs(y - deck) <= 80
        for x in (6800, 6950, 7500, 7850, 8350, 9000, 9250, 9400):
            self.assertTrue(in_range(x, 575), x)
        for x, y in ((6500, 575), (9500, 575), (6900, 475), (6900, 700)):
            self.assertFalse(in_range(x, y), (x, y))
        names = [e.get("name", e.get("target")) for e in self.scene["events"]]
        self.assertLess(names.index("Bridge — Capture Inactive Geometry"), names.index("PowerEvents"))
        self.assertLess(names.index("PowerEvents"), names.index("Bridge — Align Restored Geometry"))

    def test_10_bridge_activation_keeps_score_animation_and_visible_effect(self):
        group = next(g for g in self.scene["events"] if g.get("name") == "Power — Bridge Restoration")
        event = group["events"][0]
        actions = [(a["type"]["value"], a["parameters"]) for a in event["actions"]]
        for expected in (
            ("SetBooleanVariable", ["InteractionConsumed", "True", ""]),
            ("SetObjectVariableAsBoolean", ["RestorationBridge", "Restored", "True", ""]),
            ("SetNumberVariable", ["Score", "+", "50"]),
            ("AnimatableCapability::AnimatableBehavior::SetName", ["RestorationBridge", "Animation", "=", '"Restored"']),
            ("ModVarObjetTxt", ["Itri", "State", "=", '"Talk"']),
            ("ResetObjectTimer", ["Itri", '"restoration_duration"']),
            ("Create", ["", "StoneResonance", "0", "0", '"VFX"']),
            ("SetCenterX", ["StoneResonance", "=", "min(max(Itri.X(), RestorationBridge.Variable(DeckLeft)), RestorationBridge.Variable(DeckLeft) + RestorationBridge.Variable(DeckSpan))"]),
            ("SetCenterY", ["StoneResonance", "=", "RestorationBridge.Variable(DeckY) - 50"]),
            ("ResetObjectTimer", ["StoneResonance", '"resonance_fx"']),
        ):
            self.assertIn(expected, actions)
        self.assertEqual(sum(t == "SetNumberVariable" and args[0] == "Score" for t, args in actions), 1)

if __name__ == "__main__":
    unittest.main()
