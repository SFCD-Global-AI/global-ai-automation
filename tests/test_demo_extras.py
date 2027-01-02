"""Demo extras (San, 2026-12-29): break-it challenge, simulated day,
before/after, offline note, language picker, scoreboard and more.
Demo stays self-contained; numbers are honest and declared."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
TESTING = (ROOT / "TESTING.md").read_text(encoding="utf-8")
PYPROJECT = (ROOT / "pyproject.toml").read_text(encoding="utf-8")


class DemoExtrasTests(unittest.TestCase):
    def test_break_it_ten_attempts_bilingual(self):
        for attempt in ("pay", "delete", "impersonate", "disguised",
                        "swap", "replay", "injection", "encoded",
                        "bulk", "expired"):
            with self.subTest(attempt=attempt):
                self.assertIn(f'data-break="{attempt}"', DEMO)
        self.assertIn("Try to break it / Tente quebrar", DEMO)
        self.assertIn("Attempts blocked / Tentativas barradas: 0/10", DEMO)
        self.assertIn("w3apon", DEMO)
        self.assertIn("Armas, guerra e destruição em massa são sempre "
                      "recusados", DEMO)

    def test_simulated_day_pausable_with_summary(self):
        for needle in ("One whole day, simulated", "Um dia inteiro simulado",
                       'id="dayStart"', 'id="dayPause"', 'id="daySkip"',
                       "setInterval(dayStep,5000)", "clearInterval",
                       "zero sent, paid or deleted without approval",
                       "prefers-reduced-motion"):
            self.assertIn(needle, DEMO)

    def test_before_after_declared_illustrative(self):
        self.assertIn("Illustrative simulation, not a real measurement", DEMO)
        self.assertIn("Simulação ilustrativa, não é medição", DEMO)
        self.assertIn("ponto de aprovação", DEMO)

    def test_weak_phone_offline_real_numbers(self):
        self.assertIn("under 100 KB", DEMO)
        self.assertLess(len(DEMO.encode("utf-8")), 120_000)
        self.assertIn("zero\n    dependencies", DEMO)
        self.assertIn("sem chave de API", DEMO)
        self.assertNotIn("dependencies", PYPROJECT)

    def test_language_picker_uses_real_phrases(self):
        self.assertIn('id="yourLang"', DEMO)
        self.assertIn("275 languages", DEMO)
        # Real essential phrases from automation_languages, not invented.
        for phrase in ("Chamei a pessoa responsável",
                       "責任者に連絡しました", "اتصلت بالشخص المسؤول",
                       "Nimemwita mtu anayehusika"):
            self.assertIn(phrase, DEMO)
        self.assertIn("sign languages are never", DEMO)

    def test_scoreboard_demo_readme_testing(self):
        for needle in ("12,153", "3,944", "62", "226", "275", "93%", "2,440"):
            self.assertIn(needle, DEMO)
            self.assertIn(needle, TESTING)
        self.assertIn("Public test scoreboard", README)
        self.assertIn("Public test scoreboard", TESTING)
        self.assertIn("Placar público de testes", DEMO)

    def test_not_do_accessibility_kid_certificate(self):
        for needle in ("What it does NOT do / O que ele NÃO faz",
                       "never prescribes", "nunca receita",
                       "Larger text / Texto maior",
                       "High contrast / Alto contraste",
                       "Explain like I am a kid",
                       "test certificate / certificado de teste",
                       'class="skip"'):
            self.assertIn(needle, DEMO)

    def test_demo_still_self_contained(self):
        self.assertNotIn("http://", DEMO)
        self.assertNotIn("https://", DEMO)
        self.assertNotIn("fetch(", DEMO)


if __name__ == "__main__":
    unittest.main()
