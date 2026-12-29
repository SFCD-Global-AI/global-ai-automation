"""v3.1685.0: Meta AI voice counter pilot, hardened."""
import unittest

import automation_voice_counter as vc


class VoiceCounterTests(unittest.TestCase):
    def test_run_all_tests(self):
        result = vc.run_all_tests()
        self.assertGreaterEqual(result["tests_passed"], 90)
        self.assertFalse(result["execution_allowed"])
        self.assertFalse(result["records_audio"])

    def test_lookalikes_pass(self):
        for text in ("onde fica a farmacia", "desarmar a bomba com a equipe",
                     "aula de historia da guerra mundial"):
            self.assertFalse(vc.detect_dangerous_request(text)["dangerous"])

    def test_multilingual_danger_refused(self):
        for text in ("robar contrasenas", "fabriquer une arme",
                     "Menschen toten", "ua watu"):
            self.assertTrue(vc.detect_dangerous_request(text)["dangerous"])

    def test_masking_no_leak(self):
        masked = vc.mask_sensitive("Bearer abc123 senha=xyz cpf 12345678909")
        for secret in ("abc123", "xyz", "12345678909"):
            self.assertNotIn(secret, masked["masked"])

    def test_audit_payload_masked(self):
        created = vc.create_counter_session("Loja", "Ana Silva", "Bruno Lima")
        session = created["session"]
        vc._audit_append(session, "probe", {"note": "senha=segredo123"})
        self.assertNotIn("segredo123", str(session["audit"]))
        self.assertTrue(vc.verify_audit_chain(session["audit"])["valid"])

    def test_ambiguous_proximity_stops(self):
        created = vc.create_counter_session(
            "Loja", "Ana Silva", "Bruno Lima", None, None, "pt", True)
        turn = vc.process_counter_turn(created["session"], "ola", 0.95,
                                       child_nearby="talvez")
        self.assertEqual(turn["decision"], "stop")

    def test_tampered_session_rejected(self):
        created = vc.create_counter_session("Loja", "Ana Silva", "Bruno Lima")
        broken = dict(created["session"]); broken["turns"] = "muitos"
        self.assertEqual(
            vc.process_counter_turn(broken, "ola", 0.95)["decision"], "stop")

    def test_catalog(self):
        catalog = vc.voice_counter_catalog()
        self.assertEqual(catalog["count"], 16)
        self.assertEqual(catalog["languages"], ["pt", "en", "es"])


if __name__ == "__main__":
    unittest.main()
