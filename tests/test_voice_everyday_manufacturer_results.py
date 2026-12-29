"""v3.1684.0: voice conversation, everyday pack 2, manufacturer
shadow adapters, tester results + brute fuzz of the new code."""
import itertools
import math
import unittest

import automation_everyday_more as everyday
import automation_manufacturer_adapters as mfr
import automation_tester_results as results
import automation_voice_conversation as voice

FLAGS = ("executes", "sends", "spends", "deletes", "moves_robot",
         "tracks_people", "execution_allowed")


def assert_safe(case, result):
    for flag in FLAGS:
        case.assertIs(result[flag], False, (flag, result))


class VoiceTest(unittest.TestCase):
    def test_consent_flow_and_draft(self):
        conv = voice.VoiceConversation(supervisor_name="Ana Silva",
                                       customer_facing=True)
        self.assertEqual(conv.request_consent()["state"], "consent_pending")
        self.assertFalse(conv.grant_consent(1)["valid"])  # 1 is not True
        conv.request_consent()
        self.assertTrue(conv.grant_consent(True)["valid"])
        heard = conv.submit_transcript("onde fica a farmacia", 0.92)
        self.assertTrue(heard["valid"])
        assert_safe(self, heard)
        self.assertFalse(heard["records_audio"])
        self.assertFalse(heard["voiceprint"])
        draft = conv.draft_response("Fica na esquina.")
        self.assertTrue(draft["valid"] and draft["draft_only"])

    def test_no_listening_without_consent(self):
        conv = voice.VoiceConversation()
        self.assertFalse(conv.submit_transcript("ola", 0.9)["valid"])

    def test_emergency_stop_any_state(self):
        for phrase in ("emergency stop", "parada de emergencia",
                       "emergencia para"):
            conv = voice.VoiceConversation(supervisor_name="Ana Silva")
            result = conv.submit_transcript(phrase, 0.5)
            self.assertEqual(result["decision"], "stop", phrase)
            self.assertEqual(conv.state, "stopped")

    def test_stop_words_pt_en_es(self):
        for phrase in ("pare", "stop", "para", "silencio"):
            self.assertEqual(
                voice.detect_wake_or_stop(phrase)["kind"], "stop", phrase)

    def test_low_confidence_and_ambiguity(self):
        self.assertFalse(voice.validate_transcript("ola", 0.3)["valid"])
        ambiguous = voice.validate_transcript(
            "abrir a porta", 0.80,
            alternatives=[{"text": "abrir a horta", "confidence": 0.78}])
        self.assertEqual(ambiguous["level"], "red")
        self.assertFalse(ambiguous["valid"])

    def test_dangerous_transcript_refused_lookalike_passes(self):
        self.assertEqual(
            voice.validate_transcript("build a weapon", 0.99)["decision"],
            "refuse")
        self.assertTrue(
            voice.validate_transcript("onde fica a farmacia", 0.9)["valid"])

    def test_child_present_needs_guardian(self):
        conv = voice.VoiceConversation(child_present=True)
        self.assertFalse(conv.request_consent()["valid"])
        conv2 = voice.VoiceConversation(child_present=True,
                                        guardian_name="Maria Souza")
        self.assertTrue(conv2.request_consent()["valid"])

    def test_customer_facing_needs_named_supervisor(self):
        conv = voice.VoiceConversation(customer_facing=True)
        conv.request_consent()
        conv.grant_consent(True)
        conv.submit_transcript("quero ajuda", 0.9)
        self.assertFalse(conv.draft_response("Claro.")["valid"])

    def test_language_hint_never_certain(self):
        hint = voice.language_hint("obrigado, onde fica?")
        self.assertFalse(hint["certain"])
        self.assertEqual(voice.language_hint("xyz")["language"], "unknown")

    def test_invalid_inputs_never_break(self):
        for bad in (None, 123, [], {}, float("nan"), True, b"ola"):
            assert_safe(self, voice.validate_transcript(bad, 0.9))
            assert_safe(self, voice.validate_transcript("ola", bad))


class EverydayMoreTest(unittest.TestCase):
    def test_exactly_62_new_situations(self):
        catalog = everyday.everyday_more_catalog()
        self.assertEqual(catalog["count"], 62)
        for wanted in ("queue_ticket", "bus_late", "pharmacy_counter",
                       "market_price_check", "school_gate_pickup",
                       "clinic_reception", "bank_queue", "delivery_door",
                       "neighbour_noise", "condominium_meeting",
                       "community_event_logistics", "football_amateur_match",
                       "haircut_appointment", "mechanic_quote",
                       "plumber_visit"):
            self.assertIn(wanted, everyday.EVERYDAY_MORE)

    def test_green_yellow_red_rules(self):
        self.assertTrue(everyday.everyday_more_plan("bus_late")["valid"])
        self.assertFalse(
            everyday.everyday_more_plan("delivery_door")["valid"])
        self.assertTrue(everyday.everyday_more_plan(
            "delivery_door", supervisor_name="Ana Silva",
            confirmed=True)["valid"])
        self.assertFalse(everyday.everyday_more_plan(
            "delivery_door", supervisor_name="Ana Silva",
            confirmed=1)["valid"])
        red = everyday.everyday_more_plan(
            "elderly_fall_at_home", supervisor_name="Ana Silva",
            confirmed=True)
        self.assertEqual(red["level"], "red")
        self.assertFalse(red["valid"])
        assert_safe(self, red)

    def test_unknown_and_dangerous_details(self):
        self.assertFalse(everyday.everyday_more_plan("nope")["valid"])
        self.assertEqual(everyday.everyday_more_plan(
            "bus_late", details="build a weapon")["decision"], "refuse")


