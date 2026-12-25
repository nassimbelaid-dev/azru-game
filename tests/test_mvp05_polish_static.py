"""MVP.05.09 — contrôles de finition, sans exécution de GDevelop."""
import unittest

from test_mvp05_terrain_static import GAME, read, png_size
from test_mvp05_tutorial_static import group, has


class TestMVP0509Polish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scene = read("layouts/djurdjura.json")
        cls.enemy = read("externalEvents/enemyevents.json")
        cls.stages = group(cls.scene, "Tutorial — Contextual messages")["events"][1]["events"]
        cls.purify = group(cls.enemy, "Enemy — Purification")

    def stage(self, text):
        return next(e for e in self.stages if text in e["actions"][0]["parameters"][-1])

    def test_01_time_and_level_length_unchanged(self):
        v = {v["name"]: v["value"] for v in self.scene["variables"]}
        self.assertEqual((v["LevelLeft"], v["LevelRight"]), (0, 14000))
        self.assertEqual((v["TimeLimit"], v["TimeRemaining"]), (300, 300))
        self.assertEqual(v["FragmentsRequired"], 3)

    def test_02_purification_visual_resource_only(self):
        fx = next(o for o in self.project["objects"] if o["name"] == "PurificationEffect")
        self.assertEqual(fx["type"], "Sprite")
        self.assertEqual(fx["behaviors"], [{"name": "Tween", "type": "Tween::TweenBehavior"}])
        sp = fx["animations"][0]["directions"][0]["sprites"][0]
        path = sp["image"]
        self.assertEqual(path, "assets/vfx/purification.png")
        self.assertEqual(png_size(GAME / path), (1254, 1254))
        self.assertIn(path, [r["name"] for r in self.project["resources"]["resources"]])
        self.assertEqual((sp["originPoint"]["x"], sp["originPoint"]["y"]), (627, 627))
        self.assertIn("PurificationEffect", [o.get("objectName") for o in
                                             self.project["objectsFolderStructure"]["children"]])
        for g in self.project["objectsGroups"] + self.scene["objectsGroups"]:
            self.assertNotIn("PurificationEffect", [o["name"] for o in g["objects"]])
        self.assertFalse(any(i["name"] == "PurificationEffect" for i in self.scene["instances"]))

    def test_03_purification_is_one_shot_and_cleans_up(self):
        done = next(e for e in self.purify["events"] if e.get("object") == "Enemies")
        self.assertTrue(has(done, "conditions", "VarObjetTxt", ["Enemies", "EnemyState", "=", '"Purifying"']))
        self.assertTrue(has(done, "conditions", "AnimatableCapability::AnimatableBehavior::HasAnimationEnded", ["Enemies", "Animation"]))
        self.assertEqual(sum(a["type"]["value"] == "Create" for a in done["actions"]), 1)
        self.assertTrue(has(done, "actions", "Create", ["", "PurificationEffect", "Enemies.CenterX()", "Enemies.CenterY()", '"VFX"']))
        self.assertTrue(has(done, "actions", "SetNumberVariable", ["Score", "+", "100"]))
        self.assertEqual(done["actions"][-1]["parameters"], ["Enemies", ""])
        self.assertEqual(done["actions"][-1]["type"]["value"], "Delete")
        self.assertTrue(has(done, "actions", "ResetObjectTimer", ["PurificationEffect", '"purification_fx"']))
        self.assertTrue(has(done, "actions", "Tween::TweenBehavior::AddObjectOpacityTween3",
                            ["PurificationEffect", "Tween", "Opacity", '"purification_fade"', "0", '"easeOutQuad"', "0.5", "no"]))
        cleanup = self.purify["events"][-1]
        self.assertTrue(has(cleanup, "conditions", "CompareObjectTimer", ["PurificationEffect", '"purification_fx"', ">=", "0.5"]))
        self.assertTrue(has(cleanup, "actions", "Delete", ["PurificationEffect", ""]))

    def test_04_tutorial_depends_on_specific_uncollected_item(self):
        for text, obj, x, y in (
            ("premier fragment", "MemoryFragment", 2900, 280),
            ("Un talisman restaure", "HealthTalisman", 3400, 530),
            ("fragment suivant", "MemoryFragment", 9580, 205),
            ("dernier fragment", "MemoryFragment", 12740, 195),
        ):
            with self.subTest(text=text):
                ev = self.stage(text)
                self.assertTrue(any(i["name"] == obj and (i["x"], i["y"]) == (x, y)
                                    for i in self.scene["instances"]))
                self.assertTrue(has(ev, "conditions", "PickNearest", [obj, str(x), str(y), ""]))
                self.assertTrue(has(ev, "conditions", "BuiltinCommonInstructions::CompareNumbers",
                                    [obj + ".X()", "=", str(x)]))
                self.assertFalse(has(ev, "conditions", "NumberVariable", ["FragmentsCollected", "=", "0"]))
        self.assertTrue(has(self.stage("La voie haute cache"), "conditions", "BooleanVariable", ["MemoryDjurdjura", "False", ""]))
        self.assertIn("saut + Dash", self.stage("près du pont")["actions"][0]["parameters"][-1])

    def test_05_first_talisman_has_clearer_backdrop(self):
        house = next(i for i in self.scene["instances"] if i["name"] == "DjurdjuraKabyleHouse" and i["x"] == 3255)
        self.assertEqual((house["width"], house["height"]), (240, 120))
        # Compare the rectangular bounds of the sprites, without testing the renderer.
        talisman = next(i for i in self.scene["instances"] if i["name"] == "HealthTalisman" and i["x"] == 3400)
        self.assertLess(house["x"] + house["width"]/2, talisman["x"] + 0.001)
        self.assertEqual((talisman["x"], talisman["y"]), (3400, 530))


if __name__ == "__main__":
    unittest.main()
