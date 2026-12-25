"""MVP.05.06 — contrôles statiques des ennemis et des dangers.
Ces contrôles ne simulent ni le moteur GDevelop, ni les combats, ni les sauts.
"""
import math
import unittest

from test_mvp05_terrain_static import read, polygons, bounds, png_size, GAME


def group(data, name):
    return next(g for g in data["events"] if g.get("name") == name)


def walk(events):
    for e in events:
        yield e
        yield from walk(e.get("events", []))


def contains(event, field, t, params):
    return any(i["type"]["value"] == t and i["parameters"] == params
               for i in event.get(field, []))


class TestMVP0506Enemies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = read("AZRU.json")
        cls.scene = read("layouts/djurdjura.json")
        cls.enemy = read("externalEvents/enemyevents.json")
        cls.hazard = read("externalEvents/hazardevents.json")
        cls.combat = read("externalEvents/combatevents.json")
        cls.objects = {o["name"]: o for o in cls.project["objects"] + cls.scene["objects"]}
        cls.instances = cls.scene["instances"]
        cls.rotors = sorted((i for i in cls.instances if i["name"] == "CorruptedRotor"),
                            key=lambda i: i["x"])
        cls.guard = next(i for i in cls.instances if i["name"] == "StoneGuardian")

    def named(self, name):
        return [i for i in self.instances if i["name"] == name]

    def objvars(self, instance):
        d = {v["name"]: v["value"] for v in self.objects[instance["name"]]["variables"]}
        d.update({v["name"]: v["value"] for v in instance["initialVariables"]})
        return d

    def test_01_revised_chapter_composition(self):
        self.assertEqual([(i["x"],i["y"]) for i in self.rotors], [(2100,535),(11050,470)])
        self.assertEqual([(i["x"],i["y"]) for i in self.named("StoneGuardian")], [(12200,605)])
        for name in ("FlyingSpirit","CorruptedOrb","CorruptionWave"):
            self.assertEqual(self.named(name), [])
            self.assertIn(name, self.objects)  # available for the next chapters
        for i in self.rotors+[self.guard]:
            self.assertEqual(i["layer"], "")
            self.assertTrue(i["customSize"])
        self.assertLess(self.rotors[0]["x"],4000)
        self.assertGreater(self.rotors[1]["x"],9800)
        self.assertGreater(self.guard["x"],self.rotors[1]["x"])

    def test_02_rotors_gradual_and_octagonal_collision(self):
        self.assertEqual([i["width"] for i in self.rotors],[95,115])
        self.assertLess(self.rotors[0]["width"],self.rotors[1]["width"])
        self.assertLess(self.objvars(self.rotors[0])["RotationSpeed"],self.objvars(self.rotors[1])["RotationSpeed"])
        sprite=self.objects["CorruptedRotor"]["animations"][0]["directions"][0]["sprites"][0]
        mask=sprite["customCollisionMask"][0]
        self.assertEqual(len(mask),8)
        radius=max(math.hypot(v["x"]-627,v["y"]-627) for v in mask)
        self.assertLess(radius,555)
        for i,ground_y in zip(self.rotors,(600,535)):
            self.assertEqual(i["width"],i["height"])
            self.assertEqual(self.objvars(i)["HazardDamage"],1)
            scaled_radius=radius*i["width"]/1254
            self.assertLess(i["y"]+scaled_radius,ground_y)
            # Position et encombrement seulement : portée réelle à tester dans GDevelop.
            self.assertLess(ground_y-(i["y"]-scaled_radius),145)

    def test_03_guard_autonomous_and_patrol_on_continuous_ground(self):
        definition=self.objects["StoneGuardian"]
        behavior=next(b for b in definition["behaviors"] if b["name"]=="PlatformerObject")
        self.assertIs(behavior["ignoreDefaultControls"],True)
        v=self.objvars(self.guard)
        self.assertEqual((v["EnemyHealth"],v["ContactDamage"],v["PatrolRange"],v["PatrolSpeed"]), (4,1,120,110))
        surface=next(i for i in self.named("GroundSprite") if i["x"]==11650)
        l,r,t,b=bounds(polygons(surface,self.objects["GroundSprite"])[0])
        self.assertAlmostEqual(t,self.guard["y"],places=3)
        gl,gr,gt,gb=bounds(polygons(self.guard,definition)[0])
        self.assertAlmostEqual(gb,t,places=3)
        # A 20 px reserve after the collision mask and patrol range.
        self.assertGreater(gl-v["PatrolRange"],l+20)
        self.assertLess(gr+v["PatrolRange"],r-20)
        self.assertTrue(any(contains(e,"actions","PlatformBehavior::SimulateLeftKey",
                                     ["StoneGuardian","PlatformerObject"])
                            for e in walk(group(self.enemy,"Enemy — Patrol")["events"])))
        self.assertTrue(any(contains(e,"actions","PlatformBehavior::SimulateRightKey",
                                     ["StoneGuardian","PlatformerObject"])
                            for e in walk(group(self.enemy,"Enemy — Patrol")["events"])))

    def test_04_guard_feet_and_collision_stable_between_animations(self):
        definition=self.objects["StoneGuardian"]
        for a in definition["animations"]:
            for d in a["directions"]:
                for sp in d["sprites"]:
                    w,h=png_size(GAME/sp["image"])
                    o=sp["originPoint"]
                    self.assertAlmostEqual(o["x"],w/2)
                    self.assertLess(h-o["y"],20)
                    c=sp["centerPoint"]
                    self.assertEqual((c["x"]-o["x"],c["y"]-o["y"]),(0,-260))
                    relative=[(v["x"]-o["x"],v["y"]-o["y"]) for v in sp["customCollisionMask"][0]]
                    self.assertEqual(relative,[(-69.75,-482.5),(69.75,-482.5),(69.75,0),(-69.75,0)])
                    self.assertTrue(all(0<=v["x"]<=w and 0<=v["y"]<=h
                                        for v in sp["customCollisionMask"][0]))

    def test_05_contacts_use_existing_damage_pipeline_and_attack(self):
        enemy_contact=group(self.enemy,"Enemy — Contact Damage")["events"][0]
        self.assertTrue(contains(enemy_contact,"conditions","CollisionNP",["Enemies","Itri","","","no"]))
        self.assertTrue(contains(enemy_contact,"actions","SetNumberVariable",
                                 ["DamageRequest","=","max(DamageRequest, Enemies.Variable(ContactDamage))"]))
        hazard_contact=group(self.hazard,"Hazard — Contact Damage")["events"][0]
        self.assertTrue(contains(hazard_contact,"conditions","CollisionNP",["Hazards","Itri","","","no"]))
        self.assertTrue(contains(hazard_contact,"actions","SetNumberVariable",
                                 ["DamageRequest","=","max(DamageRequest, Hazards.Variable(HazardDamage))"]))
        self.assertTrue(any(contains(e,"actions","SetNumberObjectVariable",["Enemies","EnemyHealth","-","1"])
                            for e in walk(group(self.combat,"Combat — Attack")["events"])))

    def test_06_purification_retains_single_reward_and_existing_groups(self):
        g=group(self.enemy,"Enemy — Purification")
        reward=next(e for e in walk(g["events"]) if contains(e,"actions","SetNumberVariable",["Score","+","100"]))
        self.assertTrue(contains(reward,"conditions","AnimatableCapability::AnimatableBehavior::HasAnimationEnded",
                                 ["Enemies","Animation"]))
        self.assertTrue(contains(reward,"actions","Delete",["Enemies",""]))
        groups={g["name"]:{o["name"] for o in g["objects"]} for g in self.scene["objectsGroups"]}
        self.assertIn("StoneGuardian",groups["Enemies"])
        self.assertIn("CorruptedRotor",groups["Hazards"])
        self.assertIn("FlyingSpirit",groups["Enemies"])
        self.assertTrue({"CorruptedOrb","CorruptionWave"}.issubset(groups["Hazards"]))


    def test_07_transition_decor_keeps_wind_stone_clear(self):
        reserved={"DjurdjuraBrokenColumn","DjurdjuraAncientColumn"}
        self.assertTrue(reserved.isdisjoint(self.objects))
        self.assertTrue(reserved.isdisjoint(i["name"] for i in self.instances))
        self.assertEqual(len(self.named("RestorationStone")),1)
        houses=self.named("DjurdjuraKabyleHouse")
        sanctuaries=self.named("DjurdjuraSanctuary")
        self.assertEqual(len(houses),9)
        self.assertEqual(len(sanctuaries),3)
        self.assertFalse(any(4650<=i["x"]<=5300 for i in sanctuaries))
        self.assertTrue(all(self.objects[i["name"]]["behaviors"]==[]
                            for i in houses+sanctuaries))
        # Keep the assets registered for future Citadelle construction.
        resources={r["file"] for r in self.project["resources"]["resources"]}
        for path in ("assets/environments/citadelle/decorations/broken_column.png",
                     "assets/environments/citadelle/decorations/ancient_column.png"):
            self.assertIn(path,resources)
        self.assertGreaterEqual(sum(4200<=i["x"]<=5650
                                    for i in self.named("DjurdjuraFerns")),10)


if __name__ == "__main__":
    unittest.main()
