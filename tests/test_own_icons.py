"""The display draws only icons made for this project.

The painted PNG icons inherited from upstream were replaced by a hand-drawn
SVG set (scripts/make_icons.py). These tests keep it that way: nothing points
at an icon that is not there, no painted PNG creeps back in, and the files on
disk are exactly what the generator draws, so a hand edit to one SVG cannot
silently drift from the source.
"""
from __future__ import annotations

import importlib.util
import os
import pathlib
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
DISPLAY = ROOT / "skills" / "dnd" / "display"
ICONS = DISPLAY / "icons"
TEMPLATES = DISPLAY / "templates"
# Made by scripts/make_brand_icons.py; browsers need these as PNG/ICO.
BRAND = {"app_icon_32.png", "app_icon_180.png", "app_icon_192.png",
         "logo_primary_fullcolor.png", "favicon.ico"}


def _generator():
    spec = importlib.util.spec_from_file_location("make_icons", ROOT / "scripts" / "make_icons.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class IconSetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gen = _generator()

    def test_only_own_icons_and_brand_files_ship(self):
        files = {p.name for p in ICONS.iterdir() if p.is_file()}
        expected = BRAND | {f"{n}.svg" for n in self.gen.ICONS}
        self.assertEqual(sorted(files - expected), [], "unexpected file in icons/")
        self.assertEqual(sorted(expected - files), [], "icon missing from icons/")

    def test_svg_files_match_the_generator(self):
        for name in self.gen.ICONS:
            on_disk = (ICONS / f"{name}.svg").read_text(encoding="utf-8")
            self.assertEqual(on_disk, self.gen.svg(name),
                             f"{name}.svg differs; run python scripts/make_icons.py")

    def test_every_svg_is_well_formed(self):
        for name in self.gen.ICONS:
            root = ET.fromstring(self.gen.svg(name))
            self.assertEqual(root.get("viewBox"), "0 0 64 64", name)

    def test_every_referenced_icon_exists(self):
        refs = set()
        for tpl in TEMPLATES.glob("*.html"):
            src = tpl.read_text(encoding="utf-8")
            refs |= set(re.findall(r"/icons/([A-Za-z0-9_]+\.(?:svg|png|ico))", src))
            if tpl.name == "index.html":
                # icons named in tables and built as '/icons/' + name + '.svg'
                for m in re.findall(r"(?:return|icon:|:)\s*'((?:class_)?[a-z_]+)'", src):
                    if (ICONS / f"{m}.svg").exists() or m in self.gen.ICONS:
                        refs.add(f"{m}.svg")
        self.assertTrue(refs, "no icon references found — the scan is blind")
        missing = sorted(r for r in refs if not (ICONS / r).exists())
        self.assertEqual(missing, [])

    def test_dynamic_icon_paths_use_svg(self):
        src = (TEMPLATES / "index.html").read_text(encoding="utf-8")
        self.assertNotRegex(src, r"'/icons/'\s*\+\s*\w+\s*\+\s*'\.png'")

    def test_every_class_has_an_icon(self):
        src = (TEMPLATES / "index.html").read_text(encoding="utf-8")
        table = re.search(r"_CLASS_ICONS = \{(.*?)\};", src, re.S)
        self.assertIsNotNone(table)
        for name in re.findall(r"'(class_[a-z]+)'", table.group(1)):
            self.assertIn(name, self.gen.ICONS)


class SvgIsServedAsAnImageTests(unittest.TestCase):
    """A browser will not draw an <img> whose SVG arrives with the wrong type,
    and Windows' registry can supply the wrong type."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("DND_CAMPAIGN_ROOT", tempfile.mkdtemp())
        sys.path.insert(0, str(DISPLAY))
        spec = importlib.util.spec_from_file_location("dndapp_icons", DISPLAY / "dnd-display-app.py")
        cls.m = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(cls.m)
        except Exception as exc:                      # flask/deps absent
            raise unittest.SkipTest(f"display app not importable: {exc}")

    def test_svg_content_type(self):
        r = self.m.app.test_client().get("/icons/heal.svg")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.headers["Content-Type"].startswith("image/svg+xml"))
        r.close()


if __name__ == "__main__":
    unittest.main()
