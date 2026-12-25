"""MVP.05.09 — contrôle structurel du HUD graphique.
Ne remplace pas un test en prévisualisation GDevelop.
"""
import unittest

from test_mvp05_terrain_static import GAME, read, png_size
from test_mvp05_tutorial_static import group, has


class TestMVP0509HUD(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scene = read("layouts/djurdjura.json")
        cls.objects = {o["name"]: o for o in cls.project["objects"] if o["name"].startswith("HUD")}
        cls.instances = [i for i in cls.scene["instances"] if i["name"] in cls.objects]
        cls.group = group(cls.scene, "UI — Session Status")
        cls.anchor = cls.group["events"][0]

    def test_01_original_art_used_and_registered(self):
        expected = {
            "HUDHeart": {"Full": "assets/ui/hud/heart_full.png", "Empty": "assets/ui/hud/heart_empty.png"},
            "HUDFragment": {"Full": "assets/ui/hud/fragment_full.png", "Empty": "assets/ui/hud/fragment_empty.png"},
            "HUDPanel": {"Panel": "assets/ui/panels/results_panel.png"},
            "HUDControlsPanel": {"Panel": "assets/ui/panels/results_panel.png"},
            "HUDTimerIcon": {"Icon": "assets/ui/icons/timer.png"},
            "HUDPauseIcon": {"Icon": "assets/ui/icons/pause.png"},
            "HUDGrimoireIcon": {"Icon": "assets/ui/icons/grimoire.png"},
        }
        resources = {r["name"]: r for r in self.project["resources"]["resources"]}
        for name, variants in expected.items():
            o = self.objects[name]
            self.assertEqual(o["type"], "Sprite")
            self.assertEqual(o["behaviors"], [])
            actual = {a["name"]: a["directions"][0]["sprites"][0]["image"] for a in o["animations"]}
            self.assertEqual(actual, variants)
            for path in actual.values():
                self.assertIn(path, resources)
                self.assertTrue((GAME / resources[path]["file"]).is_file())
                self.assertGreater(png_size(GAME / path)[0], 0)

    def test_02_independent_slots_and_ui_layer(self):
        for name, count in (("HUDHeart", 5), ("HUDFragment", 3)):
            instances = [i for i in self.instances if i["name"] == name]
            self.assertEqual(len(instances), count)
            self.assertEqual(sorted(i["initialVariables"][0]["value"] for i in instances),
                             list(range(1, count + 1)))
            self.assertEqual(len({i["persistentUuid"] for i in instances}), count)
            self.assertEqual(self.objects[name]["variables"][0]["name"], "SlotIndex")
        self.assertTrue(all(i["layer"] == "UI" for i in self.instances))
        panels = [i for i in self.instances if i["name"] in ("HUDPanel", "HUDControlsPanel")]
        self.assertEqual(len(panels), 2)
        self.assertTrue(all(i["zOrder"] > max(p["zOrder"] for p in panels)
                            for i in self.instances if i not in panels))
        self.assertNotIn("SessionHUD", [o["name"] for o in self.scene["objects"]])
        self.assertNotIn("SessionHUD", [i["name"] for i in self.scene["instances"]])

    def test_03_slots_follow_current_health_and_fragment_count(self):
        for name, value, maximum in (("HUDHeart", "Health", "MaxHealth"),
                                      ("HUDFragment", "FragmentsCollected", "FragmentsRequired")):
            loop = next(e for e in self.group["events"] if e.get("object") == name)
            self.assertEqual(loop["type"], "BuiltinCommonInstructions::ForEach")
            for comparator, state in (("<=", "Full"), (">", "Empty")):
                ev = next(e for e in loop["events"] if has(e, "conditions", "VarObjet",
                                                          [name, "SlotIndex", comparator, value]))
                self.assertTrue(has(ev, "actions", "AnimatableCapability::AnimatableBehavior::SetName",
                                    [name, "Animation", "=", '"' + state + '"']))
            for comparator, action, params in (("<=", "Show", [name, ""]), (">", "Hide", [name])):
                ev = next(e for e in loop["events"] if has(e, "conditions", "VarObjet",
                                                          [name, "SlotIndex", comparator, maximum]))
                self.assertTrue(has(ev, "actions", action, params))

    def test_04_dynamic_labels_and_camera_anchoring(self):
        self.assertTrue(has(self.anchor, "actions", "SetXY", [
            "HUDControlsPanel", "=", 'CameraCenterX("UI",0) - CameraWidth("UI",0)/2 + 14',
            "=", 'CameraCenterY("UI",0) - CameraHeight("UI",0)/2 + 12']))
        updates = {a["parameters"][0]: a["parameters"][-1] for a in self.anchor["actions"]
                   if a["type"]["value"] == "TextContainerCapability::TextContainerBehavior::SetValue"}
        self.assertIn("TimeRemaining", updates["HUDTimerText"])
        self.assertIn("FragmentsCollected", updates["HUDFragmentCount"])
        self.assertIn("FragmentsRequired", updates["HUDFragmentCount"])
        self.assertIn("ToString(Score)", updates["HUDScoreText"])
        self.assertNotIn("HUDRecordText", self.objects)
        self.assertNotIn("HUDRecordText", updates)
        self.assertIn("BestScore", [v["name"] for v in self.project["variables"]])
        self.assertTrue(has(self.anchor, "actions", "SetXY",
                            ["HUDPanel", "=", "HUDControlsPanel.X() + 140", "=", "HUDControlsPanel.Y()"]))
        self.assertEqual(self.objects["HUDPauseKey"]["string"], "Échap")
        self.assertEqual(self.objects["HUDGrimoireKey"]["string"], "G")

    def test_05_ui_objects_reusable_without_gameplay_membership(self):
        folder = next(f for f in self.project["objectsFolderStructure"]["children"]
                      if f.get("folderName") == "GameplayHUD")
        self.assertEqual({o["objectName"] for o in folder["children"]}, set(self.objects))
        for g in self.project["objectsGroups"] + self.scene["objectsGroups"]:
            self.assertTrue(set(self.objects).isdisjoint(o["name"] for o in g["objects"]))
        self.assertTrue(all(not o["behaviors"] for o in self.objects.values()))

    def test_06_existing_session_overlay_remains(self):
        for state in ("Playing", "Paused", "Dialogue", "Grimoire", "Defeat", "Transition", "Victory"):
            self.assertTrue(any(has(e, "conditions", "StringVariable",
                                    ["GameState", "=", '"' + state + '"']) for e in self.group["events"]))
        for name in ("SessionOverlay", "TerrainProbeHUD"):
            self.assertTrue(has(self.anchor, "actions", "SetXY",
                                [name, "=", "HUDControlsPanel.X() + 10", "=", "HUDControlsPanel.Y() + 117"]))

    def test_07_horizontal_layout_and_panel_clearance(self):
        by = {i["name"]: i for i in self.instances if i["name"] not in ("HUDHeart", "HUDFragment")}
        controls, score = by["HUDControlsPanel"], by["HUDPanel"]
        # Visible results-panel region (alpha >= 20): 139..1422 and 133..849.
        def border_right(panel):
            return panel["x"] + panel["width"] * (1422 - 139) / 1561
        def border_bottom(panel):
            return panel["y"] + panel["height"] * (849 - 133) / 1007
        self.assertEqual(controls["y"], score["y"])
        self.assertLess(border_right(controls), score["x"])
        self.assertEqual(controls["height"], score["height"])
        for name in ("HUDPauseIcon", "HUDPauseKey", "HUDGrimoireIcon", "HUDGrimoireKey"):
            self.assertGreater(by[name]["x"], controls["x"])
            self.assertLess(by[name]["x"] + by[name]["width"], border_right(controls))
            self.assertLess(by[name]["y"] + by[name]["height"], border_bottom(controls))
        for name in ("HUDTimerIcon", "HUDTimerText", "HUDScoreText"):
            self.assertGreater(by[name]["x"], score["x"])
            self.assertLess(by[name]["x"] + by[name]["width"], border_right(score))
            self.assertLess(by[name]["y"] + by[name]["height"], border_bottom(score))
        hearts = sorted((i for i in self.instances if i["name"] == "HUDHeart"), key=lambda i: i["x"])
        fragments = sorted((i for i in self.instances if i["name"] == "HUDFragment"), key=lambda i: i["x"])
        self.assertLess(border_right(score), hearts[0]["x"])
        self.assertEqual([i["x"] for i in hearts[:3]], [i["x"] for i in fragments])
        self.assertEqual(len({i["y"] for i in hearts}), 1)
        self.assertEqual(len({i["y"] for i in fragments}), 1)
        self.assertEqual(fragments[0]["y"], hearts[0]["y"] + hearts[0]["height"])
        self.assertLess(hearts[-1]["x"] + hearts[-1]["width"], 656)
        self.assertTrue(self.objects["HUDFragmentCount"]["content"]["isOutlineEnabled"])


if __name__ == "__main__":
    unittest.main()
