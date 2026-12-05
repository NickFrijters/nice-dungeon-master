"""Combat at a glance: weapon and spell reach on the map, area spells, the fight log and the victory screen."""
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
DISPLAY = REPO / "skills" / "dnd" / "display"
SCRIPTS = REPO / "skills" / "dnd" / "scripts"
HTML = (DISPLAY / "templates" / "index.html").read_text(encoding="utf-8")


class CombatGlanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        (root / "campaigns").mkdir()
        cls._env = {k: os.environ.get(k) for k in ("DND_CAMPAIGN_ROOT", "DND_RUNTIME_DIR")}
        os.environ["DND_CAMPAIGN_ROOT"] = str(root)
        os.environ["DND_RUNTIME_DIR"] = str(root / ".runtime")
        sys.path.insert(0, str(SCRIPTS))
        sys.path.insert(0, str(DISPLAY))
        import paths
        import runtime_paths
        (root / ".runtime").mkdir(exist_ok=True)
        cls._rt_patch = mock.patch.object(runtime_paths, "RT", str(root / ".runtime"))
        cls._rt_patch.start()
        cls._root_patch = mock.patch.object(paths, "_root", lambda: root)
        cls._root_patch.start()
        spec = importlib.util.spec_from_file_location("display_app_glance", DISPLAY / "dnd-display-app.py")
        cls.mod = importlib.util.module_from_spec(spec)
        sys.modules["display_app_glance"] = cls.mod
        spec.loader.exec_module(cls.mod)
        cls.client = cls.mod.app.test_client()
        assert str(root) in cls.mod.QUEUE_FILE, "test would touch the real runtime folder"
        cls.sent = []
        cls._bc = mock.patch.object(cls.mod, "_broadcast", lambda p: cls.sent.append(p))
        cls._bc.start()

    @classmethod
    def tearDownClass(cls):
        cls._bc.stop()
        cls._root_patch.stop()
        cls._rt_patch.stop()
        for k, v in cls._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        cls.tmp.cleanup()

    def setUp(self):
        self.client.post("/stats", json={"combat": {}, "turn_order": None})
        self.client.post("/stats", json={"players": [{"name": "Dagna", "hp": {"current": 20, "max": 20}},
                                                     {"name": "Milo", "hp": {"current": 9, "max": 9}}], "replace_players": True})
        self.sent.clear()

    def push(self, **kw):
        self.assertLess(self.client.post("/stats", json=kw).status_code, 300)

    def board(self, g1, g2):
        return {"enemies": [{"name": "Goblin 1", "hp": g1, "max": 7}, {"name": "Goblin 2", "hp": g2, "max": 7}],
                "map": {"cols": 10, "rows": 6, "tokens": [{"name": "Dagna", "x": 1, "y": 1}, {"name": "Milo", "x": 1, "y": 3},
                                                           {"name": "Goblin 1", "x": 6, "y": 1, "side": "enemy"},
                                                           {"name": "Goblin 2", "x": 6, "y": 3, "side": "enemy"}]}}

    # ── reach ──
    def reach(self, name, kind="attack", note=""):
        r = self.client.get("/combat/reach", query_string={"kind": kind, "name": name, "note": note}).get_json()
        return r["items"][0]

    def test_weapons_have_their_reach(self):
        bow = self.reach("Longbow")
        self.assertEqual((bow["range"], bow["long"], bow["melee"]), (150, 600, False))
        axe = self.reach("Battleaxe +1")
        self.assertEqual((axe["range"], axe["melee"]), (5, True))
        self.assertEqual(self.reach("Glaive")["range"], 10)                  # reach weapon
        hand = self.reach("Handaxe")
        self.assertEqual((hand["range"], hand["thrown"], hand["long"]), (5, 20, 60))
        self.assertEqual(self.reach("Bone Shard", note="ranged 80/320 ft")["long"], 320)   # the sheet's own note wins
        self.assertFalse(self.reach("Strange Gizmo")["known"])                # unknown: no verdict, never blocked

    def test_spells_have_range_and_area(self):
        fb = self.reach("Fireball", "spell")
        self.assertEqual(fb["range"], 150)
        self.assertEqual(fb["area"], {"shape": "sphere", "size": 20, "width": None, "from": "point"})
        bh = self.reach("Burning Hands", "spell")
        self.assertEqual((bh["area"]["shape"], bh["area"]["size"], bh["area"]["from"]), ("cone", 15, "self"))
        lb = self.reach("Lightning Bolt", "spell")
        self.assertEqual((lb["area"]["shape"], lb["area"]["size"], lb["area"]["width"]), ("line", 100, 5))
        self.assertEqual(self.reach("Spirit Guardians", "spell")["area"]["from"], "aura")
        self.assertEqual(self.reach("Fire Bolt", "spell")["range"], 120)
        self.assertIsNone(self.reach("Fire Bolt", "spell")["area"])
        self.assertEqual(self.reach("Cure Wounds", "spell")["range"], 5)       # touch

    # ── fight log ──
    def test_fight_log_credits_the_one_whose_turn_it_is(self):
        order = {"order": ["Dagna", "Goblin 1", "Milo", "Goblin 2"], "current": "Dagna", "round": 1}
        self.push(turn_order=order, combat=self.board(7, 7))
        self.assertEqual(self.mod._current_stats["fight"]["log"], [])          # the opening board is not damage
        self.push(combat=self.board(0, 7), turn_order={**order, "current": "Goblin 1"})   # Dagna's blow, then the turn moves on
        log = self.mod._current_stats["fight"]["log"]
        self.assertEqual(log[-1]["a"], "Dagna")
        self.assertEqual((log[-1]["t"], log[-1]["d"], log[-1]["k"]), ("Goblin 1", -7, "down"))
        self.push(turn_order={**order, "current": "Goblin 2"})
        self.push(players=[{"name": "Milo", "hp": {"current": 4, "max": 9}}])
        self.assertEqual(self.mod._current_stats["fight"]["tally"]["Goblin 2"]["dealt"], 5)
        self.assertEqual(self.mod._current_stats["fight"]["tally"]["Milo"]["taken"], 5)
        self.push(turn_order={**order, "current": "Milo", "round": 2})
        self.push(players=[{"name": "Milo", "hp": {"current": 9, "max": 9}}])     # Milo drinks a potion
        self.assertEqual(self.mod._current_stats["fight"]["tally"]["Milo"]["healed"], 5)
        self.push(combat=self.board(0, 0))
        self.sent.clear()
        self.push(combat={}, turn_order=None)
        over = [p["fight_over"] for p in self.sent if "fight_over" in p]
        self.assertEqual(len(over), 1)
        s = over[0]
        self.assertEqual(s["outcome"], "victory")
        self.assertEqual(s["rounds"], 2)
        self.assertEqual(sorted(s["defeated"]), ["Goblin 1", "Goblin 2"])
        heroes = {h["name"]: h for h in s["heroes"]}
        self.assertEqual(heroes["Dagna"]["dealt"], 7)
        self.assertEqual(heroes["Milo"]["dealt"], 7)
        self.assertEqual(heroes["Dagna"]["downs"], 1)
        self.assertNotIn("fight", self.mod._current_stats)
        self.assertEqual(self.mod._current_stats["last_fight"]["outcome"], "victory")

    def test_fleeing_is_not_a_victory_and_a_reload_is_not_damage(self):
        order = {"order": ["Dagna", "Goblin 1"], "current": "Dagna", "round": 1}
        self.push(turn_order=order, combat=self.board(7, 7))
        # a campaign load replaces the party with other HP: not a blow struck
        self.push(players=[{"name": "Dagna", "hp": {"current": 3, "max": 20}}], replace_players=True)
        self.assertEqual(self.mod._current_stats["fight"]["log"], [])
        self.push(combat=self.board(4, 7))
        self.sent.clear()
        self.push(combat={}, turn_order=None)
        s = [p["fight_over"] for p in self.sent if "fight_over" in p][0]
        self.assertEqual(s["outcome"], "over")

    # ── the page ──
    def test_page_has_banner_aiming_log_and_victory(self):
        for needle in ("function _cbBanner(", "function _cbTurnChanged(", "function _cbNextName(", "'Next'",
                       "function _cbAreaCells(", "function _cbPlaceArea(", "function _cbVerdict(", "function _cbGapFt(",
                       "'/combat/reach?'", "function _cbRenderLog(", "function _cbVictory(", "payload.fight_over",
                       "id = 'cb-banner'", "prefers-reduced-motion: reduce) { #cb-banner"):
            self.assertIn(needle, HTML)
        # out of range: the player is told and keeps aiming, nothing is sent
        self.assertIn("Drag your token closer first.", HTML)
        # area text names who is caught, friends marked
        self.assertIn("' (a friend!)'", HTML)


if __name__ == "__main__":
    unittest.main()
