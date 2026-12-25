"""Contrôles structurels du socle MVP.04 (Python standard, sans GDevelop).

Exécution à la racine du dépôt : python -B -m unittest discover -s tests -p "test_mvp04_static.py" -v
Ces contrôles ne simulent ni la physique ni le rendu du moteur.
"""
import itertools
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "game"

def read(path):
    return json.loads((GAME / path).read_text(encoding="utf-8-sig"))

def objects(data):
    return {obj["name"]: obj for obj in data["objects"]}

def variables(obj):
    return {var["name"]: var["value"] for var in obj["variables"]}

def group(data, name):
    return next(x for x in data["events"] if x.get("name") == name)

def walk(events):
    for event in events:
        yield event
        yield from walk(event.get("events", []))

def typ(a):
    return a["type"]["value"]

def condition(t, params, inverted=False):
    return {"type": {"value": t, **({"inverted": True} if inverted else {})}, "parameters": params}

class TestMVP04(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.itr = objects(cls.project)["Itri"]
        cls.dj = read("layouts/djurdjura.json")
        cls.power = read("externalEvents/powerevents.json")
        cls.player = read("externalEvents/playerevents.json")
        cls.collect = read("externalEvents/collectibleevents.json")

    def test_01_jsons_and_split_references(self):
        for path in GAME.rglob("*.json"):
            if "assets" not in path.parts:
                json.loads(path.read_text(encoding="utf-8-sig"))
        for key in ("layouts", "externalEvents", "eventsFunctionsExtensions"):
            for entry in self.project.get(key, []):
                if entry.get("__REFERENCE_TO_SPLIT_OBJECT"):
                    target = GAME / (entry["referenceTo"].lstrip("/") + ".json")
                    self.assertTrue(target.is_file(), target)

    def test_02_registered_resources(self):
        resources = self.project["resources"]["resources"]
        names = {r["name"] for r in resources}
        self.assertEqual(len(names), len(resources))
        for resource in resources:
            self.assertTrue((GAME / resource["file"]).is_file(), resource["file"])
        for scene_path in (GAME / "layouts").glob("*.json"):
            scene = json.loads(scene_path.read_text(encoding="utf-8-sig"))
            for obj in self.project["objects"] + scene["objects"]:
                for anim in obj.get("animations", []):
                    for direction in anim["directions"]:
                        for sprite in direction["sprites"]:
                            self.assertIn(sprite["image"], names)

    def test_03_scene_objects_and_links(self):
        ext = {read(str(p.relative_to(GAME)))["name"] for p in (GAME / "externalEvents").glob("*.json")}
        for path in (GAME / "layouts").glob("*.json"):
            scene = read(str(path.relative_to(GAME)))
            available = set(objects(self.project)) | set(objects(scene))
            for instance in scene["instances"]:
                self.assertIn(instance["name"], available)
            for g in scene.get("objectsGroups", []):
                for member in g["objects"]:
                    self.assertIn(member["name"], available)
            for event in walk(scene["events"]):
                if event["type"] == "BuiltinCommonInstructions::Link":
                    self.assertIn(event["target"], ext)

    def test_04_dash_and_jump_values(self):
        v = variables(self.itr)
        self.assertEqual((v["DashSpeed"], v["DashDuration"], v["DashCooldown"]), (950, .32, 1.2))
        self.assertFalse(v["DashActive"])
        platform = next(b for b in self.itr["behaviors"] if b["name"] == "PlatformerObject")
        self.assertEqual((platform["jumpSpeed"], platform["jumpSustainTime"], platform["gravity"], platform["maxSpeed"]), (835, .13, 1500, 300))
        anim = next(a for a in self.itr["animations"] if a["name"] == "Dash")["directions"][0]
        self.assertEqual(len(anim["sprites"]), 2)
        self.assertEqual(anim["timeBetweenFrames"], .16)

    def test_05_wind_and_bridge_preserved(self):
        stone = objects(self.project)["RestorationStone"]
        self.assertFalse(variables(stone)["UnlocksWind"])
        self.assertFalse(variables(objects(self.dj)["RestorationBridge"])["UnlocksWind"])
        special = next(i for i in self.dj["instances"] if i["name"] == "RestorationStone")
        self.assertTrue(variables({"variables": special["initialVariables"]})["UnlocksWind"])
        names = [e.get("name") for e in self.dj["events"]]
        self.assertIn("Bridge — Capture Inactive Geometry", names)
        self.assertIn("Bridge — Align Restored Geometry", names)
        restoration = group(self.power, "Power — Restoration")["events"][0]
        self.assertIn(condition("BooleanObjectVariable", ["RestorableObjects", "Restored", "False", ""]), restoration["conditions"])
        self.assertFalse(any("FragmentsCollected" in str(c) for c in restoration["conditions"]))

    def test_06_dash_damage_gate(self):
        event = next(e for e in group(self.player, "Player — Health & Damage")["events"] if any(typ(a) == "SetNumberVariable" and "Health - DamageRequest" in str(a) for a in e["actions"]))
        # Évaluer les deux OR de la règle sur les diverses combinaisons de flags.
        gates = [c for c in event["conditions"] if typ(c) == "BuiltinCommonInstructions::Or"]
        self.assertEqual(len(gates), 2)
        def evaluate(c, inv, fall, active, dash_state, expired):
            params = c["parameters"]; t = typ(c)
            if t == "BooleanVariable": self.assertEqual(params[:2], ["FallRequested", "True"]); result = fall
            elif t == "BooleanObjectVariable":
                self.assertEqual(params[0], "Itri")
                self.assertEqual(params[2], "False")
                result = not (inv if params[1] == "Invulnerable" else active)
                self.assertIn(params[1], ("Invulnerable", "DashActive"))
            elif t == "VarObjetTxt":
                self.assertEqual(params, ["Itri", "State", "=", '"Dash"']); result = dash_state
            elif t == "CompareObjectTimer":
                self.assertEqual(params, ["Itri", '"dash_duration"', ">=", "Itri.Variable(DashDuration)"]); result = expired
            else: self.fail(t)
            return not result if c["type"].get("inverted") else result
        for combo in itertools.product([False, True], repeat=5):
            inv, fall, active, dash_state, expired = combo
            observed = all(any(evaluate(c, *combo) for c in gate["subInstructions"]) for gate in gates)
            expected = fall or (not inv and (not active or not dash_state or expired))
            self.assertEqual(observed, expected, combo)

    def test_07_dash_exit_and_defeat_cleanup(self):
        events = group(self.power, "Power — Dash")["events"]
        cleanup = next(e for e in events if any(typ(a) == "PlatformBehavior::MaxSpeed" and "NormalMaxSpeed" in str(a) for a in e["actions"]))
        self.assertTrue(any(typ(a) == "SetObjectVariableAsBoolean" and a["parameters"] == ["Itri", "DashActive", "False"] for a in cleanup["actions"]))
        end = next(e for e in events if condition("StringVariable", ["GameState", "=", '"Defeat"']) in e["conditions"])
        self.assertIn(condition("SetObjectVariableAsBoolean", ["Itri", "DashActive", "False"]), end["actions"])
        self.assertIn(condition("Delete", ["AncestralWind", ""]), end["actions"])
        self.assertFalse(any(typ(a) == "ActivateBehavior" for a in end["actions"]))

    def test_08_five_collectible_routes(self):
        routes = [e for e in walk(self.collect["events"]) if any(typ(a) == "Create" and a["parameters"][1] == "CollectionEffect" for a in e.get("actions", []))]
        self.assertEqual(len(routes), 5)
        expected_scale = condition("Tween::TweenBehavior::AddObjectScaleTween3", ["CollectionEffect", "Tween", '"collection_expand"', "0.17578125", '"easeOutQuad"', "0.16", "no", "yes"])
        expected_fade = condition("Tween::TweenBehavior::AddObjectOpacityTween3", ["CollectionEffect", "Tween", "Opacity", '"collection_fade"', "0", '"linear"', "0.16", "no"])
        for e in routes:
            self.assertIn(expected_scale, e["actions"])
            self.assertIn(expected_fade, e["actions"])
            self.assertIn(condition("ResetObjectTimer", ["CollectionEffect", '"collection_fx"']), e["actions"])
            self.assertTrue(any(typ(a) == "Delete" and a["parameters"][0] in ("MemoryFragment", "GrimoirePage", "HealthTalisman") for a in e["actions"]))

    def test_09_effect_lifetime(self):
        effect = objects(self.project)["CollectionEffect"]
        self.assertIn({"name": "Tween", "type": "Tween::TweenBehavior"}, effect["behaviors"])
        self.assertEqual(len(effect["animations"][0]["directions"][0]["sprites"]), 1)
        expiration = group(self.collect, "Collectible — Effects")["events"][0]
        self.assertIn(condition("StringVariable", ["GameState", "=", '"Playing"']), expiration["conditions"])
        self.assertIn(condition("CompareObjectTimer", ["CollectionEffect", '"collection_fx"', ">=", "0.16"]), expiration["conditions"])
        self.assertIn(condition("Delete", ["CollectionEffect", ""]), expiration["actions"])

    def test_10_chapter_contracts(self):
        for filename, seconds in (("djurdjura", 300), ("tassili", 420), ("citadelle", 540)):
            scene = read(f"layouts/{filename}.json")
            self.assertEqual(variables(scene)["TimeLimit"], seconds)
        self.assertEqual(variables(self.dj)["FragmentsRequired"], 3)
        self.assertEqual(variables(self.dj)["NextScene"], "Tassili")
        self.assertEqual(len([e for e in self.dj["events"] if e.get("target")]), 10)

if __name__ == "__main__":
    unittest.main()
