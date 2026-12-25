"""MVP.05.08 — contrôles statiques du tutoriel contextuel.
Ne mesure pas la lisibilité ou l'exécution réelle du moteur.
"""
import unittest

from test_mvp05_terrain_static import read, GAME


def group(data,name):
    return next(g for g in data["events"] if g.get("name")==name)


def has(event,field,t,params,inverted=False):
    return any(i["type"]["value"]==t and i["parameters"]==params
               and bool(i["type"].get("inverted"))==inverted for i in event.get(field,[]))


def walk(events):
    for e in events:
        yield e
        yield from walk(e.get("events",[]))


class TestMVP0508Tutorial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project=read("AZRU.json")
        cls.scene=read("layouts/djurdjura.json")
        cls.objects={o["name"]:o for o in cls.scene["objects"]}
        cls.instances={i["name"]:i for i in cls.scene["instances"]
                       if i["name"].startswith("Tutorial") or i["name"]=="TafsutGuide"}
        cls.context=group(cls.scene,"Tutorial — Contextual messages")
        cls.display=group(cls.scene,"Tutorial — Display")
        cls.stages=cls.context["events"][1]["events"]
        cls.ui=("TutorialPanel","TutorialPortrait","TutorialSpeaker","TutorialText")

    def test_01_existing_art_guide_and_animated_portrait(self):
        resources={r["name"]:r["file"] for r in self.project["resources"]["resources"]}
        expected=[f"assets/characters/tafsut/idle/tafsut_idle_{i:02}.png" for i in range(1,5)]
        for n in ("TafsutGuide","TutorialPortrait"):
            o=self.objects[n]
            d=o["animations"][0]["directions"][0]
            self.assertTrue(d["looping"])
            self.assertEqual([s["image"] for s in d["sprites"]],expected)
            self.assertEqual(o["behaviors"],[])
        for path in expected+["assets/ui/dialogue/dialogue_panel.png"]:
            self.assertIn(path,resources)
            self.assertTrue((GAME/resources[path]).is_file())
        self.assertEqual(self.instances["TafsutGuide"]["layer"],"")
        self.assertTrue(320<self.instances["TafsutGuide"]["x"]<820)
        self.assertEqual(self.instances["TafsutGuide"]["width"],84)
        for g in self.scene["objectsGroups"]:
            self.assertNotIn("TafsutGuide",[o["name"] for o in g["objects"]])

    def test_02_contextual_hints_introduce_all_seven_commands(self):
        messages=[e["actions"][0]["parameters"][-1] for e in self.stages]
        self.assertEqual(len(messages),16)
        combined=" ".join(messages)
        for command in ("← / →","Espace","F :","E près","Maj (Shift)","G :","Échap"):
            self.assertIn(command,combined)
        for e in self.stages:
            self.assertTrue(any(c["type"]["value"]=="BuiltinCommonInstructions::CompareNumbers"
                                and c["parameters"][:2]==["Itri.X()",">="]
                                for c in e["conditions"]))
            self.assertTrue(any(c["type"]["value"]=="BuiltinCommonInstructions::CompareNumbers"
                                and c["parameters"][:2]==["Itri.X()","<"]
                                for c in e["conditions"]))
            self.assertEqual(e["actions"][0]["parameters"][:2],["TutorialHint","="])
            self.assertIn("NewLine()",e["actions"][0]["parameters"][-1])

    def test_03_hints_follow_unlock_bridge_guard_and_portal_progress(self):
        def entry(text):
            return next(e for e in self.stages if text in e["actions"][0]["parameters"][-1])
        self.assertTrue(has(entry("pouvoir du vent"),"conditions","BooleanVariable",["WindUnlocked","False",""]))
        self.assertTrue(has(entry("Maj (Shift)"),"conditions","BooleanVariable",["WindUnlocked","True",""]))
        self.assertTrue(has(entry("près du pont"),"conditions","BooleanObjectVariable",["RestorationBridge","Restored","False",""]))
        self.assertTrue(has(entry("attaquer le gardien"),"conditions","VarObjet",["StoneGuardian","EnemyHealth",">","0"]))
        self.assertTrue(has(entry("Souvenir retrouvé"),"conditions","BooleanVariable",["MemoryDjurdjura","True",""]))
        self.assertTrue(has(entry("Portail scellé"),"conditions","NumberVariable",["FragmentsCollected","<","FragmentsRequired"]))
        self.assertTrue(has(entry("Tassili t'attend"),"conditions","NumberVariable",["FragmentsCollected",">=","FragmentsRequired"]))

    def test_04_inactive_state_or_debug_probe_hides_the_hint(self):
        reset,compute=self.context["events"]
        self.assertEqual(reset["conditions"],[])
        self.assertTrue(has(reset,"actions","SetStringVariable",["TutorialHint","=",'""']))
        self.assertTrue(has(compute,"conditions","StringVariable",["GameState","=",'"Playing"']))
        self.assertTrue(has(compute,"conditions","NumberVariable",["TerrainProbeEnabled","=","0"]))
        show,hide=self.display["events"]
        self.assertTrue(has(show,"conditions","StringVariable",["TutorialHint","=",'""'],True))
        self.assertTrue(has(hide,"conditions","StringVariable",["TutorialHint","=",'""']))
        for n in self.ui:
            self.assertTrue(has(show,"actions","Show",[n,""]))
            self.assertTrue(has(hide,"actions","Hide",[n]))

    def test_05_ui_is_anchored_and_outside_gameplay_groups(self):
        show=self.display["events"][0]
        panel=self.instances["TutorialPanel"]
        self.assertAlmostEqual(panel["width"]/panel["height"],3)
        for n in self.ui:
            self.assertEqual(self.instances[n]["layer"],"UI")
            self.assertGreater(self.instances[n]["zOrder"],102)
        self.assertTrue(has(show,"actions","SetXY",[
            "TutorialPanel","=",'CameraCenterX("UI",0) + CameraWidth("UI",0)/2 - 624',
            "=",'CameraCenterY("UI",0) - CameraHeight("UI",0)/2 - 35 + 110 * min(1, max(0, ceil((1170 - CameraWidth("UI",0))/1170)))']))
        self.assertTrue(has(show,"actions","TextContainerCapability::TextContainerBehavior::SetValue",
                            ["TutorialText","Text","=","TutorialHint"]))
        self.assertEqual(self.objects["TutorialText"]["characterSize"],20)
        self.assertTrue(all(set(self.ui).isdisjoint(o["name"] for o in g["objects"])
                            for g in self.scene["objectsGroups"]))

    def test_06_tutorial_does_not_gate_controls_change_game_state_or_time(self):
        allowed={"SetStringVariable","SetXY","TextContainerCapability::TextContainerBehavior::SetValue","Show","Hide"}
        for e in walk([self.context,self.display]):
            for a in e.get("actions",[]):
                t=a["type"]["value"]
                self.assertIn(t,allowed)
                if t=="SetStringVariable":self.assertEqual(a["parameters"][0],"TutorialHint")
                elif t in ("SetXY","Show","Hide","TextContainerCapability::TextContainerBehavior::SetValue"):
                    self.assertIn(a["parameters"][0],self.ui)
        names=[e.get("name",e.get("target")) for e in self.scene["events"]]
        self.assertLess(names.index("PowerEvents"),names.index("Tutorial — Contextual messages"))
        self.assertLess(names.index("Terrain — Temporary Jump Measurement"),names.index("Tutorial — Contextual messages"))
        self.assertLess(names.index("Tutorial — Contextual messages"),names.index("Tutorial — Display"))


if __name__=="__main__":
    unittest.main()
