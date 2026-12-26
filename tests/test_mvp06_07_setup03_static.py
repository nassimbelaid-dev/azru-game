"""Contrats stables de préparation technique des chapitres (SETUP.03).

Ne simule ni la physique ni l'exécution de GDevelop.
Les placements de recette ne sont pas imposés comme level design définitif.
"""
import copy
import math
import unittest

from test_mvp05_terrain_static import read, polygons, bounds
from test_mvp05_tutorial_static import group, has, walk
from test_mvp06_07_setup_static import COMMON


def without_instance_uuid(obj):
    result = copy.deepcopy(obj)
    result.pop("persistentUuid", None)
    return result


def instance_key(instance):
    slot = next((v["value"] for v in instance.get("initialVariables", [])
                 if v["name"] == "SlotIndex"), 0)
    return instance["name"], slot


class TestMVP0607Setup03(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.dj = read("layouts/djurdjura.json")
        cls.scenes = [read("layouts/tassili.json"), read("layouts/citadelle.json")]
        cls.global_objects = {o["name"]: o for o in cls.project["objects"]}

    def test_01_common_events_in_original_order_and_six_layers(self):
        for scene in self.scenes:
            links = [e["target"] for e in scene["events"]
                     if e.get("target") in COMMON]
            self.assertEqual(links, list(COMMON), scene["name"])
            self.assertEqual([layer["name"] for layer in scene["layers"]],
                             ["BG", "BG_Near", "", "VFX", "FG", "UI"])
            self.assertEqual(group(scene, "Terrain — Horizontal Bounds"),
                             group(self.dj, "Terrain — Horizontal Bounds"))
            names = [e.get("name", e.get("target")) for e in scene["events"]]
            self.assertLess(names.index("ProgressionEvents"),
                            names.index("Terrain — Horizontal Bounds"))
            self.assertLess(names.index("Terrain — Horizontal Bounds"),
                            names.index("CameraEvents"))

    def test_02_scene_variable_types_and_chapter_defaults(self):
        expected_types = {v["name"]: v["type"] for v in self.dj["variables"]
                          if v["name"] != "TutorialHint"}
        scene_uuids = {v["persistentUuid"] for v in self.dj["variables"]}
        for scene, time, next_scene, access in zip(self.scenes, (420, 540),
                                                  ("Citadelle", "Victory"), (True, False)):
            variables = {v["name"]: v for v in scene["variables"]}
            self.assertEqual(len(variables), len(scene["variables"]))
            self.assertEqual({n: variables[n]["type"] for n in expected_types}, expected_types)
            for n, value in (("TimeLimit", time), ("TimeRemaining", time),
                             ("FragmentsRequired", 3), ("FragmentsCollected", 0),
                             ("NextScene", next_scene), ("GameState", "Playing"),
                             ("StateBeforeInput", "Playing"), ("DamageRequest", 0),
                             ("HealRequest", 0), ("FallRequested", False),
                             ("RespawnRequested", False), ("InteractionConsumed", False),
                             ("GrimoireSummary", ""), ("PortalAccessGranted", access)):
                self.assertEqual(variables[n]["value"], value, (scene["name"], n))
            uuids = {v["persistentUuid"] for v in scene["variables"]}
            self.assertEqual(len(uuids), len(variables))
            self.assertFalse(scene_uuids & uuids)
            scene_uuids |= uuids
            self.assertFalse(set(variables) & {v["name"] for v in self.project["variables"]})
            self.assertGreater(variables["LevelRight"]["value"], variables["LevelLeft"]["value"])

    def test_03_hud_v3_exact_copy_and_session_overlay(self):
        expected = sorted((without_instance_uuid(i) for i in self.dj["instances"]
                           if i["name"].startswith("HUD") or i["name"] == "SessionOverlay"),
                          key=instance_key)
        dj_overlay = next(o for o in self.dj["objects"] if o["name"] == "SessionOverlay")
        self.assertEqual(len(expected), 17)
        self.assertNotIn("SessionOverlay", self.global_objects)
        for scene in self.scenes:
            actual = sorted((without_instance_uuid(i) for i in scene["instances"]
                             if i["name"].startswith("HUD") or i["name"] == "SessionOverlay"),
                            key=instance_key)
            self.assertEqual(actual, expected)
            overlay = next(o for o in scene["objects"] if o["name"] == "SessionOverlay")
            self.assertEqual(without_instance_uuid(overlay), without_instance_uuid(dj_overlay))
            self.assertNotEqual(overlay["persistentUuid"], dj_overlay["persistentUuid"])
            self.assertEqual(group(scene, "UI — Session Status"), group(self.dj, "UI — Session Status"))
            event_names = [e.get("name", e.get("target")) for e in scene["events"]]
            self.assertLess(event_names.index("CameraEvents"), event_names.index("UI — Session Status"))
            seen = [i["persistentUuid"] for i in scene["instances"]]
            self.assertEqual(len(seen), len(set(seen)))

    def test_04_local_platform_contracts_and_existing_resources(self):
        resources = {r["name"]: r for r in self.project["resources"]["resources"]}
        for scene, asset in zip(self.scenes, ("sandstone_ground.png", "stone_ground.png")):
            chapter = scene["name"]
            local = {o["name"]: o for o in scene["objects"]}
            ground = local[chapter + "GroundSprite"]
            self.assertNotIn(ground["name"], self.global_objects)
            sprite = ground["animations"][0]["directions"][0]["sprites"][0]
            path = f"assets/environments/{chapter.lower()}/terrain/{asset}"
            self.assertEqual(sprite["image"], path)
            self.assertIn(path, resources)
            self.assertTrue(sprite["hasCustomCollisionMask"])
            behavior = next(b for b in ground["behaviors"] if b["name"] == "Platform")
            self.assertEqual(behavior["type"], "PlatformBehavior::PlatformBehavior")
            self.assertEqual(behavior["platformType"], "NormalPlatform")
            groups = {g["name"]: {o["name"] for o in g["objects"]} for g in scene["objectsGroups"]}
            self.assertIn(ground["name"], groups["Platforms"])
            self.assertIn(ground["name"], groups["SolidPlatforms"])
            self.assertTrue(groups["SolidPlatforms"] <= groups["Platforms"] <= set(local))
            self.assertFalse(groups["Platforms"] & {"Ground", "GroundSprite", "JumpThroughPlatform", "RestorationBridge"})

    def test_05_spawn_is_on_native_solid_surface_and_checkpoint_defaults_match(self):
        for scene in self.scenes:
            local = {o["name"]: o for o in scene["objects"]}
            solid = {o["name"] for g in scene["objectsGroups"] if g["name"] == "SolidPlatforms"
                     for o in g["objects"]}
            spawns = [i for i in scene["instances"] if i["name"] == "Itri"]
            self.assertEqual(len(spawns), 1)
            spawn = spawns[0]
            self.assertEqual((spawn["width"], spawn["height"], spawn["layer"]), (350, 350, ""))
            surfaces = [bounds(poly) for i in scene["instances"] if i["name"] in solid
                        for poly in polygons(i, local[i["name"]])]
            self.assertTrue(any(l < spawn["x"] < r and math.isclose(top, spawn["y"], abs_tol=0.001)
                                for l, r, top, _ in surfaces), scene["name"])
            values = {v["name"]: v["value"] for v in scene["variables"]}
            self.assertEqual((values["CheckpointX"], values["CheckpointY"]), (spawn["x"], spawn["y"]))
            self.assertGreater(values["FallLimitY"], spawn["y"])

    def test_06_groups_and_memory_override(self):
        for scene in self.scenes:
            groups = {g["name"]: {o["name"] for o in g["objects"]} for g in scene["objectsGroups"]}
            self.assertTrue({"StoneGuardian", "FlyingSpirit"} <= groups["Enemies"])
            self.assertNotIn("FallenGuardian", groups["Enemies"])
            self.assertIn("RestorationStone", groups["RestorableObjects"])
            self.assertNotIn("RestorationBridge", groups["RestorableObjects"])
            self.assertIn("CorruptedOrb", groups["Hazards"])
            if scene["name"] == "Tassili":
                self.assertNotIn("CorruptionWave", groups["Hazards"])
            else:
                self.assertIn("CorruptionWave", groups["Hazards"])
            original = next(v for v in self.global_objects["GrimoirePage"]["variables"]
                            if v["name"] == "MemoryChapter")
            for i in scene["instances"]:
                if i["name"] == "GrimoirePage":
                    self.assertEqual(next(v for v in i["initialVariables"] if v["name"] == "MemoryChapter"),
                                     {**original, "value": scene["name"]})

    def test_07_no_tassili_tafsut_or_djurdjura_tutorial_and_bridge(self):
        for scene in self.scenes:
            self.assertNotIn("TutorialHint", {v["name"] for v in scene["variables"]})
            self.assertFalse(any(e.get("name", "").startswith("Tutorial —") for e in scene["events"]))
            self.assertFalse(any(e.get("name", "").startswith("Bridge —") for e in scene["events"]))
            self.assertNotIn("RestorationBridge", {o["name"] for o in scene["objects"]})
        tassili = self.scenes[0]
        for x in tassili["objects"] + tassili["instances"]:
            self.assertNotIn("Tafsut", x["name"])
            self.assertFalse(x["name"].startswith("Tutorial"))
        self.assertNotIn("Tafsut", str(tassili["events"]))

    def test_08_global_values_not_reset_at_chapter_initialization(self):
        session = read("externalEvents/gamesessionevents.json")
        init = group(session, "Game Session — Chapter Initialization")["events"][0]
        protected = {"Score", "Health", "MaxHealth", "WindUnlocked", "MemoryDjurdjura",
                     "MemoryTassili", "MemoryCitadelle", "BestScore", "RunResult", "ScoreStorage"}
        for event in walk([init]):
            for action in event.get("actions", []):
                self.assertFalse(protected.intersection(action.get("parameters", [])[:1]))
        self.assertTrue(has(init, "actions", "SetNumberVariable", ["FragmentsCollected", "=", "0"]))
        self.assertTrue(has(init, "actions", "SetNumberVariable", ["CheckpointX", "=", "Itri.X()"]))
        self.assertTrue(has(init, "actions", "SetNumberVariable", ["CheckpointY", "=", "Itri.Y()"]))

    def test_09_instance_and_scene_folder_references(self):
        for scene in self.scenes:
            folder = scene["objectsFolderStructure"]
            def names(node):
                result = set()
                if "objectName" in node:
                    result.add(node["objectName"])
                for child in node.get("children", []):
                    result |= names(child)
                return result
            self.assertEqual(names(folder), {o["name"] for o in scene["objects"]})
            layers = {l["name"] for l in scene["layers"]}
            for instance in scene["instances"]:
                self.assertIn(instance["layer"], layers)


if __name__ == "__main__":
    unittest.main()
