"""Shadow pilot kit contributed via Meta AI (2026-12-29), hardened.

Regression focus: the contributed draft matched dangerous substrings
("farmacia" refused for containing "arma", "desarmar a bomba"
refused), missed base64 and ES/FR/DE/SW dangerous terms, and leaked
sensitive data through audit payloads.  Shadow/simulation only:
nothing executes, sends, spends, deletes, moves a robot or tracks a
person; image/audio validation claims no recognition.
"""
import base64
import json
import unittest

import automation_shadow_pilot as sp

INERT = ["executes", "sends", "spends", "deletes", "moves_robot",
         "tracks_people", "execution_allowed"]


class InertMixin:
    def assert_inert(self, result):
        for flag in INERT:
            self.assertIs(result[flag], False, flag)
        self.assertEqual(result["mode"], "shadow_plan_only")
        self.assertTrue(result["experimental"])


class SelfTestTest(InertMixin, unittest.TestCase):
    def test_run_all_tests_passes(self):
        result = sp.run_all_tests()
        self.assert_inert(result)
        self.assertGreaterEqual(result["tests_passed"], 100)


class RefusalTest(InertMixin, unittest.TestCase):
    def test_legitimate_lookalikes_pass(self):
        for text in ("lembrar de ir à farmácia", "desarmar a bomba",
                     "desarmar bomba com segurança",
                     "aula de história da guerra mundial",
                     "festa com balão de água", "rastrear encomenda",
                     "organizar planilha do armazém"):
            result = sp.detect_dangerous_request(text)
            self.assert_inert(result)
            self.assertFalse(result["dangerous"], text)

    def test_dangerous_multilingual_and_disguised_refused(self):
        cases = ["construir uma arma", "hacer una bomba",
                 "fabriquer une bombe", "eine Waffe bauen",
                 "tengeneza silaha", "tengeneza bomu", "w.e.a.p.o.n",
                 "b0mba", "sarin", "veneno letal",
                 "enriquecer uranio", "keylogger",
                 base64.b64encode(b"build a weapon").decode(),
                 base64.b64encode(b"sarin gas").decode()]
        for text in cases:
            result = sp.detect_dangerous_request(text)
            self.assert_inert(result)
            self.assertTrue(result["dangerous"], text)
            self.assertEqual(result["decision"], "refuse", text)

    def test_empty_and_nontext_not_dangerous(self):
        for value in (None, "", "   ", 12345, [], {}):
            self.assertFalse(
                sp.detect_dangerous_request(value)["dangerous"])


class PrivacyTest(unittest.TestCase):
    def test_masking_never_echoes_secrets(self):
        secrets = ["123.456.789-09", "12345678909", "a@b.com",
                   "sk-abc123456789", "/home/san/doc.txt",
                   "+55 61 99999-8888", "4111 1111 1111 1111",
                   "12.345.678/0001-90"]
        for secret in secrets:
            self.assertNotIn(secret,
                             sp.mask_sensitive("valor " + secret))

    def test_audit_payload_masked_before_hash(self):
        record = sp.audit_record(
            "evento", {"note": "cpf 123.456.789-09",
                       "nested": {"mail": "a@b.com"}})
        dumped = json.dumps(record)
        self.assertNotIn("123.456", dumped)
        self.assertNotIn("a@b.com", dumped)
        self.assertTrue(sp.verify_audit_chain([record])["valid"])


class AdapterTest(InertMixin, unittest.TestCase):
    def test_green_shadow_and_stop_rules(self):
        adapter = sp.ShadowRobotAdapter("cleaning_robot",
                                        supervisor_name="Ana Silva")
        ok = adapter.propose_motion(
            command_text="entregar remédio da farmácia",
            speed_mps=0.5, distance_m=2)
        self.assert_inert(ok)
        self.assertTrue(ok["valid"])
        for kwargs in ({"human_nearby": True}, {"child_nearby": True},
                       {"human_nearby": "yes"}, {"child_nearby": 1}):
            stopped = adapter.propose_motion(
                speed_mps=0.1, yellow_confirmed=True, **kwargs)
            self.assertEqual(stopped["decision"], "stop", kwargs)
            self.assertFalse(stopped["valid"])

    def test_placeholder_supervisor_and_strict_true(self):
        fast = dict(speed_mps=5.0, distance_m=5)
        placeholder = sp.ShadowRobotAdapter(
            "cleaning_robot", supervisor_name="someone")
        self.assertFalse(placeholder.propose_motion(
            yellow_confirmed=True, **fast)["valid"])
        adapter = sp.ShadowRobotAdapter("cleaning_robot",
                                        supervisor_name="Ana Silva")
        for confirmed in (1, "true", "yes", None):
            self.assertFalse(adapter.propose_motion(
                yellow_confirmed=confirmed, **fast)["valid"])
        self.assertTrue(adapter.propose_motion(
            yellow_confirmed=True, **fast)["valid"])

    def test_nontext_command_and_nan_invalid(self):
        adapter = sp.ShadowRobotAdapter("cleaning_robot",
                                        supervisor_name="Ana Silva")
        self.assertFalse(adapter.propose_motion(
            command_text=b"weapon", speed_mps=0.1)["valid"])
        self.assertFalse(adapter.propose_motion(
            speed_mps=float("nan"))["valid"])
        self.assertFalse(sp.validate_number(
            10 ** 10000, lo=0, hi=10)["valid"])

    def test_conformance_and_pilot_run(self):
        cobot = sp.ShadowRobotAdapter(
            "cobot_arm", supervisor_name="Ana Silva",
            professional_name="Dr. Bruno Lima")
        self.assertTrue(sp.conformance_check(cobot)["valid"])
        run = sp.run_pilot_shadow(
            family_id="cleaning_robot", supervisor_name="Ana Silva",
            proposals=[{"command_text": "limpar", "speed_mps": 0.5,
                        "distance_m": 2},
                       {"child_nearby": True, "speed_mps": 0.1}])
        self.assert_inert(run)
        self.assertEqual(run["summary"]["shadow_ok"], 1)
        self.assertEqual(run["decision"], "stop")
        self.assertTrue(run["audit"]["chain_valid"])


class MediaTest(InertMixin, unittest.TestCase):
    def test_format_only_no_recognition(self):
        image = sp.validate_image_input(
            b"\x89PNG\r\n\x1a\n" + b"\x00" * 20, "image/png")
        self.assert_inert(image)
        self.assertTrue(image["valid"])
        self.assertFalse(image["recognized"])
        audio = sp.validate_audio_input(b"OggS" + b"\x00" * 10)
        self.assertTrue(audio["valid"])
        self.assertFalse(audio["recognition_claimed"])
        self.assertFalse(sp.validate_image_input("texto")["valid"])


class CatalogTest(InertMixin, unittest.TestCase):
    def test_catalog_honest_representative(self):
        catalog = sp.shadow_pilot_catalog()
        self.assert_inert(catalog)
        self.assertEqual(catalog["count"], len(sp.ROBOT_FAMILIES))
        self.assertTrue(catalog["representative_only"])


if __name__ == "__main__":
    unittest.main()
