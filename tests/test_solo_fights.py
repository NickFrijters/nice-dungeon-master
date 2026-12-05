"""Fights a solo character can survive, and allies who really fight.

Playtest, 5 December: a level 1 character alone against three kobolds was very
deadly. `xp.py plan` checks a fight against the party that is really there
(player characters plus NPC allies) and the difficulty dial before it starts,
and SKILL.md tells the DM to use it and to play allies as real combatants.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "dnd"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
_spec = importlib.util.spec_from_file_location("xp_plan", SCRIPTS / "xp.py")
xp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(xp)

KOBOLDS3 = [("kobold", "1/8", 3)]


class PlanTests(unittest.TestCase):
    def test_three_kobolds_against_lone_level1_is_too_hard(self):
        r = xp.plan_fight(1, 1, KOBOLDS3)
        self.assertEqual(r["rating"], "deadly")
        self.assertEqual(r["verdict"], "too hard")
        self.assertTrue(r["solo"])
        self.assertEqual(r["aim"], "easy")  # standard dial, one step lower solo
        self.assertEqual(r["fit_count"], 1)
        self.assertGreater(r["fit_count_with_ally"], r["fit_count"])

    def test_small_party_uses_next_multiplier(self):
        self.assertEqual(xp.plan_fight(1, 1, KOBOLDS3)["multiplier"], 2.5)
        self.assertEqual(xp.plan_fight(1, 1, [("kobold", "1/8", 1)])["multiplier"], 1.5)
        self.assertEqual(xp.plan_fight(1, 4, KOBOLDS3)["multiplier"], 2.0)
        self.assertEqual(xp.plan_fight(1, 6, KOBOLDS3)["multiplier"], 1.5)

    def test_capable_ally_makes_the_fight_easier(self):
        alone = xp.plan_fight(1, 1, KOBOLDS3)
        helped = xp.plan_fight(1, 1, KOBOLDS3, allies=[("Linan", "1/4")])
        self.assertFalse(helped["solo"])
        self.assertEqual(helped["rating"], "hard")
        self.assertGreater(helped["fit_count"], alone["fit_count"])

    def test_weak_ally_counts_half(self):
        r = xp.plan_fight(1, 1, KOBOLDS3, allies=[("villager", "0")])
        self.assertEqual(r["members"], 1.5)
        self.assertTrue(r["solo"])

    def test_dial_moves_the_aim(self):
        aims = {d: xp.plan_fight(3, 4, [("goblin", "1/4", 4)], dial=d)["aim"]
                for d in ("easy", "standard", "hard", "deadly")}
        self.assertEqual(aims, {"easy": "easy", "standard": "medium",
                                "hard": "hard", "deadly": "deadly"})

    def test_normal_party_fight_is_ok(self):
        self.assertEqual(xp.plan_fight(3, 4, [("goblin", "1/4", 4)])["verdict"], "ok")

    def test_no_solo_step_down_from_level5(self):
        self.assertEqual(xp.plan_fight(5, 1, [("orc", "1/2", 1)])["aim"], "medium")

    def test_cli_json(self):
        out = subprocess.run(
            [sys.executable, str(SCRIPTS / "xp.py"), "plan", "--level", "1", "--players", "1",
             "--monsters", "kobold:1/8:3", "--allies", "Linan Swift:1/4", "--json"],
            capture_output=True, text=True, encoding="utf-8", check=True).stdout
        self.assertEqual(json.loads(out)["verdict"], "too hard")

    def test_cli_text_names_the_fit(self):
        out = subprocess.run(
            [sys.executable, str(SCRIPTS / "xp.py"), "plan", "--level", "1", "--players", "1",
             "--monsters", "kobold:1/8:3"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
        self.assertIn("TOO HARD", out)
        self.assertIn("up to 1× kobold", out)


class SkillTextTests(unittest.TestCase):
    def setUp(self):
        self.skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")

    def test_dm_checks_fights_before_they_start(self):
        self.assertIn("Fights the party can survive", self.skill)
        self.assertIn("xp.py plan", self.skill)
        self.assertIn("Never fix it later by fudging dice", self.skill)

    def test_allies_fight_for_real(self):
        self.assertIn("Allies fight for real", self.skill)
        self.assertIn("Help action", self.skill)

    def test_documented_in_scripts_and_commands(self):
        self.assertIn("xp.py plan", (SKILL / "SKILL-scripts.md").read_text(encoding="utf-8"))
        self.assertIn("xp.py plan", (SKILL / "SKILL-commands.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
