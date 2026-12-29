"""Tests for the one-button app, installers, demo and materials."""
import json
import pathlib
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

import automation_app
import automation_toolkit as tk

ROOT = pathlib.Path(__file__).parent.parent


class TestAppHandle(unittest.TestCase):
    def test_status_matches_code(self):
        s = automation_app.status()
        self.assertEqual(s["version"], tk.__version__)
        self.assertEqual(s["recipes"], len(tk.list_recipes()))
        self.assertEqual(s["languages"], 275)

    def test_start_plans_only(self):
        r = automation_app.handle("start", {"purpose": "home",
                                            "watcher_present": True})
        self.assertTrue(r["ok"])

    def test_levels(self):
        for level in ("green", "yellow", "red"):
            self.assertIn("level", automation_app.handle("level", {"level": level}))
        with self.assertRaises(ValueError):
            automation_app.handle("level", {"level": "purple"})

    def test_phrases_and_sector(self):
        self.assertEqual(
            automation_app.handle("phrases", {"language": "pt"})["code"], "pt")
        for sector in automation_app.SECTORS:
            self.assertEqual(
                automation_app.handle("sector", {"sector": sector})["sector"],
                sector)
        with self.assertRaises(ValueError):
            automation_app.handle("sector", {"sector": "weapons"})

    def test_safety_lab(self):
        lab = automation_app.safety_lab()
        self.assertEqual([a["id"] for a in lab["deduplicate_actions"]["kept"]],
                         ["a", "c"])
        self.assertTrue(lab["audit_chain"]["verify"])
        self.assertEqual(lab["prioritize_actions"][0]["action"]["id"], "safe")
        self.assertTrue(lab["rollback_plan"]["manual_review"])

    def test_recipes_search_and_unknown_action(self):
        self.assertGreater(
            automation_app.handle("recipes", {"query": "reminder"})["count"], 0)
        with self.assertRaises(ValueError):
            automation_app.handle("pay-everyone", {})

    def test_app_html_is_local_and_honest(self):
        self.assertIn("Nada é enviado", automation_app.APP_HTML)
        self.assertNotIn("http://", automation_app.APP_HTML.replace(
            "http://127.0.0.1", ""))


class TestAppHttp(unittest.TestCase):
    def test_http_round_trip(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), automation_app.Handler)
        port = server.server_address[1]
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as resp:
                self.assertEqual(resp.status, 200)
                self.assertIn("GLOBAL AI AUTOMATION",
                              resp.read().decode("utf-8"))
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/status", data=b"{}",
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as resp:
                body = json.loads(resp.read())
            self.assertTrue(body["ok"])
            self.assertEqual(body["result"]["recipes"], len(tk.list_recipes()))
        finally:
            server.shutdown()
            server.server_close()


class TestInstallersDemoMaterials(unittest.TestCase):
    def test_installers_exist_and_are_safe(self):
        sh = (ROOT / "install.sh").read_text(encoding="utf-8")
        ps = (ROOT / "install.ps1").read_text(encoding="utf-8")
        for text in (sh, ps):
            self.assertIn("pip install --user", text)
            self.assertIn("automation_cli doctor", text)
            self.assertNotIn("sudo", text)

    def test_demo_sections_and_links(self):
        demo = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        for needle in ("Safety lab", "Sectors", "automation-toolkit app",
                       "global-ai-automation-project", "ko-fi.com"):
            self.assertIn(needle, demo)

    def test_materials_honest(self):
        for name in ("PROMOTION.md", "PRESS_KIT.md", "TRANSLATIONS.md",
                     "SAFETY_LAB.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("GLOBAL AI AUTOMATION", text)
        self.assertIn("experimental",
                      (ROOT / "PRESS_KIT.md").read_text(encoding="utf-8"))
        self.assertIn("275 languages",
                      (ROOT / "TRANSLATIONS.md").read_text(encoding="utf-8"))

    def test_examples_present(self):
        for name in ("sector_examples.py", "safety_lab.py",
                     "one_button_app.py"):
            self.assertTrue((ROOT / "examples" / name).exists(), name)


if __name__ == "__main__":
    unittest.main()
