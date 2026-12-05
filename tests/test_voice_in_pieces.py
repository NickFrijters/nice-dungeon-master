"""The voice starts after the first sentence: a narration block is voiced in pieces (/tts-stream), so the text on
screen, which waits for the voice, no longer waits for the whole block to be synthesized."""

from __future__ import annotations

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
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(DISPLAY))

import tts  # noqa: E402

LONG = ("Silence. The door creaks open and a cold wind spills into the hall, carrying the smell of old smoke. "
        "\"Who goes there?\" a voice calls from the dark. Torchlight flickers on the stairs below; something large "
        "shifts its weight. You count three heartbeats before it speaks again. The kobolds whisper among themselves, "
        "then fall still. Dagna grips her axe and looks at Milo, who shakes his head very slowly. Somewhere far "
        "below, water drips onto stone, steady as a clock. The torch gutters. Then the voice laughs.")


class SplitTest(unittest.TestCase):
    def test_short_first_piece_then_bigger_ones_cut_at_sentence_ends(self):
        pieces = tts.split_for_voice(LONG)
        self.assertGreaterEqual(len(pieces), 2)
        self.assertLessEqual(len(pieces[0]), tts.FIRST_PIECE_CHARS)
        self.assertTrue(pieces[0].startswith("Silence. The door"))        # a one-word sentence is not a piece alone
        for p in pieces:
            self.assertLessEqual(len(p), tts.PIECE_CHARS)
            self.assertRegex(p, r"[.!?]\"?$")
        self.assertEqual(" ".join(pieces).split(), LONG.split())            # nothing lost or reordered

    def test_closing_quote_stays_with_its_sentence(self):
        pieces = tts.split_for_voice("He waits. \"Who goes there?\" a voice calls. " + "Long sentence here. " * 20)
        self.assertTrue(any(p.startswith("\"Who goes there?\" a voice") or "\"Who goes there?\" a voice" in p
                            for p in pieces))

    def test_short_or_empty_text(self):
        self.assertEqual(tts.split_for_voice("Hi"), ["Hi"])
        self.assertEqual(tts.split_for_voice("   "), [])
        self.assertEqual(tts.split_for_voice(None), [])

    def test_a_sentence_longer_than_a_piece_stays_whole(self):
        long_sentence = "word " * 120 + "end."
        self.assertEqual(tts.split_for_voice(long_sentence), [long_sentence.strip()])


class CachedTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {"DND_TTS_CACHE_DIR": self.tmp.name, "DND_TTS_CACHE_MB": "8",
                                                "DND_TTS_ENGINE": "pocket"})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_cached_when_every_piece_is_stored_or_the_whole_clip(self):
        self.assertFalse(tts.is_cached(LONG))
        pieces = tts.split_for_voice(LONG)
        for p in pieces[:-1]:
            tts.cache_put(tts.cache_key(p), b"\x00\x01")
        self.assertFalse(tts.is_cached(LONG))
        tts.cache_put(tts.cache_key(pieces[-1]), b"\x00\x01")
        self.assertTrue(tts.is_cached(LONG))
        tts.cache_put(tts.cache_key("Old whole clip."), b"\x00\x01")          # clips stored before pieces existed
        self.assertTrue(tts.is_cached("Old whole clip."))
        self.assertFalse(tts.is_cached(""))


class StreamRouteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        (root / "campaigns").mkdir()
        cls._env = {k: os.environ.get(k) for k in ("DND_CAMPAIGN_ROOT", "DND_RUNTIME_DIR")}
        os.environ["DND_CAMPAIGN_ROOT"] = str(root)
        os.environ["DND_RUNTIME_DIR"] = str(root / ".runtime")
        import runtime_paths
        (root / ".runtime").mkdir(exist_ok=True)
        cls._rt_patch = mock.patch.object(runtime_paths, "RT", str(root / ".runtime"))
        cls._rt_patch.start()
        spec = importlib.util.spec_from_file_location("display_app_pieces", DISPLAY / "dnd-display-app.py")
        cls.mod = importlib.util.module_from_spec(spec)
        sys.modules["display_app_pieces"] = cls.mod
        spec.loader.exec_module(cls.mod)
        cls.client = cls.mod.app.test_client()

    @classmethod
    def tearDownClass(cls):
        cls._rt_patch.stop()
        for k, v in cls._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        cls.tmp.cleanup()

    def setUp(self):
        self.mod._rate_buckets.clear()

    @staticmethod
    def _frames(data):
        out = []
        while data:
            n = int.from_bytes(data[:4], "little")
            out.append(data[4:4 + n])
            data = data[4 + n:]
        return out

    def test_each_piece_is_a_length_prefixed_frame_in_order(self):
        pieces = tts.split_for_voice(LONG)
        fake = lambda text, lang=None: text.encode()[:10].ljust(10, b"_")     # noqa: E731  (even length, like PCM)
        with mock.patch.object(self.mod._tts, "available", return_value=True), \
             mock.patch.object(self.mod._tts, "synthesize_strict", side_effect=fake) as syn:
            r = self.client.post("/tts-stream", json={"text": LONG})
            body = r.get_data()
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["X-TTS-Pieces"], ",".join(str(len(p)) for p in pieces))
        self.assertEqual([c.args[0] for c in syn.call_args_list], pieces)   # first piece first, each made once
        self.assertEqual(self._frames(body), [fake(p) for p in pieces])

    def test_a_failing_first_piece_answers_502_and_no_voice_503(self):
        with mock.patch.object(self.mod._tts, "available", return_value=True), \
             mock.patch.object(self.mod._tts, "synthesize_strict", side_effect=self.mod._tts.TtsError("boom")):
            self.assertEqual(self.client.post("/tts-stream", json={"text": LONG}).status_code, 502)
        with mock.patch.object(self.mod._tts, "available", return_value=False):
            self.assertEqual(self.client.post("/tts-stream", json={"text": LONG}).status_code, 503)
        self.assertEqual(self.client.post("/tts-stream", json={"text": "  "}).status_code, 400)

    def test_a_later_piece_that_fails_ends_the_stream_with_what_was_made(self):
        calls = []

        def flaky(text, lang=None):
            calls.append(text)
            if len(calls) == 2:
                raise self.mod._tts.TtsError("boom")
            return b"\x00\x01"
        with mock.patch.object(self.mod._tts, "available", return_value=True), \
             mock.patch.object(self.mod._tts, "synthesize_strict", side_effect=flaky):
            r = self.client.post("/tts-stream", json={"text": LONG})
            body = r.get_data()
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self._frames(body), [b"\x00\x01"])


class PageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (DISPLAY / "templates" / "index.html").read_text(encoding="utf-8")

    def test_page_plays_pieces_as_they_arrive(self):
        h = self.html
        self.assertIn("fetch('/tts-stream'", h)
        self.assertNotIn("fetch('/tts',", h)
        self.assertIn("resp.body.getReader()", h)
        self.assertIn("getUint32(0, true)", h)                                  # 4-byte little-endian frame length
        self.assertIn("last = play(ab, nextAt);", h)                            # each piece right behind the last
        self.assertIn("if (blockEl._syncHook) blockEl._syncHook(_dur, ctx);   // text starts with the voice", h)
        self.assertLess(h.index("blockEl._syncHook(_dur, ctx)"), h.index("for (let i = 1; !stopped; i++)"))   # after piece 1

    def test_text_pace_follows_the_growing_estimate(self):
        h = self.html
        self.assertIn("blk._syncUpdate = dur => _paceUpdate(dur);", h)
        self.assertIn("function _paceUpdate(durSec)", h)
        self.assertIn("X-TTS-Pieces", h)

    def test_read_along_starts_with_the_first_piece_and_follows_the_estimate(self):
        h = self.html
        self.assertLess(h.index("last = play(first, _t0);"), h.index("_raStart(blockEl, _dur, ctx, _t0);"))
        self.assertIn("if (_ra && _ra.audioBlock === blockEl) _ra.dur = _dur;", h)
        i = h.index("const finish = () => {")
        self.assertIn("_raStop();", h[i:i + 150])

    def test_stop_stops_every_piece_and_the_download(self):
        self.assertIn("sources.forEach(s => { try { s.stop(); } catch (_) {} }); try { reader.cancel(); }", self.html)


class InstantAnswerTest(unittest.TestCase):
    """Instant answer, details after: --more sends a first line and tells the screens more is coming; a long answer
    in one call gets a TIP."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        import runtime_paths
        self._rt = mock.patch.object(runtime_paths, "RT", self.tmp.name)
        self._rt.start()
        import turn
        self.turn = turn
        self.posted, self.sent = [], []
        self._p = [mock.patch.object(turn.send, "main", lambda: self.sent.append(sys.stdin.read())),
                   mock.patch.object(turn, "_post_json_quiet", lambda path, body: self.posted.append(path))]
        for p in self._p:
            p.start()

    def tearDown(self):
        for p in self._p:
            p.stop()
        self._rt.stop()
        self.tmp.cleanup()

    def _run(self, *argv):
        import contextlib
        import io
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.turn.main(list(argv))
        return out.getvalue(), err.getvalue()

    def test_more_sends_the_line_and_tells_the_screens(self):
        out, _ = self._run("--narrate", "The door bursts open.", "--more")
        self.assertEqual(self.sent, ["The door bursts open."])
        self.assertEqual(self.posted, ["/dm-more"])
        self.assertNotIn("TIP", out)

    def test_the_rest_after_a_first_line_gets_no_tip_but_a_long_answer_alone_does(self):
        long = " ".join(["word"] * 80) + "."
        self._run("--narrate", "The door bursts open.", "--more")
        out, _ = self._run("--narrate", long)
        self.assertNotIn("TIP", out)                                   # the rest of a two-step answer
        out, _ = self._run("--narrate", long)
        self.assertIn("TIP: 80 words in one answer", out)             # no first line ahead of it
        out, _ = self._run("--narrate", "Short answer.")
        self.assertNotIn("TIP", out)

    def test_more_never_waits_or_pauses(self):
        _, err = self._run("--narrate", "Line.", "--more", "--pause", "Next: the ogre")
        self.assertIn("--more is a first line", err)
        self.assertNotIn("/dm-more", self.posted)

    def test_route_and_page(self):
        app = (DISPLAY / "dnd-display-app.py").read_text(encoding="utf-8")
        self.assertIn('@app.route("/dm-more", methods=["POST"])', app)
        self.assertIn('_broadcast({"dm_more": True})', app)
        html = (DISPLAY / "templates" / "index.html").read_text(encoding="utf-8")
        self.assertIn("if (payload.dm_more) _dmMoreComing();", html)
        self.assertIn("if (isTyping || charQueue.length || _heldItems.length) return;", html)   # after the line is shown
        self.assertIn("_showProcessingIndicator('the DM continues\\u2026');", html)

    def test_rules_ask_for_it_on_every_turn(self):
        skill = (REPO / "skills" / "dnd" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Instant answer, details after (hard rule, every turn, not only in combat)", skill)
        self.assertIn('--more`, no pause, no wait', skill)
        self.assertIn("effort: medium", skill.split("---")[1])
        self.assertIn("--more", (REPO / "skills" / "dnd" / "SKILL-scripts.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
