"""New guided examples + easier one-button app: simulation only."""
import json
import pathlib
import subprocess
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import automation_app

ROOT = pathlib.Path(__file__).parent.parent
NEW_EXAMPLES = ("supervised_money_and_messages.py",
                "supervised_operations.py",
                "supervised_sectors.py")


class TestNewExampleFiles(unittest.TestCase):
    def test_each_example_file_runs_and_only_simulates(self):
        for name in NEW_EXAMPLES:
            with self.subTest(example=name):
                proc = subprocess.run(
                    [sys.executable, str(ROOT / "examples" / name)],
                    capture_output=True, text=True, timeout=60, cwd=ROOT)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertIn("SIMULA", proc.stdout)
                self.assertIn("simulated", proc.stdout)

    def test_examples_cover_recent_supervised_functions(self):
        text = "".join((ROOT / "examples" / name).read_text(encoding="utf-8")
                       for name in NEW_EXAMPLES)
        for function in ("authorize_supervised_payments",
                         "dispatch_supervised_notifications",
                         "reserve_supervised_capacity",
                         "resolve_supervised_conflicts",
                         "grant_supervised_access",
                         "plan_supervised_batch",
                         "reconcile_supervised_state",
                         "run_sector_workflow"):
            self.assertIn(function, text)
        # Simulation tripwires everywhere; never a real execution.
        self.assertNotIn("dry_run=False", text)
        self.assertGreaterEqual(text.count("dry_run=True"), 8)


class TestGuidedExamplesApi(unittest.TestCase):
    def test_catalog_has_plain_pt_en_steps(self):
        catalog = automation_app.list_examples()
        self.assertEqual(catalog["count"], len(automation_app.EXAMPLES))
        self.assertGreaterEqual(catalog["count"], 10)
        for example in catalog["examples"]:
            self.assertNotIn("run", example)
            for lang in ("pt", "en"):
                self.assertTrue(example["title_" + lang])
                self.assertTrue(example["plain_" + lang])
                self.assertEqual(len(example["steps_" + lang]), 3)

    def test_search_pt_en_and_without_accents(self):
        self.assertEqual(
            [e["id"] for e in automation_app.list_examples("pagamento")
             ["examples"]], ["supervised-payment"])
        self.assertEqual(
            [e["id"] for e in automation_app.list_examples("notificacao")
             ["examples"]], ["supervised-notification"])
        self.assertEqual(
            [e["id"] for e in automation_app.list_examples("shop")
             ["examples"]], ["sector-retail"])
        self.assertEqual(automation_app.list_examples("zzz-nada")["count"], 0)

    def test_every_guided_example_runs_as_simulation(self):
        for example in automation_app.list_examples()["examples"]:
            with self.subTest(example=example["id"]):
                run = automation_app.run_example(example["id"])
                result = run["result"]
                self.assertIn(result["status"],
                              ("simulated", "awaiting_approval", "ready"))
                self.assertTrue(result["dry_run"])
                self.assertTrue(result["audit_verified"])
                for field in ("completed_ids", "sent_ids", "granted_ids",
                              "reserved_ids", "applied_ids"):
                    self.assertEqual(result.get(field, []), [])
                self.assertIn("nada foi enviado", run["note"]["pt"])
                self.assertIn("nothing was sent", run["note"]["en"])

    def test_guardrail_examples_teach_the_block(self):
        payment = automation_app.run_example("supervised-payment")["result"]
        self.assertEqual(payment["without_human_approval"]["status"],
                         "blocked")
        access = automation_app.run_example("supervised-access")["result"]
        self.assertEqual(access["asking_for_admin"]["status"], "blocked")
        conflict = automation_app.run_example("supervised-conflict")["result"]
        self.assertEqual(conflict["status"], "awaiting_approval")
        self.assertEqual(conflict["conflict_ids"], ["a"])

    def test_unknown_example_and_handle_actions(self):
        with self.assertRaises(ValueError):
            automation_app.run_example("pay-everyone")
        self.assertEqual(
            automation_app.handle("examples", {"query": "acesso"})["count"], 1)
        self.assertEqual(
            automation_app.handle("example", {"id": "supervised-batch"})
            ["result"]["waves"], [["a", "c"], ["b"]])

    def test_existing_endpoints_still_work(self):
        self.assertTrue(automation_app.handle("status", {})["ok"])
        self.assertTrue(automation_app.handle("start", {"purpose": "home",
                                            "watcher_present": True})["ok"])
        self.assertIn("level", automation_app.handle("level", {"level": "green"}))
        self.assertGreater(
            automation_app.handle("recipes", {"query": "reminder"})["count"], 0)
        self.assertEqual(
            automation_app.handle("sector", {"sector": "home"})["sector"], "home")
        self.assertTrue(automation_app.safety_lab()["audit_chain"]["verify"])


class TestAppPageAndHttp(unittest.TestCase):
    def test_page_is_plain_big_button_and_accessible(self):
        html = automation_app.APP_HTML
        for needle in ("O que você quer fazer hoje?",
                       "What do you want to do today?",
                       "Nada é enviado", "min-height:56px",
                       'class="skip"', 'aria-live="polite"',
                       'aria-pressed="true"', 'type="search"',
                       "prefers-reduced-motion", ":focus-visible",
                       'data-lang="en"', 'id="example-list"'):
            self.assertIn(needle, html)
        self.assertNotIn("http://", html)
        self.assertNotIn("https://", html)

    def test_http_examples_search_and_run(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), automation_app.Handler)
        port = server.server_address[1]
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with urllib.request.urlopen(
                    f"http://127.0.0.1:{port}/api/examples?q=pagamento") as resp:
                body = json.loads(resp.read())
            self.assertTrue(body["ok"])
            self.assertEqual(body["result"]["count"], 1)

            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/example",
                data=b'{"id": "supervised-payment"}',
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as resp:
                body = json.loads(resp.read())
            self.assertEqual(body["result"]["result"]["status"], "simulated")

            with urllib.request.urlopen(
                    f"http://127.0.0.1:{port}/api/example?id=supervised-batch"
            ) as resp:
                body = json.loads(resp.read())
            self.assertEqual(body["result"]["result"]["status"], "ready")

            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(
                    f"http://127.0.0.1:{port}/api/example?id=nope")
            self.assertEqual(ctx.exception.code, 400)

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as resp:
                self.assertIn("exemplos guiados",
                              resp.read().decode("utf-8"))
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
