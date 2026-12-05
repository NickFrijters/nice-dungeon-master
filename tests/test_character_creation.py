"""Create a character: the browser's step-by-step screen. The builder turns choices into a legal sheet (racial or
background increases, HP, AC, skills, attacks), the display writes it to the party and the roster, and tells the DM
what is left to finish. 'Describe it' hands a description to the DM instead."""
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
DISPLAY = REPO / "skills" / "dnd" / "display"
SCRIPTS = REPO / "skills" / "dnd" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import character_builder as cb  # noqa: E402
import party  # noqa: E402


def choices(**kw):
    base = {"name": "Thora Ironfist", "player": "Nick", "class": "cleric", "race": "dwarf",
            "background": "acolyte", "method": "standard", "scores": cb.recommended_scores("cleric"),
            "skills": ["Medicine", "History"], "experience": "New"}
    base.update(kw)
    return base


class BuilderTest(unittest.TestCase):
    def test_options_cover_every_class_race_and_background(self):
        o = cb.options("2014")
        self.assertEqual(len(o["classes"]), 12)
        self.assertEqual({r["key"] for r in o["races"]}, set(cb.RACES_2014))
        self.assertIn("folk-hero", {b["key"] for b in o["backgrounds"]})
        self.assertTrue(o["spells"]["wizard"])
        o24 = cb.options("2024")
        self.assertEqual(o24["ruleset"], "2024")
        self.assertTrue(all(r["bonus"] == {} for r in o24["races"]))
        self.assertEqual({b["key"] for b in o24["backgrounds"]}, {"acolyte", "criminal", "sage", "soldier"})

    def test_every_class_kit_exists_in_the_srd(self):
        srd = {e["index"] for e in cb._srd()["equipment"]}
        for key, c in cb.CLASSES.items():
            for idx, _ in c["weapons"]:
                self.assertIn(idx, srd, key)
            if c["armor"] != "none":
                self.assertIn(c["armor"], srd, key)

    def test_hill_dwarf_cleric_numbers(self):
        b = cb.build(choices())
        self.assertEqual(b["scores"]["CON"], 16)          # 14 + 2 dwarf
        self.assertEqual(b["scores"]["WIS"], 16)          # 15 + 1 hill dwarf
        self.assertEqual(b["hp"], 8 + 3 + 1)              # d8 + CON + Dwarven Toughness
        self.assertEqual(b["ac"], 14 + 1 + 2)             # scale mail + DEX (max 2) + shield
        self.assertEqual(b["skills"], ["History", "Insight", "Medicine", "Religion"])
        self.assertEqual(b["spell_dc"], 13)
        self.assertIn("Spells: the DM picks them with you", b["to_choose"])

    def test_every_class_builds_with_its_recommended_choices(self):
        for key, c in cb.CLASSES.items():
            bgs = [k for k, v in cb.BACKGROUNDS_2014.items() if not set(v[0]) & set(c["rec_skills"])]
            b = cb.build(choices(**{"class": key, "race": "human", "background": bgs[0],
                                    "scores": cb.recommended_scores(key), "skills": c["rec_skills"]}))
            self.assertGreater(b["hp"], 0)
            self.assertGreaterEqual(b["ac"], 10)
            self.assertTrue(b["attacks"], key)
            text = cb.render(b, "iron-vault", "2026-12-04")
            p = party.parse_character(text)
            self.assertEqual((p["hp"]["max"], p["ac"], p["level"]), (b["hp"], b["ac"], 1), key)

    def test_bad_choices_get_plain_messages(self):
        with self.assertRaisesRegex(ValueError, "name"):
            cb.build(choices(name=""))
        with self.assertRaisesRegex(ValueError, "standard array"):
            cb.build(choices(scores={**cb.recommended_scores("cleric"), "STR": 15}))
        with self.assertRaisesRegex(ValueError, "skills"):
            cb.build(choices(skills=["Stealth", "History"]))
        with self.assertRaisesRegex(ValueError, "points"):
            cb.build(choices(method="pointbuy", scores=dict.fromkeys(cb.STATS, 15)))
        with self.assertRaisesRegex(ValueError, "half-elf"):
            cb.build(choices(race="half-elf"))
        with self.assertRaisesRegex(ValueError, "ancestry"):
            cb.build(choices(race="dragonborn"))

    def test_half_elf_and_point_buy(self):
        scores = {"STR": 8, "DEX": 15, "CON": 14, "INT": 10, "WIS": 12, "CHA": 13}   # 27 points
        b = cb.build(choices(race="half-elf", method="pointbuy", scores=scores, half_elf=["DEX", "CON"]))
        self.assertEqual((b["scores"]["DEX"], b["scores"]["CON"], b["scores"]["CHA"]), (16, 15, 15))

    def test_2024_background_raises_scores_and_gives_a_feat(self):
        b = cb.build(choices(**{"class": "fighter", "race": "human", "background": "soldier",
                                "scores": cb.recommended_scores("fighter"), "skills": ["Perception", "Survival"],
                                "fighting_style": "Defense", "bg_asi": "STR=2,CON=1"}), "2024")
        self.assertEqual((b["scores"]["STR"], b["scores"]["CON"]), (17, 15))
        self.assertEqual(b["ac"], 16 + 2 + 1)            # chain mail + shield + Defense
        self.assertEqual(b["feat"], "Savage Attacker")
        with self.assertRaises(ValueError):
            cb.build(choices(**{"class": "fighter", "race": "human", "background": "soldier",
                                "scores": cb.recommended_scores("fighter"), "skills": ["Perception", "Survival"],
                                "bg_asi": "WIS=2,CON=1"}), "2024")

    def test_higher_level_uses_average_hp_and_leaves_choices_to_the_dm(self):
        b = cb.build(choices(**{"class": "fighter", "race": "human", "background": "sage", "level": 3,
                                "scores": cb.recommended_scores("fighter"), "skills": ["Athletics", "Perception"]}))
        con = (b["scores"]["CON"] - 10) // 2
        self.assertEqual(b["hp"], 10 + con + 2 * (6 + con))
        self.assertTrue(any("subclass" in x for x in b["to_choose"]))

    def test_chosen_spells_land_on_the_sheet(self):
        b = cb.build(choices(**{"class": "wizard", "race": "elf", "background": "sage",
                                "scores": cb.recommended_scores("wizard"), "skills": ["Investigation", "Medicine"],
                                "spells": ["Fire Bolt", "Light", "Mage Hand", "Magic Missile", "Shield"]}))
        text = cb.render(b, "", "")
        self.assertIn("Fire Bolt, Light, Mage Hand", text)
        self.assertIn("Magic Missile, Shield", text)

    def test_file_name_is_safe(self):
        self.assertEqual(cb.file_name("Thora Ironfist"), "Thora-Ironfist.md")
        self.assertEqual(cb.file_name("D'Artagnan Élan"), "DArtagnan-Elan.md")


class CreationRoutesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = root = Path(self.tmp.name)
        (root / "campaigns").mkdir()
        self._env = {k: os.environ.get(k) for k in ("DND_CAMPAIGN_ROOT", "DND_RUNTIME_DIR")}
        os.environ["DND_CAMPAIGN_ROOT"] = str(root)
        os.environ["DND_RUNTIME_DIR"] = str(root / ".runtime")
        sys.path.insert(0, str(DISPLAY))
        import paths
        import runtime_paths
        (root / ".runtime").mkdir(exist_ok=True)
        self._rt_patch = mock.patch.object(runtime_paths, "RT", str(root / ".runtime"))
        self._rt_patch.start()
        self._root_patch = mock.patch.object(paths, "_root", lambda: root)
        self._root_patch.start()
        spec = importlib.util.spec_from_file_location("display_app_create", DISPLAY / "dnd-display-app.py")
        self.mod = importlib.util.module_from_spec(spec)
        sys.modules["display_app_create"] = self.mod
        spec.loader.exec_module(self.mod)
        self.client = self.mod.app.test_client()
        assert str(root) in self.mod.QUEUE_FILE
        for camp, rs in (("iron-vault", "2014"), ("new-age", "2024")):
            d = root / "campaigns" / camp
            (d / "characters").mkdir(parents=True)
            (d / "state.md").write_text(f"# State\n**Ruleset:** {rs}\n", encoding="utf-8")
        (root / "characters").mkdir()

    def tearDown(self):
        self._root_patch.stop()
        self._rt_patch.stop()
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def queue(self):
        try:
            return Path(self.mod.QUEUE_FILE).read_text(encoding="utf-8").splitlines()
        except OSError:
            return []

    def test_page_and_options(self):
        page = self.client.get("/characters/new?campaign=iron-vault")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"Create a character", page.data)
        o = self.client.get("/characters/new/options?scope=new-age").get_json()
        self.assertEqual((o["scope"], o["ruleset"]), ("new-age", "2024"))
        self.assertIn("iron-vault", o["campaigns"])
        self.assertEqual(self.client.get("/characters/new/options?scope=nope").get_json()["scope"], "roster")
        self.assertIn(b"/characters/new", self.client.get("/characters").data)

    def test_preview_reports_the_first_problem(self):
        r = self.client.post("/characters/new/preview", json={**choices(), "scope": "iron-vault"})
        self.assertEqual(r.get_json()["sheet"]["hp"], 12)
        r = self.client.post("/characters/new/preview", json={**choices(), "scope": "iron-vault", "class": ""})
        self.assertEqual((r.status_code, r.get_json()["error"]), (400, "Pick a class."))

    def test_create_writes_party_and_roster_and_tells_the_dm(self):
        r = self.client.post("/characters/new", json={**choices(), "scope": "iron-vault"})
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.get_json()["file"], "Thora-Ironfist.md")
        sheet = self.root / "campaigns" / "iron-vault" / "characters" / "Thora-Ironfist.md"
        self.assertTrue(sheet.exists())
        self.assertTrue((self.root / "characters" / "Thora-Ironfist.md").exists())
        self.assertIn("**Campaign:** iron-vault", sheet.read_text(encoding="utf-8"))
        exp = json.loads((self.root / "campaigns" / "iron-vault" / "experience.json").read_text(encoding="utf-8"))
        self.assertEqual(exp, {"Thora-Ironfist": "New"})
        line = [x for x in self.queue() if x.startswith("[Menu]: character-created ")][-1]
        note = json.loads(line.split(" ", 2)[2])
        self.assertEqual((note["campaign"], note["file"]), ("iron-vault", "Thora-Ironfist.md"))
        listed = self.client.get("/characters/list").get_json()
        vault = next(c for c in listed["campaigns"] if c["campaign"] == "iron-vault")
        self.assertEqual(vault["characters"][0]["name"], "Thora Ironfist")
        again = self.client.post("/characters/new", json={**choices(), "scope": "iron-vault"})
        self.assertEqual(again.status_code, 409)

    def test_create_in_a_2024_campaign_uses_its_rules(self):
        body = {**choices(), "scope": "new-age", "class": "fighter", "race": "orc", "background": "soldier",
                "scores": cb.recommended_scores("fighter"), "skills": ["Perception", "Survival"], "bg_asi": "+1/+1/+1"}
        r = self.client.post("/characters/new", json=body)
        self.assertEqual(r.status_code, 200, r.data)
        text = (self.root / "campaigns" / "new-age" / "characters" / "Thora-Ironfist.md").read_text(encoding="utf-8")
        self.assertIn("**Ruleset:** 2024", text)
        self.assertIn("Origin feat: Savage Attacker", text)

    def test_roster_only(self):
        r = self.client.post("/characters/new", json={**choices(), "scope": "roster"})
        self.assertEqual(r.status_code, 200, r.data)
        self.assertTrue((self.root / "characters" / "Thora-Ironfist.md").exists())
        self.assertFalse(any((self.root / "campaigns").glob("*/characters/*.md")))

    def test_describe_hands_the_text_to_the_dm(self):
        r = self.client.post("/characters/describe", json={"scope": "iron-vault", "name": "", "level": 2,
                                                          "experience": "New",
                                                          "description": "A disgraced temple guard who talks her way out."})
        self.assertEqual(r.status_code, 200, r.data)
        line = [x for x in self.queue() if x.startswith("[Menu]: character-describe ")][-1]
        ask = json.loads(line.split(" ", 2)[2])
        self.assertEqual((ask["campaign"], ask["level"], ask["ruleset"]), ("iron-vault", 2, "2014"))
        self.assertEqual(len(line.splitlines()), 1)
        short = self.client.post("/characters/describe", json={"scope": "iron-vault", "description": "elf"})
        self.assertEqual(short.status_code, 400)

    def test_writes_need_the_token(self):
        with mock.patch.object(self.mod, "_token_ok", lambda: False):
            r = self.client.post("/characters/new", json={**choices(), "scope": "iron-vault"})
        self.assertEqual(r.status_code, 403)

    def test_the_dm_procedure_covers_both_lines(self):
        text = (REPO / "skills" / "dnd" / "SKILL-commands.md").read_text(encoding="utf-8")
        self.assertIn("[Menu]: character-created <json>", text)
        self.assertIn("[Menu]: character-describe <json>", text)


if __name__ == "__main__":
    unittest.main()
