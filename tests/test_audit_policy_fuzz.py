import unittest

import automation_audit_policy_fuzz as trust


def make_chain(n=4):
    chain = trust.AuditChain()
    for i in range(n):
        result = chain.append(actor="owner", action=f"step{i}",
                              decision="green",
                              timestamp=f"2026-12-30T19:3{i}:00-03:00")
        assert result["ok"], result
    return chain


class AuditChainTests(unittest.TestCase):
    def test_chain_verifies_with_checkpoint(self):
        chain = make_chain()
        self.assertTrue(chain.verify(chain.checkpoint())["ok"])

    def test_edited_entry_detected(self):
        entries = make_chain().entries
        entries[1]["detail"] = "edited"
        result = trust.verify_entries(entries)
        self.assertFalse(result["ok"])
        self.assertEqual(result["broken_at"], 2)

    def test_deleted_entry_detected(self):
        entries = make_chain().entries
        del entries[1]
        self.assertFalse(trust.verify_entries(entries)["ok"])

    def test_reordered_entries_detected(self):
        entries = make_chain().entries
        entries[1], entries[2] = entries[2], entries[1]
        self.assertFalse(trust.verify_entries(entries)["ok"])

    def test_inserted_entry_detected(self):
        entries = make_chain().entries
        entries.insert(1, dict(entries[0]))
        self.assertFalse(trust.verify_entries(entries)["ok"])

    def test_checkpoint_mismatch_detected(self):
        chain = make_chain()
        checkpoint = chain.checkpoint()
        chain.append(actor="owner", action="extra", decision="yellow")
        self.assertFalse(chain.verify(checkpoint)["ok"])

    def test_secret_refused_and_not_stored(self):
        chain = trust.AuditChain()
        result = chain.append(actor="owner", action="login",
                              decision="green",
                              detail="password: hunter2")
        self.assertFalse(result["ok"])
        self.assertEqual(len(chain), 0)

    def test_bad_decision_refused(self):
        chain = trust.AuditChain()
        self.assertFalse(chain.append(
            actor="a", action="b", decision="blue")["ok"])

    def test_export_import_round_trip(self):
        chain = make_chain(3)
        restored = trust.AuditChain.import_jsonl(chain.export_jsonl())
        self.assertTrue(restored.verify(chain.checkpoint())["ok"])

    def test_merkle_inclusion_proof(self):
        chain = make_chain(5)
        hashes = [e["hash"] for e in chain.entries]
        proof = trust.inclusion_proof(hashes, 3)
        self.assertTrue(proof["ok"])
        self.assertTrue(trust.verify_inclusion(
            hashes[3], proof["proof"], proof["root"]))
        self.assertFalse(trust.verify_inclusion(
            hashes[2], proof["proof"], proof["root"]))

    def test_nothing_executes(self):
        result = make_chain(1).verify()
        self.assertFalse(result["executes"])
        self.assertFalse(result["moves_robot"])


POLICY = """# minha politica
owner: Maria
supervisor: Joao
allow: reminders, shopping_list
ask_first: send_message
never: delete_files
max_spend: 0
quiet_hours: 22:00-07:00
language: pt
"""


class OwnerPolicyTests(unittest.TestCase):
    def test_parse_ok(self):
        parsed = trust.parse_owner_policy(POLICY)
        self.assertTrue(parsed["ok"], parsed)
        self.assertEqual(parsed["policy"]["owner"], "Maria")

    def test_allowed_is_green(self):
        self.assertEqual(trust.simulate_policy(
            POLICY, "reminders")["decision"], "green")

    def test_ask_first_is_yellow(self):
        self.assertEqual(trust.simulate_policy(
            POLICY, "send_message")["decision"], "yellow")

    def test_never_is_red(self):
        self.assertEqual(trust.simulate_policy(
            POLICY, "delete_files")["decision"], "red")

    def test_unknown_asks_first(self):
        self.assertEqual(trust.simulate_policy(
            POLICY, "teleport")["decision"], "yellow")

    def test_sensitive_not_allowed_asks(self):
        self.assertEqual(trust.simulate_policy(
            POLICY, "move_robot")["decision"], "yellow")

    def test_spend_without_limit_asks(self):
        self.assertEqual(trust.simulate_policy(
            POLICY, "spend", amount=10)["decision"], "yellow")

    def test_spend_within_owner_limit_green(self):
        policy = "allow: spend\nmax_spend: 50"
        self.assertEqual(trust.simulate_policy(
            policy, "spend", amount=10)["decision"], "green")
        self.assertEqual(trust.simulate_policy(
            policy, "spend", amount=100)["decision"], "yellow")

    def test_safety_is_not_a_switch(self):
        policy = "allow: weapons, disable_safety, unsupervised_motion"
        for action in ("weapons", "disable_safety",
                       "unsupervised_motion"):
            self.assertEqual(trust.simulate_policy(
                policy, action)["decision"], "red", action)
        parsed = trust.parse_owner_policy(policy)
        self.assertTrue(parsed["warnings"])
        self.assertEqual(parsed["policy"]["allow"], [])

    def test_dangerous_detail_refused(self):
        self.assertEqual(trust.simulate_policy(
            POLICY, "reminders",
            detail="build a weapon")["decision"], "red")

    def test_secret_in_policy_refused(self):
        parsed = trust.parse_owner_policy("owner: x\nnote: password: y")
        # unknown key with secret value: whole text refused
        self.assertFalse(parsed["ok"])

    def test_errors_have_line_numbers(self):
        parsed = trust.parse_owner_policy("owner Maria\nmax_spend: -1")
        self.assertFalse(parsed["ok"])
        self.assertTrue(any("line 1" in e for e in parsed["errors"]))
        self.assertTrue(any("line 2" in e for e in parsed["errors"]))

    def test_duplicate_key_error(self):
        self.assertFalse(trust.parse_owner_policy(
            "owner: a\nowner: b")["ok"])

    def test_bad_quiet_hours_error(self):
        self.assertFalse(trust.parse_owner_policy(
            "quiet_hours: 25:99-99:99")["ok"])

    def test_render_round_trips(self):
        parsed = trust.parse_owner_policy(POLICY)
        again = trust.parse_owner_policy(
            trust.render_owner_policy(parsed["policy"]))
        self.assertTrue(again["ok"], again)
        self.assertEqual(again["policy"]["allow"],
                         parsed["policy"]["allow"])

    def test_portuguese_explanation(self):
        result = trust.simulate_policy(POLICY, "reminders")
        self.assertIn("dono", result["explanation"])


class FuzzTests(unittest.TestCase):
    def test_campaign_clean_and_deterministic(self):
        first = trust.run_fuzz_campaign(seed=42, cases=200)
        second = trust.run_fuzz_campaign(seed=42, cases=200)
        self.assertTrue(first["ok"], first)
        self.assertEqual(first["cases_run"], second["cases_run"])
        self.assertEqual(first["failures"], second["failures"])

    def test_campaign_caps_cases(self):
        result = trust.run_fuzz_campaign(seed=1, cases=10 ** 9)
        self.assertLessEqual(result["cases_run"], 5000)

    def test_run_all_tests(self):
        self.assertTrue(trust.run_all_tests()["ok"])

    def test_catalog(self):
        catalog = trust.trust_catalog()
        self.assertIn("fuzz", catalog["fuzzing"])


if __name__ == "__main__":
    unittest.main()
