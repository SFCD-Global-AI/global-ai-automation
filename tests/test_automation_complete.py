import unittest

import automation_complete as c
import automation_toolkit as t


class TestComplete(unittest.TestCase):
    def test_redact(self):
        self.assertEqual(c.redact({"token": "abc", "x": 1})["token"], "***")
        self.assertNotIn("hunter2", str(c.redact("password=hunter2")))

    def test_audit(self):
        chain = c.audit_event([{"a": 1}, {"b": 2}])
        self.assertTrue(c.verify_audit(chain))
        chain[0]["event"] = {"a": 99}
        self.assertFalse(c.verify_audit(chain))

    def test_classify(self):
        self.assertEqual(c.classify_action({"type": "weapon", "target": "x"})["level"], "red")
        self.assertEqual(c.classify_action({"type": "remind"})["level"], "yellow")
        self.assertFalse(c.classify_action(
            {"type": "pay", "target": "invoice", "requested_by": "a",
             "approved_by": "a"})["approval_valid"])
        self.assertTrue(c.classify_action(
            {"type": "pay", "target": "invoice", "requested_by": "a",
             "approved_by": "b"})["approval_valid"])
        self.assertEqual(c.classify_action(
            {"type": "remind", "target": "plants"})["level"], "green")

    def test_plans(self):
        for fn in (c.onboarding_plan, c.memory_privacy_plan, c.voice_vision_adapter_plan,
                   c.self_test_plan, c.promotion_kit, c.connector_catalog):
            self.assertEqual(fn()["mode"], "plan/simulate only")
        self.assertTrue(c.restore_plan({})["needs_human_approval"])
        self.assertTrue(c.update_plan("1", "2")["update_available"])

    def test_queue_dedupe(self):
        r = c.offline_queue_plan([{"a": 1}, {"a": 1}, {"b": 2}])
        self.assertEqual((r["queued"], r["duplicates_removed"]), (2, 1))

    def test_plugin_and_workflow(self):
        self.assertFalse(c.plugin_manifest_check({"name": "x"})["ok"])
        doc = c.workflow_export("demo", [{"type": "remind", "target": "plants"}])
        self.assertTrue(c.workflow_import_check(doc)["ok"])

    def test_languages_honest(self):
        r = c.language_gap_plan(146, 402)
        self.assertEqual(r["not_yet_registered"], 7170 - 402)
        self.assertEqual(r["pending_registered"], 402 - 146)

    def test_pilot_and_docs(self):
        self.assertFalse(c.pilot_readiness({})["ready"])
        self.assertEqual(c.docs_completeness([])["missing"][0], "readme")

    def test_integrated_into_toolkit(self):
        self.assertIs(t.complete_completeness_report, c.completeness_report)
        names = {r["name"] for r in t.list_recipes()}
        self.assertIn("complete_completeness_report", names)
        self.assertIn("complete_classify_action", names)
        self.assertEqual(
            t.run_recipe("complete_classify_action",
                         {"type": "weapon", "target": "x"})["level"], "red")

    def test_report(self):
        r = c.completeness_report()
        self.assertIn("languages", r["areas"])
        self.assertTrue(r["detail"]["audit"])


if __name__ == "__main__":
    unittest.main()
