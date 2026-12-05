"""Whenever the party decides, the DM offers four options (buttons 1-4 per character); typing your own stays option 5."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "skills" / "dnd" / "display"


def _load_app():
    sys.path.insert(0, str(ROOT / "skills" / "dnd" / "scripts"))
    sys.path.insert(0, str(D))
    spec = importlib.util.spec_from_file_location("display_app_choices", D / "dnd-display-app.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["display_app_choices"] = mod
    spec.loader.exec_module(mod)
    return mod


class ActionChoicesServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _load_app()

    def setUp(self):
        self.sent = []
        self.app._broadcast = lambda p: self.sent.append(p)
        self.app._token_ok = lambda: True
        self.app._choices = None
        self.client = self.app.app.test_client()

    def test_offer_is_broadcast_cleaned_and_cleared_by_narration(self):
        r = self.client.post("/choices", data=json.dumps({"options": ["Kick the `door`", "Knock", "  ", "Sneak <b>", "Oil $(x)"]}),
                             content_type="application/json")
        self.assertEqual(r.status_code, 200)
        opts = self.sent[-1]["choices"]["options"]
        self.assertEqual(opts, ["Kick the door", "Knock", "Sneak b", "Oil (x)"])
        self.assertEqual(self.app._choices["options"], opts)
        self.app._end_choices()
        self.assertIsNone(self.app._choices)
        self.assertEqual(self.sent[-1], {"choices": None})

    def test_empty_offer_clears_and_bad_body_is_refused(self):
        self.client.post("/choices", data=json.dumps({"options": ["a", "b", "c", "d"]}), content_type="application/json")
        self.client.post("/choices", data=json.dumps({"options": []}), content_type="application/json")
        self.assertIsNone(self.app._choices)
        self.assertEqual(self.client.post("/choices", data="{}", content_type="application/json").status_code, 400)

    def test_wiring(self):
        app = (D / "dnd-display-app.py").read_text(encoding="utf-8")
        self.assertIn("_end_choices()                                   # new narration", app)
        self.assertIn("_end_choices()                                       # the party decided", app)
        self.assertIn('q.put_nowait({"choices": _ch})', app)


class ActionChoicesClientTest(unittest.TestCase):
    def test_panel_and_rows(self):
        html = (D / "templates" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<div id="party-choices"', html)
        self.assertIn("if ('choices' in payload) _showChoices(payload.choices);", html)
        self.assertIn("own.textContent = (opts.length + 1) + ' your own';", html)   # option 5 = type your own
        self.assertIn("_choicesRenderRows();\n  _partyRefresh();\n  _applyRowGate();", html)


class ActionChoicesTurnTest(unittest.TestCase):
    def test_turn_offers_shuffled_choices_and_tips_when_missing(self):
        sys.path.insert(0, str(D)); sys.path.insert(0, str(ROOT / "skills" / "dnd" / "scripts"))
        import contextlib, io
        import turn
        posted = []
        old = turn._post_json_quiet
        turn._post_json_quiet = lambda path, body: posted.append((path, body))
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                turn.main(["--choice", "A", "--choice", "B", "--choice", "C", "--choice", "D"])
            self.assertEqual(posted[0][0], "/choices")
            self.assertEqual(sorted(posted[0][1]["options"]), ["A", "B", "C", "D"])
            self.assertNotIn("TIP", out.getvalue())
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                turn.main(["--choice", "A", "--choice", "B"])
            self.assertIn("2 options shown", out.getvalue())
        finally:
            turn._post_json_quiet = old
        src = (D / "turn.py").read_text(encoding="utf-8")
        self.assertIn("the party decides next but got no options", src)
        self.assertIn("Four options whenever the party decides (hard rule)", (ROOT / "skills" / "dnd" / "SKILL.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
