"""Contrôles structurels de l'habillage Djurdjura (MVP.05.03).

À la racine du dépôt : python -B -m unittest discover -s tests -p "test_mvp05_environment_static.py" -v
Ces tests vérifient les données du projet, pas le moteur ni le rendu réel.
"""
import json
import math
import struct
import unittest
from pathlib import Path

GAME = Path(__file__).resolve().parents[1] / "game"
DECOR = (
    "DjurdjuraMountains", "DjurdjuraForest", "DjurdjuraVillage",
    "DjurdjuraFerns", "DjurdjuraKabyleHouse", "DjurdjuraSanctuary",
    "DjurdjuraBrokenColumn", "DjurdjuraAncientColumn",
)


def read(path):
    return json.loads((GAME / path).read_text(encoding="utf-8-sig"))


def sprite(obj):
    return obj["animations"][0]["directions"][0]["sprites"][0]


def png_size(path):
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError(f"Not a PNG: {path}")
    return struct.unpack(">II", header[16:24])


def mirror(instance):
    return any(v["name"] == "MirrorX" and v["value"] is True
               for v in instance["initialVariables"])


class TestMVP0503Environment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scene = read("layouts/djurdjura.json")
        cls.camera = read("externalEvents/cameraevents.json")
        cls.objects = {o["name"]: o for o in cls.scene["objects"]}
        cls.resources = {r["name"]: r for r in cls.project["resources"]["resources"]}
        cls.instances = [i for i in cls.scene["instances"] if i["name"] in DECOR]
        cls.variables = {v["name"]: v["value"] for v in cls.scene["variables"]}

    def test_01_resources_and_folder_entries(self):
        entries = {c.get("objectName") for c in self.scene["objectsFolderStructure"]["children"]}
        for name in DECOR:
            with self.subTest(name=name):
                self.assertIn(name, entries)
                self.assertEqual(self.objects[name]["type"], "Sprite")
                image = sprite(self.objects[name])["image"]
                self.assertTrue((GAME / self.resources[image]["file"]).is_file())
                # Le sanctuaire est conservé comme ressource réutilisable,
                # mais n'est plus placé derrière la pierre du vent.
                if name != "DjurdjuraSanctuary":
                    self.assertTrue(any(i["name"] == name for i in self.instances))

    def test_02_decor_dimensions_center_origins_and_no_gameplay_behaviors(self):
        for name in DECOR:
            o = self.objects[name]
            self.assertEqual(o["behaviors"], [], name)
            sp = sprite(o)
            width, height = png_size(GAME / self.resources[sp["image"]]["file"])
            self.assertEqual((sp["originPoint"]["x"], sp["originPoint"]["y"]),
                             (width / 2, height / 2), name)
            for i in (i for i in self.instances if i["name"] == name):
                self.assertIn(i["layer"], ("BG", "BG_Near", "", "FG"))
                self.assertTrue(math.isclose(i["width"] / i["height"], width / height,
                                             rel_tol=1e-6), name)
                self.assertEqual(i["angle"], 0)
                if i["layer"] == "":
                    self.assertEqual(i["zOrder"], 0)
        for group in self.scene["objectsGroups"]:
            if group["name"] != "MirroredDecorations":
                self.assertTrue(set(DECOR).isdisjoint(o["name"] for o in group["objects"]),
                                group["name"])

    def test_03_layer_coverage_standard_and_wide_viewports(self):
        self.assertEqual((self.variables["LevelLeft"], self.variables["LevelRight"]),
                         (0, 14000))
        length = self.variables["LevelRight"] - self.variables["LevelLeft"]
        for name, layer, factor in (("DjurdjuraMountains", "BG", .2),
                                    ("DjurdjuraForest", "BG_Near", .5)):
            tiles = sorted((i for i in self.instances if i["name"] == name), key=lambda i: i["x"])
            end = 0
            for j, tile in enumerate(tiles):
                self.assertEqual(tile["layer"], layer)
                self.assertAlmostEqual(tile["x"] - tile["width"] / 2, end, places=3)
                self.assertAlmostEqual(tile["y"] - tile["height"] / 2, 0, places=3)
                self.assertGreaterEqual(tile["height"], 720)
                self.assertEqual(mirror(tile), bool(j % 2))
                self.assertFalse(tile["customSize"])
                end = tile["x"] + tile["width"] / 2
            for viewport in (1280, 1920, 2560):
                with self.subTest(layer=layer, viewport=viewport):
                    self.assertGreaterEqual(end, viewport + factor * max(0, length - viewport))

    def test_04_mirror_group_uses_native_initialization(self):
        group = next(g for g in self.scene["objectsGroups"] if g["name"] == "MirroredDecorations")
        names = {o["name"] for o in group["objects"]}
        self.assertEqual(names, set(DECOR) - {"DjurdjuraVillage"})
        for name in names:
            self.assertIn(("MirrorX", False), [(v["name"], v["value"])
                                               for v in self.objects[name]["variables"]])
        event_group = next(e for e in self.scene["events"]
                           if e.get("name") == "Environment — Initialize Decorations")
        init = event_group["events"][0]
        self.assertEqual(init["conditions"][0]["type"]["value"], "SceneJustBegins")
        foreach = init["events"][0]
        self.assertEqual(foreach["type"], "BuiltinCommonInstructions::ForEach")
        self.assertEqual(foreach["object"], "MirroredDecorations")
        self.assertEqual(foreach["conditions"][0]["parameters"],
                         ["MirroredDecorations", "MirrorX", "True", ""])
        self.assertEqual(foreach["actions"][0]["type"]["value"],
                         "FlippableCapability::FlippableBehavior::FlipX")
        self.assertEqual(foreach["actions"][0]["parameters"],
                         ["MirroredDecorations", "Flippable", "yes"])

    def test_05_camera_bounds_parallax_and_hud(self):
        self.assertEqual(self.variables["CameraRiseLimit"], 300)
        follow = self.camera["events"][0]["events"][0]["actions"]
        self.assertIn("LevelLeft + CameraWidth", follow[1]["parameters"][2])
        self.assertIn("LevelRight - CameraWidth", follow[1]["parameters"][2])
        self.assertIn("CameraRiseLimit", follow[2]["parameters"][2])
        self.assertEqual(follow[3]["parameters"][3], '"VFX"')
        self.assertEqual(follow[4]["parameters"][3], '"VFX"')
        parallax = self.camera["events"][1]["events"][0]["actions"]
        for layer, factor in (('"BG"', "0.2"), ('"BG_Near"', "0.5"), ('"FG"', "1.1")):
            action = next(a for a in parallax if a["type"]["value"] == "SetCameraCenterX"
                          and a["parameters"][3] == layer)
            self.assertTrue(action["parameters"][2].endswith("*" + factor))
        self.assertNotIn('"UI"', [a["parameters"][3] for a in follow + parallax
                                  if a["type"]["value"].startswith("SetCameraCenter")])
        self.assertEqual([l["name"] for l in self.scene["layers"]],
                         ["BG", "BG_Near", "", "VFX", "FG", "UI"])

    def test_06_instance_ids_unique(self):
        ids = [i["persistentUuid"] for i in self.scene["instances"]]
        self.assertEqual(len(ids), len(set(ids)))
        obj_ids = [o["persistentUuid"] for o in self.scene["objects"]]
        self.assertEqual(len(obj_ids), len(set(obj_ids)))


if __name__ == "__main__":
    unittest.main()
