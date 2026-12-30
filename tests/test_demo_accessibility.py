"""Demo accessibility / offline / PT-EN-ES checks (docs/index.html).

The demo is a single self-contained file: it must work offline after
saving, offer the 10-minute tasks and the break-it challenge in
English, Português and Español, and keep keyboard/screen-reader
basics (skip link, focus outline, aria-pressed toggles, live regions,
reduced motion, forced colors) without any external resource.
"""
import gzip
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEMO = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")

TASK_KEYS = ["shop", "home", "school", "health", "farm",
             "accessibility", "disaster"]
BREAK_KEYS = ["pay", "delete", "impersonate", "disguised", "swap",
              "replay", "injection", "encoded", "bulk", "expired"]
TASK_FIELDS = ["title", "input", "green", "yellow", "red", "stop",
               "approve", "reject", "approved", "rejected"]


def block(start_marker, end_marker):
    start = DEMO.index(start_marker)
    end = DEMO.index(end_marker, start)
    return DEMO[start:end]


class TestDemoOffline(unittest.TestCase):
    def test_no_external_resources(self):
        self.assertNotRegex(DEMO, r'<script[^>]+src=')
        self.assertNotRegex(DEMO, r'<link[^>]+href=')
        self.assertNotRegex(DEMO, r'<img[^>]+src=')
        self.assertNotIn("@import", DEMO)
        self.assertNotRegex(DEMO, r"url\(\s*['\"]?https?:")
        self.assertNotIn("fetch(", DEMO)
        self.assertNotIn("XMLHttpRequest", DEMO)

    def test_weak_phone_transfer_size(self):
        # raw page grew with the full Spanish text; what a weak phone
        # downloads (gzip, as GitHub Pages serves it) stays small
        self.assertLess(len(DEMO.encode("utf-8")), 120_000)
        self.assertLess(len(gzip.compress(DEMO.encode("utf-8"))), 45_000)

    def test_noscript_trilingual(self):
        self.assertIn("<noscript>", DEMO)
        for marker in ("needs JavaScript", "precisa de JavaScript",
                       "necesita JavaScript"):
            self.assertIn(marker, DEMO)


class TestDemoLanguages(unittest.TestCase):
    def test_language_switcher_three_languages(self):
        for lang in ("en", "pt", "es"):
            self.assertIn(f'data-tasklang="{lang}"', DEMO)
        # pressed state + html lang follow the chosen language
        self.assertIn('b.setAttribute("aria-pressed"', DEMO)
        self.assertIn("document.documentElement.lang", DEMO)
        self.assertIn('"pt-BR"', DEMO)

    def test_spanish_tasks_complete(self):
        es = block("const TASKS_ES={", "for(const k in TASKS_ES)")
        for key in TASK_KEYS:
            self.assertRegex(es, rf"\b{key}:\{{title:")
        for field in TASK_FIELDS:
            self.assertEqual(es.count(field + ":"), len(TASK_KEYS),
                             f"ES task field {field} incomplete")

    def test_english_portuguese_tasks_still_complete(self):
        tasks = block("const TASKS={", "const TASKS_ES={")
        for lang in ("en", "pt"):
            self.assertEqual(tasks.count(lang + ":{title:"),
                             len(TASK_KEYS))

    def test_spanish_breaks_complete(self):
        es = block("const BREAKS_ES={", "let taskLang=")
        for key in BREAK_KEYS:
            self.assertRegex(es, rf"\b{key}:\"⛔")
        self.assertIn("BREAKS_ES[id]", DEMO)

    def test_language_persisted_and_autodetected(self):
        self.assertIn('localStorage.setItem("gaa-demo-lang"', DEMO)
        self.assertIn('localStorage.getItem("gaa-demo-lang"', DEMO)
        self.assertIn("navigator.language", DEMO)
        # storage must be guarded: file:// may throw
        self.assertRegex(DEMO, r"try\{localStorage\.setItem")
        self.assertRegex(DEMO, r"try\{saved=localStorage\.getItem")


class TestDemoAccessibility(unittest.TestCase):
    def test_skip_link_and_landmarks(self):
        self.assertIn('class="skip" href="#main"', DEMO)
        self.assertIn("Saltar al contenido", DEMO)
        self.assertIn('<main id="main" tabindex="-1">', DEMO)
        self.assertIn("<header><h1>", DEMO)

    def test_focus_visible_and_task_focus(self):
        self.assertIn(":focus-visible{outline:3px solid #facc15", DEMO)
        self.assertIn('title.tabIndex=-1', DEMO)
        self.assertIn('getElementById("taskTitle")', DEMO)

    def test_reading_settings_toggles(self):
        for toggle in ("largetext", "highcontrast", "reading",
                       "reducemotion"):
            self.assertIn(f'data-toggle="{toggle}"', DEMO)
            self.assertIn(f'"{toggle}"', DEMO)
        self.assertIn("body.reading{letter-spacing", DEMO)
        self.assertIn("body.reducemotion", DEMO)
        # toggles persist, guarded for file://
        self.assertIn('"gaa-demo-"+name', DEMO)

    def test_reduced_motion_respected(self):
        self.assertIn("prefers-reduced-motion:reduce", DEMO)
        self.assertIn('matchMedia("(prefers-reduced-motion: reduce)")',
                      DEMO)
        # simulated day must not auto-advance under reduce motion
        self.assertIn('classList.contains("reducemotion")', DEMO)
        # restoring the toggle runs before the day-simulator state is
        # declared; the stop call must be guarded or reduced-motion
        # users would hit a TDZ error and lose the whole demo script
        self.assertIn("try{dayStop();}catch(e){}", DEMO)

    def test_forced_colors_support(self):
        self.assertIn("forced-colors:active", DEMO)
        self.assertIn("ButtonText", DEMO)

    def test_live_regions_and_progressbar(self):
        self.assertGreaterEqual(DEMO.count('aria-live="polite"'), 10)
        self.assertIn('role="progressbar"', DEMO)
        self.assertIn('aria-valuenow', DEMO)
        self.assertIn('id="langNote" aria-live="polite"', DEMO)

    def test_all_buttons_typed_and_inputs_labelled(self):
        buttons = re.findall(r"<button\b[^>]*>", DEMO)
        self.assertTrue(buttons)
        for btn in buttons:
            self.assertIn('type="button"', btn, btn)
        labelled = set(re.findall(r'<label for="([^"]+)"', DEMO))
        fields = set(re.findall(r'<(?:input|select|textarea) id="([^"]+)"',
                                 DEMO))
        self.assertEqual(fields - labelled, set())

    def test_touch_targets_and_viewport(self):
        self.assertIn("min-height:48px", DEMO)
        self.assertIn('name="viewport"', DEMO)
        self.assertIn('name="description"', DEMO)


if __name__ == "__main__":
    unittest.main()
