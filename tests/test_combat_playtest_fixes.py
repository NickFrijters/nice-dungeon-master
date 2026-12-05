"""Combat state after the playtest of 5 December: a loaded fight keeps its turn and its log, allies take part,
and a dead character is dead (not unconscious, and not twice)."""
import importlib.util
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
DISPLAY = REPO / "skills" / "dnd" / "display"
SCRIPTS = REPO / "skills" / "dnd" / "scripts"


class PlaytestCombatTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.root = Path(cls.tmp.name)
        for camp in ("greenest", "elsewhere"):
            (root / "campaigns" / camp / "characters").mkdir(parents=True)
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
        spec = importlib.util.spec_from_file_location("display_app_playtest", DISPLAY / "dnd-display-app.py")
        cls.mod = importlib.util.module_from_spec(spec)
        sys.modules["display_app_playtest"] = cls.mod
        spec.loader.exec_module(cls.mod)
        cls.client = cls.mod.app.test_client()
        assert str(root) in cls.mod.QUEUE_FILE, "test would touch the real runtime folder"
        cls._bc = mock.patch.object(cls.mod, "_broadcast", lambda p: None)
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
        self.push(combat={}, turn_order=None)
        self.push(campaign="greenest", players=[{"name": "Milo Hearthglow", "hp": {"current": 9, "max": 9}}],
                  replace_players=True)

    def push(self, **kw):
        self.assertLess(self.client.post("/stats", json=kw).status_code, 300)

    def stats(self):
        return self.mod._current_stats

    ORDER = ["Kobold 1", "Milo Hearthglow", "Kobold 2", "Kobold 3"]

    def board(self, k=(5, 5, 5), linan=True, allies=None):
        toks = [{"name": "Milo", "x": 2, "y": 2}] + \
               [{"name": f"Kobold {i + 1}", "x": 6, "y": 1 + i, "side": "enemy"} for i in range(3)]
        if linan:
            toks.append({"name": "Linan Swift", "x": 2, "y": 4})
        b = {"enemies": [{"name": f"Kobold {i + 1}", "hp": hp, "max": 5} for i, hp in enumerate(k)],
             "map": {"cols": 10, "rows": 6, "terrain": [{"kind": "wall", "x": 9, "y": 0, "h": 6}] * 3, "tokens": toks}}
        if allies is not None:
            b["allies"] = allies
        return b

    def start_fight(self):
        self.push(turn_order={"order": list(self.ORDER), "current": "Kobold 1", "round": 1},
                  combat=self.board(linan=False))
        # Kobold 1 misses, Milo mocks Kobold 1 for 1, Kobold 2 hits Milo for 5, now Kobold 3's turn
        self.client.post("/turn/next")
        self.client.post("/combat/hp", json={"changes": [{"name": "Kobold 1", "delta": -1}]})
        self.client.post("/turn/next")
        self.client.post("/combat/hp", json={"changes": [{"name": "Milo Hearthglow", "delta": -5}]})
        self.client.post("/turn/next")
        to = self.stats()["turn_order"]
        self.assertEqual((to["current"], to["round"]), ("Kobold 3", 1))
        self.assertEqual(len(self.stats()["fight"]["log"]), 2)

    def stale_load_push(self, **extra):
        """What the DM sent on load: the board from `## Active Combat`, written when the fight started."""
        body = {"campaign": "greenest", "replace_players": True,
                "players": [{"name": "Milo Hearthglow", "hp": {"current": 9, "max": 9}}],
                "turn_order": {"order": list(self.ORDER), "current": "Kobold 1", "round": 1},
                "combat": self.board(linan=False)}
        body.update(extra)
        self.push(**body)

    # ── 1. a loaded fight goes on where it stopped ──
    def test_a_reload_of_the_open_campaign_keeps_the_turn_the_hp_and_the_log(self):
        self.start_fight()
        self.stale_load_push()
        to = self.stats()["turn_order"]
        self.assertEqual((to["current"], to["round"]), ("Kobold 3", 1))
        self.assertEqual(self.stats()["combat"]["enemies"][0]["hp"], 4)
        self.assertEqual([e["t"] for e in self.stats()["fight"]["log"]], ["Kobold 1", "Milo Hearthglow"])

    def test_loading_after_another_campaign_restores_the_saved_fight_over_the_rebuild(self):
        self.start_fight()
        self.push(campaign="elsewhere", players=[], replace_players=True)
        self.assertNotIn("turn_order", {k: v for k, v in self.stats().items() if v})
        self.stale_load_push()
        to = self.stats()["turn_order"]
        self.assertEqual((to["current"], to["round"]), ("Kobold 3", 1))
        self.assertEqual(len(self.stats()["fight"]["log"]), 2)

    def test_a_different_fight_or_a_cleared_board_is_taken_as_pushed(self):
        self.start_fight()
        self.stale_load_push(turn_order={"order": ["Milo Hearthglow", "Ogre"], "current": "Ogre", "round": 1},
                             combat={"enemies": [{"name": "Ogre", "hp": 59, "max": 59}]})
        self.assertEqual(self.stats()["turn_order"]["current"], "Ogre")
        self.stale_load_push(turn_order=None, combat={})
        self.assertFalse(self.stats().get("turn_order"))

    def test_an_ally_added_on_reload_joins_the_remembered_fight(self):
        self.start_fight()
        self.stale_load_push(combat=self.board(linan=True, allies=[{"name": "Linan Swift", "hp": 11, "max": 11}]))
        to = self.stats()["turn_order"]
        self.assertEqual(to["current"], "Kobold 3")
        self.assertIn("Linan Swift", to["order"])
        self.assertEqual(self.stats()["combat"]["enemies"][0]["hp"], 4)
        self.assertIn("Linan Swift", [a["name"] for a in self.stats()["combat"]["allies"]])

    def test_a_fight_that_lost_its_log_still_logs_the_next_blow(self):
        self.start_fight()
        self.stats().pop("fight")
        self.client.post("/combat/hp", json={"changes": [{"name": "Milo Hearthglow", "delta": -3}]})
        self.assertEqual([(e["a"], e["t"], e["d"]) for e in self.stats()["fight"]["log"]],
                         [("Kobold 3", "Milo Hearthglow", -3)])

    def test_turn_py_moves_the_turn_only_after_the_hp_changes_of_the_call(self):
        src = (DISPLAY / "turn.py").read_text(encoding="utf-8")
        nxt = src.index('_post_json("/turn/next"')
        self.assertGreater(nxt, src.index("_run_send(stat_flags, text)"))
        self.assertGreater(nxt, src.index("_patch_board(a.enemy_hp"))

    # ── 2. allies take part ──
    def test_a_friendly_token_becomes_an_ally_in_the_turn_order(self):
        self.push(turn_order={"order": list(self.ORDER), "current": "Kobold 1", "round": 1}, combat=self.board())
        self.assertEqual([a["name"] for a in self.stats()["combat"]["allies"]], ["Linan Swift"])   # Milo is the party
        self.assertEqual(self.stats()["turn_order"]["order"], self.ORDER + ["Linan Swift"])
        # no HP known yet: the DM is told, the hit does not vanish silently
        r = self.client.post("/combat/hp", json={"changes": [{"name": "Linan Swift", "delta": -3}]}).get_json()
        self.assertIn("no HP known", r["changes"][0]["error"])
        # --enemy-hp gives her HP; then --hp-delta works and the fight log has it
        self.push(combat_patch={"enemies": [{"name": "Linan Swift", "hp": 11, "max": 11}]})
        r = self.client.post("/combat/hp", json={"changes": [{"name": "Linan Swift", "delta": -3}]}).get_json()
        self.assertEqual(r["changes"][0]["hp"], 8)
        self.assertEqual(self.stats()["fight"]["log"][-1]["t"], "Linan Swift")

    def test_an_ally_already_in_the_order_is_not_added_twice(self):
        self.push(turn_order={"order": ["Kobold 1", "Linan Swift", "Milo Hearthglow"], "current": "Kobold 1", "round": 1},
                  combat=self.board(allies=[{"name": "Linan Swift", "hp": 11, "max": 11}]))
        self.assertEqual(self.stats()["turn_order"]["order"].count("Linan Swift"), 1)
        self.assertEqual(len(self.stats()["combat"]["allies"]), 1)

    # ── 3. conditions ──
    def test_unconscious_is_listed_once_and_goes_when_he_dies(self):
        self.push(players=[{"name": "Milo Hearthglow", "conditions": ["unconscious", "Unconscious"]}])
        self.assertEqual(self.stats()["players"][0]["conditions"], ["unconscious"])
        self.push(players=[{"name": "Milo Hearthglow", "_conditions_add": "Dead"}])
        self.assertEqual(self.stats()["players"][0]["conditions"], ["Dead"])

    def test_the_tracker_marks_a_third_failed_death_save_as_dead(self):
        import tracker
        state = {"milo hearthglow": {"name": "Milo Hearthglow", "conditions": ["unconscious"], "concentration": None,
                                     "effects": [], "death_saves": {"successes": 1, "failures": 2, "stable": False}}}
        pushed = []
        with mock.patch.object(tracker, "_load", lambda c: state), mock.patch.object(tracker, "_save", lambda c, s: None), \
                mock.patch.object(tracker, "_push_conditions", lambda n, c: pushed.append(list(c))), \
                mock.patch.object(tracker, "_send_announce", lambda m: None), redirect_stdout(io.StringIO()):
            tracker.cmd_saves("greenest", "Milo Hearthglow", "failure")
        self.assertEqual(state["milo hearthglow"]["conditions"], ["dead"])
        self.assertEqual(pushed, [["dead"]])


if __name__ == "__main__":
    unittest.main()
