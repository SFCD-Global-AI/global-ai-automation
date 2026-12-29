"""The 10-minute demo offers different tasks per audience (San, 2026-12-29).

One chosen task is the tester's 10 minutes; every task must show
green/yellow/red and a simulated approve/reject stop, in EN and PT,
with the demo staying self-contained (no external links or requests).
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")

TASKS = ("shop", "home", "school", "health", "farm", "accessibility",
         "disaster")


class DemoTaskTests(unittest.TestCase):
    def test_all_tasks_present_with_buttons(self):
        for task in TASKS:
            with self.subTest(task=task):
                self.assertIn(f'data-task="{task}"', DEMO)
                self.assertIn(f"{task}:{{en:", DEMO)

    def test_each_task_bilingual_with_levels_and_stop(self):
        for task in TASKS:
            with self.subTest(task=task):
                start = DEMO.index(f"{task}:{{en:")
                block = DEMO[start:start + 4000]
                for needle in ("green:", "yellow:", "red:", "stop:",
                               "approve:", "reject:", "approved:",
                               "rejected:", "pt:{"):
                    self.assertIn(needle, block)

    def test_invite_says_choose_your_task_10_minutes(self):
        self.assertIn("choose your task, 10 minutes", DEMO)
        self.assertIn("Escolha sua tarefa de 10 minutos", DEMO)

    def test_demo_stays_self_contained(self):
        self.assertNotIn("http://", DEMO)
        self.assertNotIn("https://", DEMO)
        self.assertNotIn("fetch(", DEMO)

    def test_safety_wording_in_tasks(self):
        # Medical robot never prescribes; disaster rumor is not relayed;
        # child pickup and consent rules are explicit, EN and PT.
        for needle in ("never prescribes", "nunca prescreve",
                       "not relayed as fact", "não é repassado como fato",
                       "not on the authorized list",
                       "fora da lista de autorizados",
                       "Consent first", "Consentimento primeiro"):
            self.assertIn(needle, DEMO)


if __name__ == "__main__":
    unittest.main()
