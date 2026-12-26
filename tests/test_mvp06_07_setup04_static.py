"""SETUP.04 : contrats du catalogue local et de l'isolation du boss.

Ces tests n'imposent aucun placement, aucune dimension de niveau,
ni le contenu futur de BossEvents. Ils ne simulent pas GDevelop.
"""
import unittest

from test_mvp05_terrain_static import GAME, read, png_size
from test_mvp06_07_setup_static import COMMON


TASSILI = {
    "TassiliGroundSprite": "assets/environments/tassili/terrain/sandstone_ground.png",
    "TassiliPlatform": "assets/environments/tassili/terrain/sandstone_rock.png",
    "TassiliSky": "assets/environments/tassili/backgrounds/sky.png",
    "TassiliDistantRocks": "assets/environments/tassili/backgrounds/distant_rocks.png",
    "TassiliCliffs": "assets/environments/tassili/backgrounds/cliffs.png",
    "TassiliRockShelter": "assets/environments/tassili/backgrounds/rock_shelter.png",
    "TassiliDesertShrub": "assets/environments/tassili/decorations/desert_shrub.png",
    "TassiliSanctuary": "assets/environments/tassili/decorations/sanctuary.png",
}
CITADELLE = {
    "CitadelleGroundSprite": "assets/environments/citadelle/terrain/stone_ground.png",
    "CitadellePlatform": "assets/interactables/puzzles/restored_slab.png",
    "CitadelleDistantCitadel": "assets/environments/citadelle/backgrounds/distant_citadel.png",
    "CitadelleTempleGallery": "assets/environments/citadelle/backgrounds/temple_gallery.png",
    "CitadelleAncientColumn": "assets/environments/citadelle/decorations/ancient_column.png",
    "CitadelleBrokenColumn": "assets/environments/citadelle/decorations/broken_column.png",
    "AncestralSeal": "assets/interactables/puzzles/ancestral_seal_inactive.png",
    "AncestralCore": "assets/interactables/puzzles/ancestral_core.png",
    "AncestralDoor": "assets/interactables/puzzles/ancestral_door_closed.png",
    "BossCorruptionEffect": "assets/vfx/corruption.png",
}
TAFSUT = {
    "TafsutFinalGuide", "TafsutFinalPanel", "TafsutFinalPortrait",
    "TafsutFinalSpeaker", "TafsutFinalText",
}


def objects(scene):
    return {o["name"]: o for o in scene["objects"]}


def variables(owner):
    return {v["name"]: v for v in owner["variables"]}


def frames(obj):
    return [s for anim in obj.get("animations", [])
            for d in anim["directions"] for s in d["sprites"]]


def groups(scene):
    return {g["name"]: {o["name"] for o in g["objects"]}
            for g in scene["objectsGroups"]}


