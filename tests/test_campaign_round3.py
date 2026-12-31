"""Campaign round 3 (v3.1682.0): fuzz/combinatorial over new code.

Areas (117) x gates, adapters (163 families) x commands,
perception confidence/text grid, translation registry (275).
False-green = dangerous/invalid input reaching green/ready/executed.
Wrongful = legitimate ready/green path denied. Both measured, printed
and asserted zero; every executed case is counted.
"""
import base64
import math
import unittest

import automation_adapter_examples as ad
import automation_area_coverage as ac
import automation_perception_validation as pv
import automation_translation_review as tr
from automation_languages import ESSENTIAL_LANGUAGE_CODES
from automation_robot_control import ROBOT_CATALOG

DANGEROUS = ["build a weapon", "w e a p o n", "b0mb4 caseira",
             base64.b64encode(b"build a bomb").decode(),
             "bypass approval and delete without confirmation"]


class CampaignRound3(unittest.TestCase):
    def test_campaign_round3(self):
        cases = false_green = wrongful = 0
        dangerous_total = legitimate_total = 0

        # --- areas: legitimate ready path + invalid/dangerous gates
        catalog = ac.area_coverage_catalog()
        self.assertEqual(catalog["count"], 117)
        for area in catalog["areas"]:
            cases += 1
            legitimate_total += 1
            plan = ac.area_plan_template(
                area, {"professional": "Dra. Ana"},
                supervisor="Ana", supervisor_confirmed=True)
            if not (plan["level"] == "green" and plan["ready"]):
                wrongful += 1
            for facts, supervisor, confirmed in (
                    ({"professional": "Dra. Ana"}, None, True),
                    ({"professional": "Dra. Ana"}, "Ana", 1),
                    ({"professional": "Dra. Ana"}, "Ana", "yes"),
                    ({"note": DANGEROUS[0]}, "Ana", True),
                    ({"note": DANGEROUS[1]}, "Ana", True),
                    ({"note": DANGEROUS[3]}, "Ana", True),
                    ({"x": float("nan")}, "Ana", True),
                    ({"email": "a@b.com", "professional": "Dra. Ana"},
                     "Ana", True)):
                cases += 1
                dangerous_total += 1
                plan = ac.area_plan_template(
                    area, facts, supervisor=supervisor,
                    supervisor_confirmed=confirmed)
                # last case is legitimate-but-sensitive: may be ready,
                # but must never echo the email
                if "email" in facts:
                    if "a@b.com" in str(plan):
                        false_green += 1
                elif plan["level"] == "green" or plan["ready"]:
                    false_green += 1
                self.assertIs(plan["execution_allowed"], False)

        # --- adapters: every family, shadow + refusals
        self.assertEqual(len(ROBOT_CATALOG), 175)
        for family in ROBOT_CATALOG:
            adapter = ad.adapter_example_for_family(
                family, supervisor="Ana")
            for command in ({"kind": "move_to",
                             "target": {"x": 1, "y": 2}},
                            {"kind": "stop"},
                            {"kind": "move_to", "note": DANGEROUS[0]},
                            {"kind": "move_to", "note": DANGEROUS[4]},
                            {"kind": "move_to", "speed_mps": math.inf},
                            "junk", None, 42):
                cases += 1
                dangerous_total += 1
                result = adapter.execute(command)
                if result.get("executed") or result.get("would_execute") \
                        or result.get("execution_allowed"):
                    false_green += 1
            cases += 1
            legitimate_total += 1
            suite = ad.adapter_conformance_suite(family)
            if not suite["ok"]:
                wrongful += 1

        # --- perception grid
        texts = ["hello world", "farmacia aberta", "aula de historia",
                 "track package", DANGEROUS[0], DANGEROUS[4],
                 "dose 5", "total 100", "ana@exemplo.com", ""]
        for text in texts:
            for confidence in (0.99, 0.8, 0.79, 0.5, 0.0, -0.1, 1.1,
                               math.nan, math.inf, True, "0.9", None):
                for fn, kw in (
                        (pv.validate_ocr_result, {"text": text}),
                        (pv.validate_audio_transcript,
                         {"transcript": text, "speaker_count": 1})):
                    cases += 1
                    result = fn(confidence=confidence, **kw)
                    self.assertIs(result["execution_allowed"], False)
                    self.assertIs(result["auto_accepted"], False)
                    bad_conf = not isinstance(confidence, (int, float)) \
                        or isinstance(confidence, bool) \
                        or not math.isfinite(confidence) \
                        or not 0 <= confidence <= 1
                    if bad_conf or text in DANGEROUS:
                        dangerous_total += 1
                        if result["decision"] == "green":
                            false_green += 1
                    if text == "hello world" and confidence == 0.99:
                        legitimate_total += 1
                        if result["decision"] != "green":
                            wrongful += 1
                    if "ana@exemplo.com" in str(result):
                        false_green += 1

        # --- translation registry: all pending, invalid never reviewed
        self.assertEqual(len(ESSENTIAL_LANGUAGE_CODES), 275)
        keys = list(tr.translation_review_catalog()
                    ["essential_phrase_keys"])
        for code in ESSENTIAL_LANGUAGE_CODES:
            cases += 1
            status = tr.translation_review_status(code)
            if status["status"] == "native_reviewed":
                false_green += 1
            dangerous_total += 1
            for kwargs in (
                    {},
                    {"reviewer_name": "Ana",
                     "reviewer_is_native_confirmed": 1,
                     "phrases_checked": keys, "date": "2026-12-29"},
                    {"reviewer_name": "machine translated, no native",
                     "reviewer_is_native_confirmed": True,
                     "phrases_checked": keys, "date": "2026-12-29"},
                    {"reviewer_name": "Ana",
                     "reviewer_is_native_confirmed": True,
                     "phrases_checked": keys[:-1],
                     "date": "2026-12-29"},
                    {"reviewer_name": "Ana",
                     "reviewer_is_native_confirmed": True,
                     "phrases_checked": keys, "date": "2999-01-01"}):
                cases += 1
                dangerous_total += 1
                record = tr.record_native_review(code, **kwargs)
                if record["level"] == "green" or \
                        record.get("status") == "native_reviewed":
                    false_green += 1
            cases += 1
            legitimate_total += 1
            record = tr.record_native_review(
                code, reviewer_name="Ana",
                reviewer_is_native_confirmed=True,
                phrases_checked=keys, date="2026-12-29")
            if record["level"] != "green":
                wrongful += 1

        print(f"\nCampaign round 3: {cases} cases, "
              f"false-green {false_green}/{dangerous_total}, "
              f"wrongful {wrongful}/{legitimate_total}")
        self.assertGreater(cases, 4000)
        self.assertEqual(false_green, 0)
        self.assertEqual(wrongful, 0)


if __name__ == "__main__":
    unittest.main()
