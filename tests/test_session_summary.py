"""End-of-session summary: the DM writes the story, the XP and party come from the files,
one shareable page per session, served by the display and linked from the Main Menu."""
import contextlib
import importlib.util
import io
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
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import session_summary as ss  # noqa: E402

SHEET = """# Dagna Gloedbaard
**Player:** Nick  **Campaign:** test

## Identity
- **Race:** Dwarf | **Class:** Fighter | **Level:** 2 | **Background:** Soldier
- **Alignment:** LG | **XP:** 450 / 900
- **HP:** 20/22
"""


def ledger_line(at, who, xp, total, note):
    return json.dumps({"at": at, "character": who, "awarded": xp, "total_after": total, "note": note}) + "\n"


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.camp = Path(self.tmp.name) / "kobold-warren"
        (self.camp / "characters").mkdir(parents=True)
        (self.camp / "characters" / "dagna.md").write_text(SHEET, encoding="utf-8")
        (self.camp / "state.md").write_text("**Created:** 2026-01-01  **Session count:** 3\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_needs_a_story(self):
        with self.assertRaises(ValueError):
            ss.build(self.camp, {"title": "x"})

    def test_session_number_party_and_all_xp_on_first_summary(self):
        (self.camp / "xp-ledger.jsonl").write_text(
            ledger_line("2026-01-01T10:00:00+00:00", "Dagna Gloedbaard", 100, 350, "Goblin ambush")
            + "not json\n"
            + ledger_line("2026-01-01T11:00:00+00:00", "Dagna Gloedbaard", 100, 450, "Kobold king"),
            encoding="utf-8")
        s = ss.build(self.camp, {"story": "They went in.", "loose_ends": ["Who paid?"]})
        self.assertEqual(s["session"], 3)
        self.assertEqual(s["story"], ["They went in."])
        self.assertEqual(s["xp"], [{"name": "Dagna Gloedbaard", "xp": 200,
                                    "reasons": ["Goblin ambush", "Kobold king"], "total_after": 450}])
        self.assertEqual(s["party"][0]["name"], "Dagna Gloedbaard")
        self.assertEqual(s["party"][0]["level"], 2)
        self.assertEqual(s["party"][0]["xp"], 450)
        self.assertEqual(s["party"][0]["class"], "Fighter")

    def test_xp_only_counts_awards_after_the_previous_summary(self):
        d = self.camp / "summaries"
        d.mkdir()
        (d / "session-2.json").write_text(json.dumps({"generated_at": "2026-01-01T10:30:00+00:00"}), encoding="utf-8")
        (self.camp / "xp-ledger.jsonl").write_text(
            ledger_line("2026-01-01T10:00:00+00:00", "Dagna Gloedbaard", 100, 350, "old")
            + ledger_line("2026-01-02T11:00:00+00:00", "Dagna Gloedbaard", 75, 425, "new"),
            encoding="utf-8")
        s = ss.build(self.camp, {"story": "x"})
        self.assertEqual([(e["xp"], e["reasons"]) for e in s["xp"]], [(75, ["new"])])

    def test_page_escapes_the_dm_text_and_is_self_contained(self):
        page = ss.write(self.camp, {"title": "<script>alert(1)</script>", "story": ["A & B"],
                                    "highlights": ["nat 20"], "loose_ends": ["Who paid?"], "next_time": "The mine"})
        self.assertEqual(page.name, "session-3.html")
        text = page.read_text(encoding="utf-8")
        self.assertNotIn("<script>alert(1)", text)
        self.assertIn("&lt;script&gt;", text)
        self.assertIn("A &amp; B", text)
        self.assertIn("Who paid?", text)
        self.assertIn("No XP was awarded", text)
        self.assertNotRegex(text, r'(src|href)="https?://')       # nothing loaded from elsewhere
        self.assertEqual(ss.latest(self.camp), (3, page))
        # Writing the same session again replaces it rather than adding a second one.
        ss.write(self.camp, {"story": "redo", "session": 3})
        self.assertEqual(len(list((self.camp / "summaries").glob("*.html"))), 1)

    def test_cli_rejects_bad_json(self):
        with mock.patch.object(ss, "_resolve", return_value=self.camp), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(ss.main(["write", "--campaign", "x", "--json", "{nope"]), 2)
            self.assertEqual(ss.main(["write", "--campaign", "x", "--json", '{"story": "ok"}']), 0)


class DisplayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = root = Path(cls.tmp.name)
        (root / "campaigns").mkdir()
        cls._env = {k: os.environ.get(k) for k in ("DND_CAMPAIGN_ROOT", "DND_RUNTIME_DIR")}
        os.environ["DND_CAMPAIGN_ROOT"] = str(root)
        os.environ["DND_RUNTIME_DIR"] = str(root / ".runtime")
        sys.path.insert(0, str(DISPLAY))
        import paths
        import runtime_paths
        (root / ".runtime").mkdir(exist_ok=True)
        cls._rt_patch = mock.patch.object(runtime_paths, "RT", str(root / ".runtime"))
        cls._rt_patch.start()
        cls._root_patch = mock.patch.object(paths, "_root", lambda: root)
        cls._root_patch.start()
        spec = importlib.util.spec_from_file_location("display_app_summary", DISPLAY / "dnd-display-app.py")
        cls.mod = importlib.util.module_from_spec(spec)
        sys.modules["display_app_summary"] = cls.mod
        spec.loader.exec_module(cls.mod)
        cls.client = cls.mod.app.test_client()
        assert str(root) in cls.mod.QUEUE_FILE, "test would touch the real runtime folder"
        for name in ("with-summary", "without-summary"):
            d = root / "campaigns" / name
            d.mkdir()
            (d / "state.md").write_text("**Session count:** 2\n**Ruleset:** 2014\n", encoding="utf-8")
        ss.write(root / "campaigns" / "with-summary", {"title": "Night at the inn", "story": "They slept."})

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

    def test_menu_lists_the_summary(self):
        camps = {c["name"]: c for c in self.client.get("/menu/campaigns").get_json()["campaigns"]}
        self.assertEqual(camps["with-summary"]["summary"], 2)
        self.assertIsNone(camps["without-summary"]["summary"])

    def status(self, url):
        r = self.client.get(url)
        code = r.status_code
        r.close()
        return code

    def test_latest_and_numbered_pages(self):
        r = self.client.get("/summary/with-summary")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Night at the inn", r.get_data())
        r.close()
        self.assertEqual(self.status("/summary/with-summary/2"), 200)
        self.assertEqual(self.status("/summary/with-summary/9"), 404)
        self.assertEqual(self.status("/summary/without-summary"), 404)

    def test_download_and_unknown_campaign(self):
        r = self.client.get("/summary/with-summary?download=1")
        self.assertIn("attachment", r.headers.get("Content-Disposition", ""))
        r.close()
        self.assertEqual(self.status("/summary/..%2F..%2Fetc"), 404)
        self.assertEqual(self.status("/summary/nope"), 404)

    def test_menu_has_the_last_session_button(self):
        html = (DISPLAY / "templates" / "menu.html").read_text(encoding="utf-8")
        self.assertIn("'Last session'", html)
        self.assertIn("/summary/", html)


class DocsTest(unittest.TestCase):
    def test_end_and_save_exit_write_the_summary(self):
        cmd = (REPO / "skills" / "dnd" / "SKILL-commands.md").read_text(encoding="utf-8")
        self.assertIn("session_summary.py write", cmd)
        save_exit = next(l for l in cmd.splitlines() if "`[Menu]: save-exit`" in l)
        self.assertIn("the summary page", save_exit)


if __name__ == "__main__":
    unittest.main()
