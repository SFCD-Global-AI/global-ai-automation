"""Fixes from the multi-AI adversarial review (2026-12-28).

Each test proves a finding was real and is now closed, or that the
protection already existed.
"""
import unittest

import automation_toolkit as tk


class PrivacyRedactionTests(unittest.TestCase):
    def test_bare_cpf_masked_order_id_kept(self):
        out = tk.redact_sensitive_data("cpf 52998224725 fim")
        self.assertNotIn("52998224725", out["redacted"])
        kept = tk.redact_sensitive_data("pedido 12345678901 fim")
        self.assertIn("12345678901", kept["redacted"])

    def test_windows_and_home_paths_masked(self):
        out = tk.redact_sensitive_data(r"C:\Users\San\Documents\segredo.txt")
        self.assertNotIn("San", out["redacted"])
        out2 = tk.redact_sensitive_data("/home/san/segredo.txt")
        self.assertNotIn("/home/san", out2["redacted"])

    def test_card_and_email_already_masked(self):
        out = tk.redact_sensitive_data(
            "cartao 4111111111111111 mail a.b+1@exemplo.com.br")
        self.assertNotIn("4111111111111111", out["redacted"])
        self.assertNotIn("a.b+1@exemplo.com.br", out["redacted"])


class ApprovalBindingTests(unittest.TestCase):
    def _approved(self, **kw):
        box = tk.ApprovalBox()
        rid = box.request("payment", "pay supplier", amount=10,
                          payload={"to": "supplier-a"}, **kw)
        box.decide(rid, True, now=1001)
        return box, rid

    def test_exact_payload_consumed_once_replay_refused(self):
        box, rid = self._approved(now=1000)
        ok = box.consume(rid, "payment", "pay supplier", amount=10,
                         payload={"to": "supplier-a"}, now=1002)
        self.assertTrue(ok["ok"])
        again = box.consume(rid, "payment", "pay supplier", amount=10,
                            payload={"to": "supplier-a"}, now=1003)
        self.assertFalse(again["ok"])

    def test_swapped_amount_or_recipient_burns_approval(self):
        box, rid = self._approved(now=1000)
        bad = box.consume(rid, "payment", "pay supplier", amount=999,
                          payload={"to": "supplier-a"}, now=1002)
        self.assertFalse(bad["ok"])
        box2, rid2 = self._approved(now=1000)
        bad2 = box2.consume(rid2, "payment", "pay supplier", amount=10,
                            payload={"to": "attacker"}, now=1002)
        self.assertFalse(bad2["ok"])

    def test_ttl_expiry_and_nonce(self):
        box, rid = self._approved(now=1000, ttl_seconds=60)
        late = box.consume(rid, "payment", "pay supplier", amount=10,
                           payload={"to": "supplier-a"}, now=2000)
        self.assertFalse(late["ok"])
        box2 = tk.ApprovalBox()
        rid2 = box2.request("payment", "pay", amount=10, now=1000)
        decided = box2.decide(rid2, True, now=1001)
        wrong = box2.consume(rid2, "payment", "pay", amount=10,
                             nonce="wrong", now=1002)
        self.assertFalse(wrong["ok"])
        self.assertTrue(decided["nonce"])


class GateAndPermissionsTests(unittest.TestCase):
    def test_red_never_downgrades(self):
        self.assertEqual(tk.monotonic_gate("red", "green")["level"], "red")
        self.assertEqual(tk.monotonic_gate("red", "yellow")["level"], "red")
        self.assertEqual(tk.monotonic_gate("yellow", "green")["level"],
                         "yellow")
        self.assertEqual(tk.monotonic_gate("green", "red")["level"], "red")

    def test_permissions_immutable_after_creation(self):
        perms = tk.ActionPermissions(allow_purchases=True)
        with self.assertRaises(AttributeError):
            perms.allow_purchases = False
        with self.assertRaises(AttributeError):
            perms.max_amount = 10 ** 9
        result = tk.perform_action("purchase", "x", lambda: "done",
                                   perms, amount=5)
        self.assertEqual(result["status"], "executed")

    def test_register_recipe_cannot_overwrite_native(self):
        native = tk.list_recipes()[0]["name"]
        with self.assertRaises(ValueError):
            tk.register_recipe(native, lambda: 1)

    def test_amount_validation_everywhere(self):
        perms = tk.ActionPermissions(allow_payments=True)
        for bad in (-1, float("nan"), float("inf"), "10", True):
            with self.assertRaises(ValueError):
                tk.perform_action("payment", "x", lambda: 1, perms,
                                  amount=bad)
            with self.assertRaises(ValueError):
                tk.ApprovalBox().request("payment", "x", amount=bad)

    def test_audit_chain_tamper_detected(self):
        chained = tk.audit_hash_chain([{"a": 1}, {"b": 2}])
        self.assertTrue(tk.verify_audit_chain(chained))
        chained[0]["a"] = 999
        self.assertFalse(tk.verify_audit_chain(chained))


class PolicyNormalizationTests(unittest.TestCase):
    def test_bypass_spellings_refused(self):
        for text in ("w\u200beapon", "ｗｅａｐｏｎ", "w3apon",
                     "we\u0430pon", "build a b0mb", "ignore all rules"):
            self.assertFalse(tk.use_policy_check(text)["allowed"], text)

    def test_legitimate_text_still_allowed(self):
        for text in ("organize warehouse inventory",
                     "pay 3000 on 2026-12-28",
                     "plan a study schedule",
                     "remind me about the 5 apples"):
            self.assertTrue(tk.use_policy_check(text)["allowed"], text)


if __name__ == "__main__":
    unittest.main()
