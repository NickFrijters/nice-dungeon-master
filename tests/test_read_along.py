"""Read-along: the story text lights up while the narrator reads it aloud.

The voice gives one clip and no word timings, so the position is worked out from
the clip's length (letters plus the pauses at punctuation). The timing part is
driven through node; the rest checks that the setting exists, is offered in the
Settings menu, and that the play screen starts and stops the highlight with the
voice.
"""
from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
DISPLAY = ROOT / "skills" / "dnd" / "display"
HTML = DISPLAY / "templates" / "index.html"
SETTINGS_HTML = DISPLAY / "templates" / "settings.html"
NODE = shutil.which("node")
sys.path.insert(0, str(ROOT / "skills" / "dnd" / "scripts"))

_SLICE = re.compile(r"// -- read-along timing.*?\n(.*?)// -- end read-along timing --", re.S)


def _run(script: str):
    src = HTML.read_text(encoding="utf-8")
    m = _SLICE.search(src)
    if not m:
        raise AssertionError("read-along timing block not found in the template")
    with tempfile.NamedTemporaryFile("w", suffix=".mjs", delete=False, encoding="utf-8") as f:
        f.write(m.group(1) + "\n" + script)
        path = f.name
    try:
        out = subprocess.run([NODE, path], capture_output=True, text=True, encoding="utf-8", timeout=30)
    finally:
        pathlib.Path(path).unlink(missing_ok=True)
    if out.returncode:
        raise AssertionError(out.stderr)
    return json.loads(out.stdout)


@unittest.skipUnless(NODE, "node not installed")
class Timing(unittest.TestCase):
    TEXT = "The door creaks open. Inside, a lantern flickers! Who goes there?"

    def test_sentences(self):
        r = _run(f"const t = {json.dumps(self.TEXT)};"
                 "console.log(JSON.stringify(_raUnits(t, 'sentence').map(u => t.slice(u.s, u.e))));")
        self.assertEqual(r, ["The door creaks open.", "Inside, a lantern flickers!", "Who goes there?"])

    def test_words(self):
        r = _run("const t = 'Hello  brave\\nadventurer.';"
                 "console.log(JSON.stringify(_raUnits(t, 'word').map(u => t.slice(u.s, u.e))));")
        self.assertEqual(r, ["Hello", "brave", "adventurer."])

    def test_closing_quote_stays_with_its_sentence(self):
        r = _run("const t = '\"Run!\" she cries. They run.';"
                 "console.log(JSON.stringify(_raUnits(t, 'sentence').map(u => t.slice(u.s, u.e))));")
        self.assertEqual(r, ['"Run!"', "she cries.", "They run."])

    def test_text_without_a_full_stop_is_one_sentence(self):
        r = _run("const t = 'and the fog rolls in';"
                 "console.log(JSON.stringify(_raUnits(t, 'sentence').map(u => t.slice(u.s, u.e))));")
        self.assertEqual(r, ["and the fog rolls in"])

    def test_timeline_follows_the_clip(self):
        r = _run(f"const t = {json.dumps(self.TEXT)}; const tl = _raTimeline(t, _raUnits(t, 'sentence'));"
                 "console.log(JSON.stringify({tl, at: [0, 0.2, 0.5, 0.99, 1].map(f => _raIndexAt(tl, f))}));")
        tl = r["tl"]
        self.assertEqual(len(tl), 3)
        self.assertTrue(all(a < b for a, b in zip(tl, tl[1:])))
        self.assertAlmostEqual(tl[-1], 1.0)
        self.assertEqual(r["at"], [0, 0, 1, 2, 2])

    def test_longer_sentences_take_longer(self):
        r = _run("const t = 'Go. The long winding road leads far into the misty hills.';"
                 "console.log(JSON.stringify(_raTimeline(t, _raUnits(t, 'sentence'))));")
        self.assertLess(r[0], 0.3)

    def test_nothing_to_read(self):
        r = _run("console.log(JSON.stringify([_raUnits('   ', 'sentence').length, _raIndexAt([], 0.5)]));")
        self.assertEqual(r, [0, -1])


class Setting(unittest.TestCase):
    def test_default_is_sentence_and_reaches_every_screen(self):
        import settings
        self.assertEqual(settings.DEFAULTS["read_along"], "sentence")
        self.assertEqual(settings.READ_ALONG[0], "sentence")
        self.assertIn("read_along", settings.DISPLAY_KEYS)

    def test_only_known_values(self):
        import settings
        for v in ("sentence", "word", "typewriter", "off"):
            self.assertTrue(settings._valid("read_along", v))
        self.assertFalse(settings._valid("read_along", "karaoke"))

    def test_offered_in_the_settings_menu(self):
        self.assertIn('data-key="read_along"', SETTINGS_HTML.read_text(encoding="utf-8"))


class Wiring(unittest.TestCase):
    src = HTML.read_text(encoding="utf-8")

    def test_starts_with_the_voice_and_stops_with_it(self):
        play = self.src[self.src.index("async function _ttsPlayBlock"):self.src.index("// -- Cache badges")]
        self.assertIn("_raStart(blockEl, _dur, ctx, _t0)", play)
        self.assertIn("_raStop()", play)
        stop = self.src[self.src.index("function _ttsStopActive"):self.src.index("function _ttsExtractText")]
        self.assertIn("_raStop()", stop)

    def test_sentence_mode_shows_the_passage_at_once(self):
        rel = self.src[self.src.index("function _releaseHeld"):self.src.index("function startTyping")]
        self.assertIn("_raShowsAllAtOnce()", rel)

    def test_highlight_never_cuts_the_text_into_spans(self):
        self.assertIn("CSS.highlights.set('ra-now'", self.src)
        self.assertIn("::highlight(ra-now)", self.src)


if __name__ == "__main__":
    unittest.main()