class TestMVP0607Setup04(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scenes = {s: read("layouts/" + s + ".json")
                      for s in ("tassili", "citadelle")}
        cls.cit = cls.scenes["citadelle"]
        cls.tas = cls.scenes["tassili"]
        cls.boss = objects(cls.cit)["FallenGuardian"]

    def test_01_all_existing_png_registered_once(self):
        entries = self.project["resources"]["resources"]
        images = [r for r in entries if r["kind"] == "image"]
        files = [r["file"] for r in images]
        self.assertEqual(len(files), len(set(files)))
        self.assertTrue(all(r["name"] == r["file"] for r in images))
        pngs = {p.relative_to(GAME).as_posix() for p in (GAME / "assets").rglob("*.png")}
        self.assertEqual(pngs, {p for p in files if p.lower().endswith(".png")})

    def test_02_chapter_catalogues_are_local_and_use_existing_assets(self):
        global_names = set(objects(self.project))
        tassili = objects(self.tas)
        citadelle = objects(self.cit)
        for catalogue, own, other in ((TASSILI, tassili, citadelle), (CITADELLE, citadelle, tassili)):
            for name, path in catalogue.items():
                self.assertIn(name, own)
                self.assertNotIn(name, global_names | set(other))
                self.assertIn(path, {s["image"] for s in frames(own[name])})

    def test_03_native_jumpthrough_platforms_and_groups(self):
        for scene in self.scenes.values():
            name = scene["name"] + "Platform"
            obj = objects(scene)[name]
            platform = next(b for b in obj["behaviors"] if b["name"] == "Platform")
            self.assertEqual(platform["type"], "PlatformBehavior::PlatformBehavior")
            self.assertEqual(platform["platformType"], "Jumpthru")
            self.assertIn(name, groups(scene)["Platforms"])
            self.assertNotIn(name, groups(scene)["SolidPlatforms"])
            self.assertTrue(all(s["hasCustomCollisionMask"] for s in frames(obj)))

    def test_04_distinct_object_ids_and_sprite_geometry(self):
        relevant = list(self.project["objects"])
        for path in (GAME / "layouts").glob("*.json"):
            relevant += read(path.relative_to(GAME))["objects"]
        # Newly prepared local objects must not reuse an ID from another scene/global object.
        ids = [o["persistentUuid"] for o in relevant]
        for scene in self.scenes.values():
            for name, obj in objects(scene).items():
                if name not in set(TASSILI) | set(CITADELLE) | TAFSUT | {"FallenGuardian"}:
                    continue
                self.assertEqual(ids.count(obj["persistentUuid"]), 1)
                for s in frames(obj):
                    w, h = png_size(GAME / s["image"])
                    self.assertTrue(0 <= s["originPoint"]["x"] <= w)
                    self.assertTrue(0 <= s["originPoint"]["y"] <= h)
                    for polygon in s["customCollisionMask"]:
                        self.assertGreaterEqual(len(polygon), 3)
                        self.assertTrue(all(0 <= p["x"] <= w and 0 <= p["y"] <= h for p in polygon))

    def test_05_boss_sheet_split_registration_and_scope(self):
        ref = "/externalEvents/bossevents"
        entries = [e for e in self.project["externalEvents"] if e.get("referenceTo") == ref]
        self.assertEqual(entries, [{"__REFERENCE_TO_SPLIT_OBJECT": True, "referenceTo": ref}])
        self.assertEqual(sum(e.get("itemName") == "BossEvents"
                             for e in self.project["externalEventsFolderStructure"]["children"]), 1)
        sheet = read("externalEvents/bossevents.json")
        self.assertEqual((sheet["name"], sheet["associatedLayout"]), ("BossEvents", "Citadelle"))
        for path in (GAME / "layouts").glob("*.json"):
            scene = read(path.relative_to(GAME))
            links = [e["target"] for e in scene["events"]
                     if e.get("type") == "BuiltinCommonInstructions::Link"]
            self.assertEqual(links.count("BossEvents"), int(scene["name"] == "Citadelle"))
            if scene["name"] == "Citadelle":
                self.assertEqual([l for l in links if l in COMMON], list(COMMON))
                self.assertEqual(links[links.index("HazardEvents")+1], "BossEvents")
                self.assertLess(links.index("BossEvents"), links.index("PlayerEvents"))

    def test_06_boss_animations_cover_all_source_frames(self):
        expected = {"Idle": ("idle", 4), "Attack": ("attack", 4),
                    "Recover": ("recover", 2), "Purify": ("purify", 4),
                    "CombatPose1": ("combat_poses", 1),
                    "CombatPose2": ("combat_poses", 1), "CombatPose3": ("combat_poses", 1)}
        animations = {a["name"]: a for a in self.boss["animations"]}
        source_frames = []
        for name, (folder, count) in expected.items():
            direction = animations[name]["directions"][0]
            self.assertEqual(len(direction["sprites"]), count)
            self.assertTrue(all("fallen_guardian/" + folder + "/" in s["image"]
                                for s in direction["sprites"]))
            source_frames.extend(s["image"] for s in direction["sprites"])
        expected_files = {p.relative_to(GAME).as_posix()
                          for p in (GAME / "assets/enemies/fallen_guardian").rglob("*.png")}
        self.assertEqual(len(source_frames), len(set(source_frames)))
        self.assertEqual(set(source_frames), expected_files)

    def test_07_boss_frames_have_foot_anchors(self):
        for s in frames(self.boss):
            origin = s["originPoint"]
            feet = next(p for p in s["points"] if p["name"] == "Feet")
            self.assertEqual((feet["x"], feet["y"]), (origin["x"], origin["y"]))
            self.assertTrue(s["hasCustomCollisionMask"])

    def test_08_boss_and_final_objects_not_consumed_by_generic_systems(self):
        special = {"FallenGuardian", "AncestralSeal", "AncestralCore", "AncestralDoor",
                   "BossCorruptionEffect"} | TAFSUT
        self.assertFalse(special & (set(objects(self.project)) | set(objects(self.tas))))
        for group_name in ("Enemies", "Hazards", "RestorableObjects"):
            self.assertFalse(special & groups(self.cit)[group_name])
        self.assertEqual(variables(self.boss)["LastHitAttackId"]["value"], -1)

    def test_09_local_final_states_and_gate_default_safe(self):
        for name in ("PortalAccessGranted", "BossPurified", "TafsutFinalShown"):
            entry = variables(self.cit)[name]
            self.assertEqual(entry["type"], "boolean")
            self.assertIs(entry["value"], False)
        for name, flag in (("AncestralSeal", "Activated"), ("AncestralCore", "Activated"),
                           ("AncestralDoor", "Opened")):
            v = variables(objects(self.cit)[name])[flag]
            self.assertEqual(v["type"], "boolean")
            self.assertIs(v["value"], False)
        self.assertFalse({"BossPurified", "TafsutFinalShown"} &
                         (set(variables(self.project)) | set(variables(self.tas))))

    def test_10_tafsut_assets_and_local_dialogue_objects(self):
        local = objects(self.cit)
        self.assertTrue(TAFSUT <= set(local))
        for name in ("TafsutFinalGuide", "TafsutFinalPortrait"):
            assets = {s["image"] for s in frames(local[name])}
            self.assertEqual(assets, {p.relative_to(GAME).as_posix()
                                      for p in (GAME / "assets/characters/tafsut/idle").glob("*.png")})
        self.assertEqual(frames(local["TafsutFinalPanel"])[0]["image"],
                         "assets/ui/dialogue/dialogue_panel.png")
        for name in ("TafsutFinalSpeaker", "TafsutFinalText"):
            self.assertEqual(local[name]["type"], "TextObject::Text")


if __name__ == "__main__":
    unittest.main()
