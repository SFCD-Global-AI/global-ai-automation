"""First-tester simulation experience (2026-12-29).

A stranger's first 10 minutes: clear start screen PT/EN, visible
progress, editable example per task, approve/reject with consequence,
copyable summary, back/restart, guided break-it and simulated day,
accessibility quick buttons, kid mode kept, demo self-contained.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
QUICK = (ROOT / "QUICK_TEST.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")


class FirstScreenTests(unittest.TestCase):
    def test_start_here_bilingual_before_tasks(self):
        self.assertIn("Start here — your first test", DEMO)
        self.assertIn("Comece aqui — seu primeiro teste", DEMO)
        self.assertIn("approval stop / ponto de aprovação", DEMO)
        self.assertIn("Você é sempre quem manda", DEMO)
        self.assertLess(DEMO.index("start-here-title"),
                        DEMO.index("tasks-title"))

    def test_visible_progress_four_steps(self):
        for needle in ('id="progressSteps"', 'id="progressBar"',
                       'id="progressText"', "0 of 4 steps / 0 de 4 passos",
                       "updateProgress", 'aria-valuemax="4"'):
            self.assertIn(needle, DEMO)

    def test_restart_and_shareable_summary(self):
        for needle in ('id="restartAllBtn"', "Recomeçar tudo",
                       'id="shareOut"', 'id="copyShareBtn"',
                       "Copiar resumo", "navigator.clipboard"):
            self.assertIn(needle, DEMO)

    def test_accessibility_quick_buttons_and_kid_mode(self):
        for needle in ('id="largeTextTopBtn"', 'id="contrastTopBtn"',
                       'id="kidTopBtn"', "Modo criança",
                       'aria-pressed="false"', "@media (max-width:600px)",
                       "min-height:48px", "font-size:16px"):
            self.assertIn(needle, DEMO)


class TaskExperienceTests(unittest.TestCase):
    def test_editable_example_and_step_guide(self):
        for needle in ('id="taskExample"', "Filled example — edit it",
                       "Exemplo preenchido — pode editar",
                       "nothing leaves this page",
                       "nada sai desta página", "Step by step",
                       "Passo a passo"):
            self.assertIn(needle, DEMO)

    def test_decision_consequence_summary_and_back(self):
        for needle in ('id="taskSummary"', "Copyable final summary",
                       "Resumo final copiável", "My decision: ",
                       "Minha decisão: ", "choose another task",
                       "escolher outra tarefa", "progress.decision"):
            self.assertIn(needle, DEMO)


class GuidedExtrasTests(unittest.TestCase):
    def test_break_it_guided_with_restart(self):
        for needle in ('id="breakHint"', 'id="breakRestartBtn"',
                       "Recomeçar o desafio", "attempt(s) left",
                       "tentativa(s)"):
            self.assertIn(needle, DEMO)

    def test_day_guided_step_and_restart(self):
        for needle in ('id="dayNext"', 'id="dayRestartBtn"',
                       'id="dayHint"', "Próximo momento",
                       "Recomeçar o dia", "momento a momento"):
            self.assertIn(needle, DEMO)

    def test_certificate_copyable_with_decision(self):
        for needle in ('id="copyCertBtn"', "Copiar certificado",
                       "Decision at the approval stop",
                       "Decisão no ponto de aprovação"):
            self.assertIn(needle, DEMO)


class QuickTestGuideTests(unittest.TestCase):
    def test_quick_test_guide_bilingual_complete(self):
        for needle in ("10 minutes, no install",
                       "10 minutos, sem instalar",
                       "automation-toolkit doctor",
                       "Which task did you pick?",
                       "Qual tarefa você escolheu?",
                       "Onde confundiu você?",
                       "viveiro", "nunca aplica produto",
                       "WHAT_IT_DOES_NOT_DO.md"):
            self.assertIn(needle, QUICK)
        self.assertIn("[QUICK_TEST.md](QUICK_TEST.md)", README)
        self.assertNotIn("https://", DEMO)
        self.assertNotIn("fetch(", DEMO)
        self.assertLess(len(DEMO.encode("utf-8")), 120_000)


if __name__ == "__main__":
    unittest.main()
