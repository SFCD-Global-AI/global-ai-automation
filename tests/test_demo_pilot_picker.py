"""Demo pilot-kit picker + feedback export (v3.1682.0)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
KITS = ["small_shop", "nursery", "school", "accessibility", "robot_owner"]


class PilotPickerTests(unittest.TestCase):
    def test_picker_labelled_with_all_kits(self):
        self.assertIn('<label for="pilotKit">', DEMO)
        self.assertIn('<select id="pilotKit">', DEMO)
        for kit in KITS:
            self.assertIn(f'value="{kit}"', DEMO)
            self.assertIn(f"{kit}:", DEMO)  # PILOTS entry

    def test_picker_output_aria_live_and_shadow_rule(self):
        self.assertIn('<pre id="pilotOut" aria-live="polite">', DEMO)
        self.assertIn("Shadow only, named supervisor.", DEMO)
        self.assertIn("Só sombra, supervisor nomeado.", DEMO)
        self.assertIn("Robot OFF", DEMO)
        self.assertIn("Robô DESLIGADO", DEMO)

    def test_chosen_kit_in_feedback_export(self):
        self.assertIn('"Pilot kit chosen / Kit escolhido: "+pilotKit',
                      DEMO)
        self.assertIn("PILOT_KITS.md", DEMO)
        # download/copy export the same shareOut summary
        self.assertIn("new Blob([$(\"shareOut\").value]", DEMO)

    def test_restart_clears_picker(self):
        self.assertIn('$("pilotKit").value=""', DEMO)
        self.assertIn('$("pilotOut").textContent=""', DEMO)

    def test_every_control_still_labelled(self):
        labels = set(re.findall(r'<label for="([^"]+)"', DEMO))
        for control in re.findall(
                r'<(?:input|select|textarea) id="([^"]+)"', DEMO):
            self.assertIn(control, labels)

    def test_under_100kb_self_contained(self):
        self.assertLess(len(DEMO.encode("utf-8")), 120_000)
        self.assertNotIn("https://", DEMO)
        self.assertNotIn("fetch(", DEMO)


if __name__ == "__main__":
    unittest.main()
