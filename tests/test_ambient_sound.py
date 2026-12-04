"""Ambient sound: the room tone of the place on the play screen.

Made in the browser with the Web Audio API (no sound files). It follows the
scene on screen, the weather, the time of day and combat; rain sounds muffled
indoors; it drops back while the narrator speaks; and one "Ambient sound"
setting (Off, Soft, Normal, Loud) is shared by every screen.
"""

from __future__ import annotations

import ast
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
DISPLAY = REPO / "skills" / "dnd" / "display"
SCRIPTS = REPO / "skills" / "dnd" / "scripts"
HTML = (DISPLAY / "templates" / "index.html").read_text(encoding="utf-8")
SETTINGS_HTML = (DISPLAY / "templates" / "settings.html").read_text(encoding="utf-8")
APP = (DISPLAY / "dnd-display-app.py").read_text(encoding="utf-8")
sys.path.insert(0, str(SCRIPTS))

import paths  # noqa: E402
import settings  # noqa: E402


def _js_object(name: str) -> str:
    m = re.search(r"const " + name + r" = \{(.*?)\n\};", HTML, re.S)
    assert m, name
    return m.group(1)


def _server_scenes() -> list[str]:
    m = re.search(r"^SCENES: dict\[str, dict\] = (\{.*?^\})", APP, re.S | re.M)
    return list(ast.literal_eval(m.group(1)))


class SettingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.patch = mock.patch.object(paths, "_root", lambda: Path(self.tmp.name))
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def test_default_is_normal_and_every_screen_gets_it(self):
        self.assertEqual(settings.load()["ambient_sound"], "normal")
        self.assertIn("ambient_sound", settings.DISPLAY_KEYS)
        self.assertEqual(settings.AMBIENT_LEVELS, ("off", "soft", "normal", "loud"))

    def test_levels_save_and_nonsense_is_refused(self):
        self.assertEqual(settings.save({"ambient_sound": "soft"})["ambient_sound"], "soft")
        for bad in ("max", True, 3, ""):
            with self.assertRaises(ValueError):
                settings.save({"ambient_sound": bad})

    def test_the_settings_page_shows_it_with_its_choices(self):
        self.assertIn('data-key="ambient_sound"', SETTINGS_HTML)
        self.assertIn('"ambient_sound": list(_settings.AMBIENT_LEVELS)', APP)


class PlayScreenTest(unittest.TestCase):
    def test_every_scene_the_server_can_show_has_a_sound(self):
        body = _js_object("_AMB_SCENES")
        have = set(re.findall(r"\b([a-z]+): \{", body))
        missing = [s for s in _server_scenes() if s not in have]
        self.assertEqual(missing, [], "scenes without ambient sound")

    def test_every_layer_a_scene_names_is_actually_made(self):
        body = _js_object("_AMB_SCENES")
        used = set(re.findall(r"([a-z]+): \.?\d", body)) | {"rain", "thunder", "pulse"}
        made = set(re.findall(r"name === '([a-z]+)'", HTML))
        self.assertEqual(sorted(used - made), [])

    def test_volume_levels_match_the_setting(self):
        m = re.search(r"const _AMB_VOLUME = \{([^}]*)\}", HTML)
        self.assertEqual(re.findall(r"([a-z]+):", m.group(1)), list(settings.AMBIENT_LEVELS))

    def test_noise_is_made_once_not_on_every_crackle(self):
        fn = re.search(r"function _ambBuf\(kind\) \{(.*?)\n\}", HTML, re.S).group(1)
        self.assertIn("if (_amb.bufs[kind]) return _amb.bufs[kind];", fn)

    def test_quieter_while_the_narrator_speaks_and_muffled_indoors(self):
        fn = re.search(r"function _ambMaster\(\) \{(.*?)\n\}", HTML, re.S).group(1)
        self.assertIn("_ttsActiveSource", fn)
        self.assertIn("_AMB_INDOORS.has(", fn)
        self.assertIn("name === 'rain' || name === 'thunder' ? _amb.muffle", HTML)

    def test_a_settings_change_reaches_the_sound_at_once(self):
        fn = re.search(r"function _applyDisplaySettings\(s\) \{(.*?)\n\}", HTML, re.S).group(1)
        self.assertIn("_ambRefresh()", fn)

    def test_sound_can_start_on_any_later_click_not_only_the_first(self):
        # A once-only listener meant: sound off at the first click, never on again without a reload.
        self.assertNotIn("_ambStart, { once: true", HTML)
        self.assertIn("document.removeEventListener(ev, _ambStart, true)", HTML)

    def test_the_old_removed_notes_are_gone(self):
        self.assertNotIn("ambient removed", HTML)
        self.assertNotIn("ambient removed", (DISPLAY / "audio.py").read_text(encoding="utf-8"))


class InnIsHeardOnceTheStoryIsThereTest(unittest.TestCase):
    """The server starts on "tavern" as a default. That default must stay silent
    (the story may start on a road), but a real inn scene must be announced, or
    the most common opening scene never gets its chatter and fire."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        import os
        os.environ.setdefault("DND_CAMPAIGN_ROOT", tempfile.mkdtemp())
        sys.path.insert(0, str(DISPLAY))
        spec = importlib.util.spec_from_file_location("dndapp_amb", DISPLAY / "dnd-display-app.py")
        cls.m = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(cls.m)
        except Exception as exc:                      # flask/deps absent
            raise unittest.SkipTest(f"display app not importable: {exc}")

    def setUp(self):
        self.m._scene_buffer = []
        self.m._current_scene_name = "tavern"
        self.m._scene_confirmed = False

    def test_one_stray_word_does_not_confirm_the_inn(self):
        self.assertIsNone(self.m._detect_scene("He orders an ale."))
        self.assertFalse(self.m._scene_confirmed)

    def test_a_narrated_inn_is_announced_once(self):
        got = self.m._detect_scene("The innkeeper wipes the bar. The hearth crackles. A flagon of mead lands on the table.")
        self.assertEqual((got["name"], got["confirmed"]), ("tavern", True))
        self.assertIsNone(self.m._detect_scene("The innkeeper laughs by the hearth."))   # only once

    def test_a_switch_is_confirmed(self):
        got = self.m._detect_scene("The forest closes in: oak and pine, moss, ferns, the canopy dark above the trees.")
        self.assertEqual(got["name"], "forest")
        self.assertTrue(got["confirmed"])


if __name__ == "__main__":
    unittest.main()
