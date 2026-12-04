"""The display keeps the numbers (turn order, HP) and can hold a prepared battle board, so the DM only writes the story."""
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


class BookkeepingTest(unittest.TestCase):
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
        spec = importlib.util.spec_from_file_location("display_app_bookkeeping", DISPLAY / "dnd-display-app.py")
        cls.mod = importlib.util.module_from_spec(spec)
        sys.modules["display_app_bookkeeping"] = cls.mod
        spec.loader.exec_module(cls.mod)
        cls.client = cls.mod.app.test_client()
        assert str(root) in cls.mod.QUEUE_FILE, "test would touch the real runtime folder"

    @classmethod
    def tearDownClass(cls):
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
        self.client.post("/stats", json={"players": [{"name": "Dagna", "hp": {"current": 8, "max": 11}},
                                                     {"name": "Milo", "hp": {"current": 7, "max": 9}}], "replace_players": True})
        self.client.post("/combat/stage", json={"combat": None})

    def stats(self):
        return self.mod._current_stats

    def board(self):
        return {"enemies": [{"name": "Goblin 1", "hp": 7, "max": 7}, {"name": "Goblin 2", "hp": 7, "max": 7}],
                "map": {"cols": 10, "rows": 6, "tokens": [{"name": "Dagna", "x": 1, "y": 2}, {"name": "Goblin 1", "x": 7, "y": 2, "side": "enemy"},
                                                       {"name": "Goblin 2", "x": 7, "y": 4, "side": "enemy"}]}}

    def test_next_turn_walks_the_order_and_counts_rounds(self):
        self.client.post("/stats", json={"combat": self.board(),
                                         "turn_order": {"order": ["Dagna", "Goblin 1", "Milo", "Goblin 2"], "current": "Goblin 2", "round": 1}})
        r = self.client.post("/turn/next", json={}).get_json()
        self.assertEqual((r["current"], r["round"]), ("Dagna", 2))                     # wrapped: a new round
        self.assertEqual(self.stats()["turn_order"]["current"], "Dagna")
        r = self.client.post("/turn/next", json={}).get_json()
        self.assertEqual((r["current"], r["round"]), ("Goblin 1", 2))

    def test_next_turn_skips_the_defeated(self):
        self.client.post("/stats", json={"combat": self.board(),
                                         "turn_order": {"order": ["Dagna", "Goblin 1", "Milo"], "current": "Dagna", "round": 1}})
        self.client.post("/combat/hp", json={"changes": [{"name": "Goblin 1", "delta": -99}]})
        r = self.client.post("/turn/next", json={}).get_json()
        self.assertEqual(r["current"], "Milo")                                         # Goblin 1 is down

    def test_hp_delta_keeps_the_numbers_for_pcs_and_enemies(self):
        self.client.post("/stats", json={"combat": self.board(), "turn_order": {"order": ["Dagna", "Goblin 1"], "current": "Dagna", "round": 1}})
        r = self.client.post("/combat/hp", json={"changes": [{"name": "dagna", "delta": -5}, {"name": "Goblin 1", "delta": -3},
                                                             {"name": "Milo", "delta": +5}, {"name": "Nobody", "delta": 1}]}).get_json()["changes"]
        self.assertEqual((r[0]["hp"], r[0]["max"]), (3, 11))
        self.assertEqual((r[1]["hp"], r[1]["max"]), (4, 7))
        self.assertEqual((r[2]["hp"], r[2]["max"]), (9, 9))                            # healing stops at the maximum
        self.assertEqual(r[3]["error"], "not found")
        goblin = next(e for e in self.stats()["combat"]["enemies"] if e["name"] == "Goblin 1")
        self.assertEqual(goblin["hp"], 4)
        self.assertEqual(self.client.post("/combat/hp", json={"changes": [{"name": "Dagna", "delta": -99}]}).get_json()["changes"][0]["hp"], 0)

    def test_a_staged_board_stays_hidden_until_the_fight_starts(self):
        self.client.post("/combat/stage", json={"combat": self.board()})
        self.assertFalse(self.stats().get("combat"))                                   # prepared, not shown
        self.assertFalse(self.stats().get("turn_order"))
        r = self.client.post("/combat/start", json={"order": ["Goblin 1", "Dagna", "Goblin 2"]}).get_json()
        self.assertTrue(r["used_staged_board"])
        self.assertEqual(r["current"], "Goblin 1")
        self.assertEqual(self.stats()["turn_order"]["order"], ["Goblin 1", "Dagna", "Goblin 2"])
        self.assertEqual(len(self.stats()["combat"]["enemies"]), 2)
        self.assertEqual(self.client.post("/combat/start", json={}).status_code, 400)  # an order is required

    def test_turn_py_has_the_options_and_the_rules_mention_them(self):
        t = (DISPLAY / "turn.py").read_text(encoding="utf-8")
        for flag in ('"--next-turn"', '"--hp-delta"', '"--stage-combat"', '"--start-combat"'):
            self.assertIn("ap.add_argument(" + flag, t)
        skill = (REPO / "skills" / "dnd" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("The display keeps the numbers (hard rule)", skill)
        self.assertIn("Two-step answer (hard rule)", skill)
        self.assertIn("Prepare the fight before it starts", skill)


if __name__ == "__main__":
    unittest.main()
