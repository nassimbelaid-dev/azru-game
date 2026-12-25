"""MVP.05.07 – placement et contrats statiques de progression.
Ces contrôles valident les données et règles, pas l'exécution de GDevelop.
"""
import unittest

from test_mvp05_terrain_static import read, polygons, bounds, close


def group(data, name):
    return next(g for g in data["events"] if g.get("name") == name)


def walk(events):
    for event in events:
        yield event
        yield from walk(event.get("events", []))


def contains(event, field, t, params):
    return any(i["type"]["value"] == t and i["parameters"] == params
               for i in event.get(field, []))


class TestMVP0507Collectibles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project=read("AZRU.json")
        cls.scene=read("layouts/djurdjura.json")
        cls.collect=read("externalEvents/collectibleevents.json")
        cls.progress=read("externalEvents/progressionevents.json")
        cls.player=read("externalEvents/playerevents.json")
        cls.score=read("externalEvents/scoreevents.json")
        cls.session=read("externalEvents/gamesessionevents.json")
        cls.objects={o["name"]:o for o in cls.project["objects"]+cls.scene["objects"]}
        cls.instances=cls.scene["instances"]
        cls.scenevars={v["name"]:v["value"] for v in cls.scene["variables"]}
        cls.globals={v["name"]:v["value"] for v in cls.project["variables"]}

    def named(self,name):
        return sorted((i for i in self.instances if i["name"]==name),key=lambda i:i["x"])

    def objvars(self,i):
        v={v["name"]:v["value"] for v in self.objects[i["name"]]["variables"]}
        v.update({v["name"]:v["value"] for v in i["initialVariables"]})
        return v

    def rect(self,i):
        return bounds(polygons(i,self.objects[i["name"]])[0])

    def player_at(self,x,y):
        i=dict(self.named("Itri")[0],x=x,y=y)
        return self.rect(i)

    @staticmethod
    def overlaps(a,b):
        return a[0]<b[1] and a[1]>b[0] and a[2]<b[3] and a[3]>b[2]

    def test_01_exact_validated_collectible_positions(self):
        for name,positions in (
            ("MemoryFragment",[(2900,280),(9580,205),(12740,195)]),
            ("GrimoirePage",[(12020,225)]),
            ("HealthTalisman",[(3400,530),(11690,515)]),
        ):
            self.assertEqual([(i["x"],i["y"]) for i in self.named(name)],positions)
            for i in self.named(name):
                self.assertTrue(i["customSize"])
                self.assertEqual(i["width"],i["height"])
                self.assertEqual(i["layer"],"")
                self.assertGreater(i["zOrder"],self.named("Itri")[0]["zOrder"])
        self.assertEqual(self.scenevars["FragmentsRequired"],3)
        self.assertEqual(self.scenevars["FragmentsCollected"],0)

    def test_02_fragments_require_vertical_movement_and_overlap_player_on_platform(self):
        platforms=[self.rect(i) for i in self.named("JumpThroughPlatform")]
        ground=[self.rect(i) for i in self.named("GroundSprite")]
        for i,y in zip(self.named("MemoryFragment"),(410,325,315)):
            x=i["x"]
            r=self.rect(i)
            self.assertTrue(any(l<x<right and close(t,y) for l,right,t,b in platforms))
            self.assertLess(r[3],y)
            self.assertTrue(self.overlaps(r,self.player_at(x,y)))
            surface=next(t for l,right,t,b in ground if l<=x<right)
            self.assertFalse(self.overlaps(r,self.player_at(x,surface)),
                             (x,"fragment collectable by running on the ground"))

    def test_03_platform_stairs_for_higher_fragments_and_optional_page(self):
        p=[self.rect(i) for i in self.named("JumpThroughPlatform")]
        # Geometry only; actual jump and Dash are validated manually.
        for start,end,ground_y in ((1,2,575),(3,4,535),(5,6,575)):
            low,high=p[start],p[end]
            self.assertGreater(ground_y-low[2],0)
            self.assertLessEqual(ground_y-low[2],140.001)
            self.assertGreater(low[2]-high[2],0)
            self.assertLessEqual(low[2]-high[2],125.001)
            self.assertLessEqual(max(0,high[0]-low[1]),125.001)
        page=self.named("GrimoirePage")[0]
        self.assertEqual(self.objvars(page)["MemoryChapter"],"Djurdjura")
        self.assertTrue(self.overlaps(self.rect(page),self.player_at(page["x"],315)))
        self.assertFalse(self.overlaps(self.rect(page),self.player_at(page["x"],605)))

    def test_04_talismans_on_main_path_and_not_consumed_at_full_health(self):
        ground=[self.rect(i) for i in self.named("GroundSprite")]
        for i in self.named("HealthTalisman"):
            self.assertEqual(self.objvars(i)["HealAmount"],1)
            surface=next(t for l,r,t,b in ground if l<=i["x"]<r)
            self.assertTrue(self.overlaps(self.rect(i),self.player_at(i["x"],surface)))
        heal=group(self.collect,"Collectible — Health Talismans")["events"][0]
        self.assertTrue(contains(heal,"conditions","BuiltinCommonInstructions::CompareNumbers",
                                 ["Health + HealRequest","<","MaxHealth"]))
        self.assertTrue(contains(heal,"actions","SetNumberVariable",
                                 ["HealRequest","+","HealthTalisman.Variable(HealAmount)"]))
        self.assertTrue(contains(heal,"actions","Delete",["HealthTalisman",""]))

    def test_05_fragment_and_page_rewards_and_one_time_collection(self):
        for i in self.named("MemoryFragment"):
            self.assertEqual(self.objvars(i)["ScoreValue"],100)
        fragments=group(self.collect,"Collectible — Memory Fragments")["events"][0]
        self.assertTrue(contains(fragments,"conditions","CollisionNP",["MemoryFragment","Itri","","","no"]))
        self.assertTrue(contains(fragments,"actions","SetNumberVariable",["FragmentsCollected","+","1"]))
        self.assertTrue(contains(fragments,"actions","SetNumberVariable",["Score","+","MemoryFragment.Variable(ScoreValue)"]))
        self.assertTrue(contains(fragments,"actions","Delete",["MemoryFragment",""]))
        page=next(e for e in walk(group(self.collect,"Collectible — Grimoire Pages")["events"])
                  if contains(e,"actions","SetBooleanVariable",["MemoryDjurdjura","True",""]))
        self.assertTrue(contains(page,"conditions","BooleanVariable",["MemoryDjurdjura","False",""]))
        self.assertTrue(contains(page,"actions","SetNumberVariable",["Score","+","150"]))
        self.assertTrue(contains(page,"actions","Delete",["GrimoirePage",""]))

    def test_06_portal_requires_fragments_no_optional_collectible_and_leads_to_tassili(self):
        e=group(self.progress,"Progression — Chapter Transition")["events"][0]
        self.assertTrue(contains(e,"conditions","NumberVariable",["FragmentsCollected",">=","FragmentsRequired"]))
        self.assertTrue(contains(e,"conditions","KeyFromTextJustPressed",["",'"e"']))
        self.assertTrue(contains(e,"conditions","CollisionNP",["Portal","Itri","","","no"]))
        self.assertFalse(any("MemoryDjurdjura" in str(c) or "HealthTalisman" in str(c)
                             for c in e["conditions"]))
        self.assertTrue(contains(e,"actions","SetNumberVariable",["Score","+","floor(max(0, TimeRemaining))"]))
        self.assertTrue(any(contains(c,"actions","Scene",["","NextScene","no"]) for c in e["events"]))
        self.assertEqual(self.scenevars["NextScene"],"Tassili")
        self.assertEqual(read("layouts/tassili.json")["name"],"Tassili")

    def test_07_respawn_preserves_progress_and_next_chapter_resets_local_fragments(self):
        for name in ("Score","Health","WindUnlocked","MemoryDjurdjura"):
            self.assertIn(name,self.globals)
        respawn=group(self.player,"Player — Respawn")["events"]
        persistent={"Score","Health","WindUnlocked","MemoryDjurdjura","FragmentsCollected","TimeRemaining"}
        for e in walk(respawn):
            for a in e.get("actions",[]):
                self.assertFalse(persistent.intersection(a["parameters"]))
                self.assertNotEqual(a["type"]["value"],"Scene")
        init=group(self.session,"Game Session — Chapter Initialization")["events"][0]
        self.assertTrue(contains(init,"actions","SetNumberVariable",["FragmentsCollected","=","0"]))
        resets=group(self.score,"Score — New Run Initialization")["events"]
        newrun=next(e for e in resets if contains(e,"actions","SetNumberVariable",["Score","=","0"]))
        self.assertTrue(contains(newrun,"conditions","BuiltinCommonInstructions::CompareStrings",
                                 ["CurrentSceneName()","=",'"Prologue"']))


if __name__=="__main__":
    unittest.main()
