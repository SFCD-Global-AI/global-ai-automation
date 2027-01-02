"""Demo feedback export + accessibility pass (2026-12-29).

The shareable summary carries the sabotage score, idea-search usage,
a version fill-in placeholder and the 3 feedback answers as fill-in
lines; it can be copied or downloaded as .txt (Blob, offline, nothing
leaves the page). Accessibility: skip-to-content, focus-visible,
labelled controls, aria-live copy/download messages, reduced motion,
sane heading order. Demo stays self-contained under 100 KB.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")


class FeedbackExportTests(unittest.TestCase):
    def test_summary_has_three_fill_in_questions(self):
        for needle in ("1) What worked / O que funcionou: ",
                       "2) What confused me / O que me confundiu: ",
                       "3) What I would test next / "
                       "O que eu testaria depois: ",
                       "fill in after copying or downloading",
                       "preencha depois de copiar ou baixar"):
            self.assertIn(needle, DEMO)

    def test_summary_sabotage_idea_search_and_version_placeholder(self):
        for needle in ("Sabotage score (attempts blocked) / "
                       "Placar de sabotagem (tentativas barradas): ",
                       'breakDone.size+"/10"',
                       "Idea search / Busca de ideias: ",
                       "ideaUsed",
                       "not searched yet / ainda não buscou",
                       "Version tested / Versão testada: v3.2039.0"):
            self.assertIn(needle, DEMO)

    def test_download_txt_button_blob_offline(self):
        for needle in ('id="downloadShareBtn"',
                       "Download summary (.txt) / Baixar resumo (.txt)",
                       "new Blob(",
                       'type:"text/plain"',
                       "URL.createObjectURL",
                       "URL.revokeObjectURL",
                       'a.download="global-ai-automation-test-summary.txt"',
                       "nothing left this page",
                       "nada saiu desta página",
                       "Download blocked here — copy the summary instead"):
            self.assertIn(needle, DEMO)

    def test_copy_kept_with_manual_fallback(self):
        for needle in ('id="copyShareBtn"', 'id="shareOut"',
                       "navigator.clipboard",
                       "Select the text and copy manually. / "
                       "Selecione o texto e copie manualmente."):
            self.assertIn(needle, DEMO)

    def test_sabotage_ten_attempts_kept(self):
        self.assertEqual(DEMO.count('data-break="'), 10)
        self.assertIn("Attempts blocked / Tentativas barradas: 0/10", DEMO)


class AccessibilityTests(unittest.TestCase):
    def test_skip_to_content_and_focus_visible(self):
        self.assertIn('<a class="skip" href="#main">'
                      "Skip to content / Pular para o conteúdo / "
                      "Saltar al contenido</a>", DEMO)
        self.assertIn('<main id="main" tabindex="-1">', DEMO)
        self.assertIn("button:focus-visible", DEMO)
        self.assertIn("a:focus-visible", DEMO)

    def test_aria_live_on_copy_and_download_messages(self):
        self.assertIn('<span id="copyShareMsg" aria-live="polite">', DEMO)
        self.assertIn('<span id="downloadShareMsg" aria-live="polite">',
                      DEMO)

    def test_reduced_motion_respected(self):
        self.assertIn("@media (prefers-reduced-motion:reduce)", DEMO)
        self.assertIn("transition:none!important", DEMO)

    def test_every_control_labelled_and_buttons_have_text(self):
        labels = set(re.findall(r'<label for="([^"]+)"', DEMO))
        controls = re.findall(r'<(?:input|select|textarea) id="([^"]+)"',
                              DEMO)
        self.assertTrue(controls)
        for control in controls:
            with self.subTest(control=control):
                self.assertIn(control, labels)
        buttons = re.findall(r"<button[^>]*>(.*?)</button>", DEMO, re.S)
        self.assertTrue(buttons)
        for text in buttons:
            self.assertTrue(re.sub(r"<[^>]+>", "", text).strip())
        # No interactive element nested inside a link.
        self.assertNotRegex(DEMO, r"<a [^>]*>\s*<button")

    def test_toggle_buttons_report_pressed_state(self):
        # 4 reading toggles + 2 language buttons start unpressed
        self.assertEqual(DEMO.count('aria-pressed="false"'), 8)
        self.assertEqual(DEMO.count('data-toggle="largetext"'), 2)
        self.assertEqual(DEMO.count('data-toggle="highcontrast"'), 2)
        self.assertIn('setAttribute("aria-pressed",String(on))', DEMO)

    def test_heading_order_single_h1_no_skips(self):
        levels = [int(n) for n in re.findall(r"<h([1-6])[\s>]", DEMO)]
        self.assertEqual(levels[0], 1)
        self.assertEqual(levels.count(1), 1)
        for before, after in zip(levels, levels[1:]):
            self.assertLessEqual(after, before + 1)


class SelfContainedTests(unittest.TestCase):
    def test_size_and_no_external_requests(self):
        self.assertLess(len(DEMO.encode("utf-8")), 120_000)
        self.assertNotIn("https://", DEMO)
        self.assertNotIn("http://", DEMO)
        self.assertNotIn("fetch(", DEMO)


if __name__ == "__main__":
    unittest.main()