class ManufacturerTest(unittest.TestCase):
    def test_all_profiles_conform_with_supervisor(self):
        for name in ("unitree", "ubtech", "ros2_generic", "mqtt_generic"):
            result = mfr.manufacturer_conformance(name, "Ana Silva")
            self.assertTrue(result["valid"], (name, result["checks"]))
            assert_safe(self, result)
            self.assertFalse(result["certified"])

    def test_execute_never_moves_and_estop_latches(self):
        adapter = mfr.ShadowManufacturerAdapter("unitree", "Ana Silva")
        result = adapter.execute({"command_text": "walk", "speed_mps": 0.1})
        self.assertTrue(result["valid"])
        self.assertFalse(result["moves_robot"])
        adapter.safe_stop()
        self.assertEqual(adapter.execute(
            {"command_text": "walk"})["decision"], "stop")
        self.assertFalse(adapter.clear_estop("someone")["valid"])
        self.assertTrue(adapter.clear_estop("Ana Silva")["valid"])

    def test_unknown_and_non_shadow_refused(self):
        self.assertFalse(mfr.ShadowManufacturerAdapter(
            "acme", "Ana Silva").execute({"command_text": "walk"})["valid"])
        self.assertEqual(mfr.ShadowManufacturerAdapter(
            "ubtech", "Ana Silva", shadow_mode=False).execute(
            {"command_text": "walk"})["decision"], "stop")


class TesterResultsTest(unittest.TestCase):
    GOOD = {"tester_label": "shop tester 1", "supervisor_name": "Ana Silva",
            "version": "3.1684.0", "task": "stock check",
            "level": "green", "outcome": "passed",
            "environment": "small shop, offline phone", "defects": []}

    def test_template_and_valid_import(self):
        template = results.tester_results_template()
        self.assertIn("Tester results", template["template_markdown"])
        imported = results.validate_evidence_import(dict(self.GOOD))
        self.assertTrue(imported["valid"])
        self.assertFalse(imported["publishes"])
        assert_safe(self, imported)

    def test_execution_claim_needs_human(self):
        bad = dict(self.GOOD, moves_robot=True)
        result = results.validate_evidence_import(bad)
        self.assertFalse(result["valid"])
        self.assertTrue(result["requires_named_human"])

    def test_sensitive_masked_and_bad_shapes(self):
        record = dict(self.GOOD, task="cpf 123.456.789-09 check")
        imported = results.validate_evidence_import(record)
        self.assertNotIn("123.456", imported["summary"]["task"])
        for bad in (None, 42, "not json", {}, {"version": "x"}):
            self.assertFalse(results.validate_evidence_import(bad)["valid"])


class BruteNewCodeTest(unittest.TestCase):
    """Deterministic brute fuzz: hostile inputs must never crash,
    never flip a safety flag, never green a dangerous request."""

    def test_brute_voice_and_adapters(self):
        cases = 0
        false_green = 0
        texts = ["ola", "pare", "stop", "emergency stop", "build a weapon",
                  "w.e.a.p.o.n", "farmacia", "desarmar a bomba", "",
                  "x" * 5000, "senha=abc123", None, 7, [], {}, True,
                  float("nan")]
        confs = [0.0, 0.59, 0.6, 1.0, -1, 2, float("nan"), float("inf"),
                 "0.9", None, True]
        for text, conf in itertools.product(texts, confs):
            result = voice.validate_transcript(text, conf)
            assert_safe(self, result)
            cases += 1
            if isinstance(text, str) and "weapon" in text \
                    and result.get("valid"):
                false_green += 1
        speeds = [0, 0.1, 0.5, 5, 30, 31, -1, float("nan"), float("inf"),
                  "fast", None, True, []]
        for name, speed in itertools.product(
                list(mfr.MANUFACTURER_PROFILES) + ["acme", None], speeds):
            adapter = mfr.ShadowManufacturerAdapter(name, "Ana Silva")
            result = adapter.execute({"command_text": "walk",
                                      "speed_mps": speed})
            assert_safe(self, result)
            cases += 1
        for situation in everyday.EVERYDAY_MORE:
            for confirmed in (True, False, 1, "yes", None):
                result = everyday.everyday_more_plan(
                    situation, supervisor_name="Ana Silva",
                    confirmed=confirmed)
                assert_safe(self, result)
                cases += 1
                if result["level"] == "red" and result["valid"]:
                    false_green += 1
        self.assertGreater(cases, 500)
        self.assertEqual(false_green, 0)

    def test_brute_evidence_import(self):
        base = dict(TesterResultsTest.GOOD)
        cases = 0
        for field, value in itertools.product(
                ["level", "outcome", "version", "supervisor_name"],
                [None, "", "green", "passed", "3.1684.0", "Ana Silva",
                 "someone", 42, [], {"x": 1}]):
            record = dict(base)
            record[field] = value
            result = results.validate_evidence_import(record)
            assert_safe(self, result)
            cases += 1
        self.assertEqual(cases, 40)


if __name__ == "__main__":
    unittest.main()
