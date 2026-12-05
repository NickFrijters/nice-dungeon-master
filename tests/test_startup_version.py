"""Startup always runs the newest version (playtest, 5 December 2026): the start screen warns when the
installed game is older than the newest published one, the launcher stops every old display and checks the
version that answers, and the sync script updates the installed plugin, not just the code."""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
DISPLAY = REPO / "skills" / "dnd" / "display"
SCRIPTS = REPO / "skills" / "dnd" / "scripts"


def _bash():
    found = shutil.which("bash")
    return found if found and "system32" not in found.lower() else None


class StartScreenWarnsAboutOldVersionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        (root / "campaigns").mkdir()
        cls._env = {k: os.environ.get(k) for k in ("DND_CAMPAIGN_ROOT", "DND_RUNTIME_DIR", "DND_UPDATE_CHECK")}
        os.environ["DND_CAMPAIGN_ROOT"] = str(root)
        os.environ["DND_RUNTIME_DIR"] = str(root / ".runtime")
        os.environ["DND_UPDATE_CHECK"] = "on"
        sys.path.insert(0, str(SCRIPTS))
        sys.path.insert(0, str(DISPLAY))
        import paths
        import runtime_paths
        (root / ".runtime").mkdir(exist_ok=True)
        cls._rt_patch = mock.patch.object(runtime_paths, "RT", str(root / ".runtime"))
        cls._rt_patch.start()
        cls._root_patch = mock.patch.object(paths, "_root", lambda: root)
        cls._root_patch.start()
        spec = importlib.util.spec_from_file_location("display_app_startup_version", DISPLAY / "dnd-display-app.py")
        cls.mod = importlib.util.module_from_spec(spec)
        sys.modules["display_app_startup_version"] = cls.mod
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

    def _health_with_latest(self, latest):
        fresh = {"version": latest, "checked": 10 ** 12, "busy": False}       # "just checked": no network call
        with mock.patch.dict(self.mod._latest, fresh), mock.patch.object(self.mod, "_app_version", lambda: "2.64.0"):
            return self.client.get("/menu/health").get_json()

    def test_an_older_version_says_so_on_the_start_screen(self):
        h = self._health_with_latest("2.66.0")
        upd = next(c for c in h["checks"] if c["id"] == "update")
        self.assertFalse(upd["ok"])
        self.assertIn("older version (2.64.0)", upd["label"])
        self.assertIn("2.66.0", upd["label"])
        self.assertIn("/plugin update dm@nice-dungeon-master", upd["hint"])
        self.assertEqual(h["latest"], "2.66.0")
        self.assertEqual(h["checks"][0]["id"], "update")                                      # first, where it is seen

    def test_same_or_unknown_version_shows_no_warning(self):
        for latest in ("2.64.0", "2.9.9", None):
            h = self._health_with_latest(latest)
            self.assertNotIn("update", {c["id"] for c in h["checks"]}, latest)
            self.assertIsNone(h["latest"])

    def test_versions_compare_as_numbers(self):
        self.assertGreater(self.mod._ver_tuple("2.100.0"), self.mod._ver_tuple("2.65.0"))

    def test_the_check_can_be_turned_off(self):
        with mock.patch.dict(os.environ, {"DND_UPDATE_CHECK": "off"}), \
             mock.patch.dict(self.mod._latest, {"version": "9.0.0"}):
            self.assertIsNone(self.mod._latest_version())

    def test_the_menu_marks_an_old_version(self):
        html = (DISPLAY / "templates" / "menu.html").read_text(encoding="utf-8")
        self.assertIn("h.latest ? ' old' : ''", html)


class LauncherStopsOldDisplaysTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.start = (DISPLAY / "start-display.sh").read_text(encoding="utf-8")
        cls.stop = (DISPLAY / "stop-displays.sh").read_text(encoding="utf-8")

    def test_every_old_display_is_stopped_also_on_windows(self):
        self.assertIn('bash "$DISPLAY_DIR/stop-displays.sh" || exit 1', self.start)
        self.assertIn("powershell.exe", self.stop)                        # Git Bash's pkill cannot see python.exe
        self.assertIn("Get-NetTCPConnection -LocalPort", self.stop)       # whatever still listens on the port
        self.assertIn("app.pid", self.stop)
        self.assertIn("/ping", self.stop)                                 # waits until nothing answers any more

    def test_the_launcher_checks_the_version_that_answers(self):
        self.assertIn("/menu/health", self.start)
        self.assertIn("EXPECTED_VERSION", self.start)
        self.assertIn("WARNING: the display that answers is version", self.start)

    def test_the_app_refuses_to_run_next_to_another_display(self):
        app = (DISPLAY / "dnd-display-app.py").read_text(encoding="utf-8")
        self.assertIn("Another display is already running on port", app)

    def test_dev_restart_uses_the_same_stop(self):
        self.assertIn("stop-displays.sh", (REPO / "scripts" / "dev-restart.sh").read_text(encoding="utf-8"))

    @unittest.skipUnless(_bash(), "bash not available")
    def test_the_scripts_parse(self):
        for sh in (DISPLAY / "start-display.sh", DISPLAY / "stop-displays.sh", REPO / "scripts" / "sync.sh"):
            r = subprocess.run([_bash(), "-n", str(sh)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{sh.name}: {r.stderr}")


class SyncUpdatesThePluginTest(unittest.TestCase):
    def test_sync_pulls_and_updates_the_installed_plugin(self):
        text = (REPO / "scripts" / "sync.sh").read_text(encoding="utf-8")
        i_pull = text.index("git pull --ff-only origin main")
        i_upd = text.index('claude plugin update "$PLUGIN"')
        self.assertLess(i_pull, i_upd)
        self.assertIn('PLUGIN="dm@$MARKET"', text)
        self.assertIn('claude plugin marketplace update "$MARKET"', text)
        self.assertIn("plugins/cache/$MARKET/dm", text)


if __name__ == "__main__":
    unittest.main()
