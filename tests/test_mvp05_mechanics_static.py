"""MVP.05.05: contrats statiques des pouvoirs et de la progression du Djurdjura.
N'exécute pas le moteur GDevelop et ne mesure pas la portée réelle du Dash.
"""
import unittest

from test_mvp05_terrain_static import read, polygons, bounds, close


def group(data, name):
    return next(g for g in data["events"] if g.get("name") == name)


def instruction(event, field, t, params):
    return any(i["type"]["value"] == t and i["parameters"] == params
               for i in event[field])


class TestMVP0505Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scene = read("layouts/djurdjura.json")
        cls.power = read("externalEvents/powerevents.json")
        cls.progression = read("externalEvents/progressionevents.json")
        cls.objects = {o["name"]: o for o in cls.project["objects"] + cls.scene["objects"]}
        cls.variables = {v["name"]: v["value"] for v in cls.scene["variables"]}
        cls.instances = cls.scene["instances"]

    def named(self, name):
        return [i for i in self.instances if i["name"] == name]

    def test_01_unique_wind_stone_on_main_path_before_dash_ravine(self):
        self.assertFalse(next(v["value"] for v in self.project["variables"]
                              if v["name"] == "WindUnlocked"))
        definition = self.objects["RestorationStone"]
        self.assertFalse(next(v["value"] for v in definition["variables"]
                              if v["name"] == "UnlocksWind"))
        stones = self.named("RestorationStone")
        self.assertEqual(len(stones), 1)
        stone = stones[0]
        self.assertTrue(next(v["value"] for v in stone["initialVariables"]
                             if v["name"] == "UnlocksWind"))
        left, right, top, bottom = bounds(polygons(stone, definition)[0])
        self.assertAlmostEqual((left + right) / 2, 4910, delta=5)
        self.assertTrue(close(bottom, 535))
        self.assertLess(right, min(i["x"] for i in self.named("Checkpoint")))
        self.assertLess(right, 6040)
        self.assertEqual(stone["layer"], "")
        self.assertFalse(next(v["value"] for v in self.objects["RestorationBridge"]["variables"]
                              if v["name"] == "UnlocksWind"))
        self.assertFalse(self.named("RestorationBridge")[0]["initialVariables"])

    def test_02_wind_unlock_and_dash_gate_remain_native(self):
        restore = group(self.power, "Power — Restoration")["events"][0]
        self.assertTrue(instruction(restore, "conditions", "KeyFromTextJustPressed", ["", '"e"']))
        self.assertTrue(instruction(restore, "conditions", "BooleanObjectVariable",
                                    ["RestorableObjects", "Restored", "False", ""]))
        self.assertTrue(any(instruction(e, "conditions", "BooleanObjectVariable",
                                        ["RestorableObjects", "UnlocksWind", "True", ""])
                            and instruction(e, "actions", "SetBooleanVariable",
                                            ["WindUnlocked", "True", ""])
                            for e in restore["events"]))
        dash = group(self.power, "Power — Dash")["events"][0]
        self.assertTrue(instruction(dash, "conditions", "BooleanVariable",
                                    ["WindUnlocked", "True", ""]))

    def test_03_checkpoint_positions_and_respawn_contract(self):
        cp = sorted(self.named("Checkpoint"), key=lambda i: i["x"])
        self.assertEqual([(i["x"], i["y"]) for i in cp], [(5740, 575), (9650, 575)])
        self.assertTrue(cp[0]["x"] < 6040 < 6440 < 6950 < 9250 < cp[1]["x"])
        solids = self.named("GroundSprite")
        surfaces = [bounds(polygons(i, self.objects["GroundSprite"])[0]) for i in solids]
        self.assertTrue(any(close(r, 6040) and close(t, 575) for l, r, t, b in surfaces))
        self.assertTrue(any(close(l, 6440) and close(t, 575) for l, r, t, b in surfaces))
        for c in cp:
            self.assertTrue(any(l <= c["x"] <= r and close(t, c["y"])
                                for l, r, t, b in surfaces))
        event = group(self.progression, "Progression — Checkpoints")["events"][0]
        self.assertTrue(instruction(event, "actions", "SetNumberVariable",
                                    ["CheckpointX", "=", "Checkpoint.X()"]))
        self.assertTrue(instruction(event, "actions", "SetNumberVariable",
                                    ["CheckpointY", "=", "Checkpoint.Y() - 4"]))

    def test_04_portal_on_final_ground_and_interactable_at_player_height(self):
        portals = self.named("Portal")
        self.assertEqual(len(portals), 1)
        portal = portals[0]
        self.assertEqual((portal["x"], portal["y"]), (13650, 575))
        self.assertEqual(portal["layer"], "")
        self.assertTrue(portal["customSize"])
        self.assertEqual(portal["width"], portal["height"])
        self.assertLess(portal["zOrder"], self.named("Itri")[0]["zOrder"])
        solid = next(i for i in self.named("GroundSprite") if i["x"] == 13200)
        l, r, top, bottom = bounds(polygons(solid, self.objects["GroundSprite"])[0])
        self.assertTrue(l < portal["x"] < r and close(portal["y"], top))
        definition = self.objects["Portal"]
        self.assertEqual([a["name"] for a in definition["animations"]], ["Closed", "Open"])
        for anim in (0, 1):
            l, r, top, bottom = bounds(polygons(portal, definition, animation=anim)[0])
            self.assertTrue(l < portal["x"] < r and top < 475 < bottom)
            self.assertTrue(close(bottom, portal["y"]))
            self.assertLess(r, self.variables["LevelRight"])

    def test_05_portal_requires_three_fragments_and_e_and_targets_tassili(self):
        self.assertEqual(self.variables["FragmentsRequired"], 3)
        self.assertEqual(self.variables["FragmentsCollected"], 0)
        self.assertEqual(self.variables["NextScene"], "Tassili")
        gate = group(self.progression, "Progression — Portal State")["events"]
        self.assertTrue(any(instruction(e, "conditions", "NumberVariable",
                                       ["FragmentsCollected", "<", "FragmentsRequired"])
                            and instruction(e, "actions", "AnimatableCapability::AnimatableBehavior::SetName",
                                            ["Portal", "Animation", "=", '"Closed"']) for e in gate))
        self.assertTrue(any(instruction(e, "conditions", "NumberVariable",
                                       ["FragmentsCollected", ">=", "FragmentsRequired"])
                            and instruction(e, "actions", "AnimatableCapability::AnimatableBehavior::SetName",
                                            ["Portal", "Animation", "=", '"Open"']) for e in gate))
        event = group(self.progression, "Progression — Chapter Transition")["events"][0]
        for t, params in (("NumberVariable", ["FragmentsCollected", ">=", "FragmentsRequired"]),
                          ("KeyFromTextJustPressed", ["", '"e"']),
                          ("CollisionNP", ["Portal", "Itri", "", "", "no"])):
            self.assertTrue(instruction(event, "conditions", t, params))
        self.assertTrue(instruction(event, "actions", "SetNumberVariable",
                                    ["Score", "+", "floor(max(0, TimeRemaining))"]))

    def test_06_chapter_configuration_preserved(self):
        self.assertEqual(self.variables["TimeLimit"], 300)
        self.assertEqual(self.variables["LevelLeft"], 0)
        self.assertEqual(self.variables["LevelRight"], 14000)
        targets = {e.get("target") for e in self.scene["events"]}
        self.assertIn("PowerEvents", targets)
        self.assertIn("ProgressionEvents", targets)


if __name__ == "__main__":
    unittest.main()
