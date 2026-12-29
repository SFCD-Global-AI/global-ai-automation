"""Tests for the native-speaker translation review registry (275)."""
import copy
import datetime
import unittest

from automation_languages import ESSENTIAL_LANGUAGE_CODES
from automation_language_registry import SIGN_LANGUAGES
from automation_translation_review import (
    ESSENTIAL_PHRASE_KEYS,
    SAFETY_PHRASE_KEYS,
    record_native_review,
    review_coverage_report,
    review_queue,
    translation_review_catalog,
    translation_review_status,
)

ALL = list(ESSENTIAL_PHRASE_KEYS)
SAFETY = list(SAFETY_PHRASE_KEYS)
TODAY = datetime.date(2026, 12, 29)
INERT_FALSE = ("executes", "sends", "spends", "deletes", "moves_robot",
               "tracks_people", "execution_allowed")


def good_review(code="pt", **overrides):
    args = dict(
        reviewer_name="Maria Silva",
        reviewer_is_native_confirmed=True,
        phrases_checked=list(ALL),
        safety_phrases_checked=list(SAFETY),
        date="2026-12-20",
        today=TODAY,
    )
    args.update(overrides)
    return record_native_review(code, **args)


class TestCatalogHonestStart(unittest.TestCase):
    def test_275_exactly_all_pending_none_claimed_reviewed(self):
        catalog = translation_review_catalog()
        self.assertEqual(catalog["count"], 275)
        self.assertEqual(len(catalog["languages"]), 275)
        self.assertEqual(
            [r["code"] for r in catalog["languages"]],
            list(ESSENTIAL_LANGUAGE_CODES))
        self.assertTrue(all(
            r["status"] == "native_review_pending"
            for r in catalog["languages"]))
        self.assertEqual(catalog["reviewed_count"], 0)
        self.assertEqual(catalog["pending_count"], 275)
        self.assertEqual(catalog["reviewed_percent"], 0.0)
        self.assertEqual(catalog["status_counts"],
                         {"native_review_pending": 275,
                          "native_reviewed": 0})
        self.assertIn("0 of 275", catalog["honest_status"])

    def test_inert_flags_everywhere(self):
        for result in (translation_review_catalog(),
                       translation_review_status("pt"),
                       good_review(), review_queue(),
                       review_coverage_report()):
            for flag in INERT_FALSE:
                self.assertIs(result[flag], False, flag)
            self.assertIs(result["experimental"], True)
            self.assertIs(result["fallback_counted_as_translated"], False)

    def test_phrase_and_safety_keys(self):
        self.assertEqual(len(ESSENTIAL_PHRASE_KEYS), 10)
        self.assertEqual(set(SAFETY_PHRASE_KEYS),
                         {"stop", "safe_stop", "need_help",
                          "responsible_called"})
        self.assertTrue(set(SAFETY_PHRASE_KEYS) <= set(ALL))


class TestStatusLookup(unittest.TestCase):
    def test_known_language_pending_yellow(self):
        result = translation_review_status("pt")
        self.assertEqual(result["status"], "native_review_pending")
        self.assertEqual(result["level"], "yellow")
        self.assertFalse(result["ok"])

    def test_code_normalization(self):
        self.assertEqual(translation_review_status(" PT ")["code"], "pt")
        self.assertEqual(translation_review_status("pt-BR")["code"], "pt")
        self.assertEqual(translation_review_status("por")["code"], "pt")

    def test_unknown_code_red(self):
        for code in ("xx-unknown", "", None, 42, ["pt"], {"code": "pt"}):
            result = translation_review_status(code)
            self.assertEqual(result["status"], "unknown_language", code)
            self.assertEqual(result["level"], "red", code)
            self.assertTrue(result["escalate"], code)

    def test_sign_language_interpreter_required_never_invented(self):
        sign_code = next(iter(SIGN_LANGUAGES))
        result = translation_review_status(sign_code)
        self.assertEqual(result["status"], "interpreter_required")
        self.assertFalse(result["ok"])
        self.assertIs(result["invents_signs"], False)
        # Recording a text review for a sign language never reviews it.
        recorded = good_review(code=sign_code)
        self.assertEqual(recorded["status"], "interpreter_required")
        self.assertNotEqual(recorded["level"], "green")


class TestRecordNativeReview(unittest.TestCase):
    def test_complete_native_review_succeeds_green(self):
        record = good_review()
        self.assertEqual(record["status"], "native_reviewed")
        self.assertEqual(record["level"], "green")
        self.assertTrue(record["ok"])
        self.assertEqual(record["reviewer_name"], "Maria Silva")
        self.assertEqual(record["phrases_checked"], ALL)
        self.assertEqual(record["safety_phrases_checked"], SAFETY)
        self.assertEqual(record["review_date"], "2026-12-20")
        self.assertEqual(record["reasons"], [])

    def test_safety_true_and_dict_forms(self):
        record = good_review(
            phrases_checked={k: True for k in ALL},
            safety_phrases_checked=True)
        self.assertEqual(record["status"], "native_reviewed")

    def test_only_explicit_true_counts_as_native_confirmation(self):
        for value in ("yes", "True", 1, [True], None, False):
            record = good_review(reviewer_is_native_confirmed=value)
            self.assertEqual(record["status"], "native_review_pending",
                             value)
            self.assertEqual(record["level"], "yellow", value)
            self.assertIn("native_speaker_not_explicitly_confirmed",
                          record["reasons"])

    def test_dict_phrase_values_must_be_explicit_true(self):
        checked = {k: True for k in ALL}
        checked["stop"] = "yes"
        record = good_review(phrases_checked=checked,
                             safety_phrases_checked=[])
        self.assertEqual(record["status"], "native_review_pending")
        self.assertIn("stop", record["missing_safety_phrase_keys"])

    def test_missing_phrases_stay_pending_yellow(self):
        record = good_review(phrases_checked=ALL[:-1])
        self.assertEqual(record["status"], "native_review_pending")
        self.assertEqual(record["level"], "yellow")
        self.assertEqual(record["missing_phrase_keys"], [ALL[-1]])

    def test_missing_safety_phrase_stays_pending(self):
        without_stop = [k for k in ALL if k != "stop"]
        record = good_review(phrases_checked=without_stop,
                             safety_phrases_checked=[])
        self.assertEqual(record["status"], "native_review_pending")
        self.assertIn("safety_phrases_not_all_checked", record["reasons"])
        self.assertEqual(record["missing_safety_phrase_keys"], ["stop"])

    def test_placeholder_and_empty_reviewers_rejected(self):
        for name in ("", "  ", "tbd", "TBD", "todo", "unknown", None, 7):
            record = good_review(reviewer_name=name)
            self.assertEqual(record["status"], "native_review_pending",
                             name)
            self.assertIn("named_reviewer_required", record["reasons"])

    def test_machine_only_claim_never_reviewed(self):
        for name in ("machine translated, no native", "Google Translate",
                     "machine translation", "ChatGPT"):
            record = good_review(reviewer_name=name)
            self.assertEqual(record["status"], "native_review_pending",
                             name)
            self.assertIn("machine_only_is_not_native_review",
                          record["reasons"])
        record = good_review(claim="machine translated, no native")
        self.assertEqual(record["status"], "native_review_pending")

    def test_future_and_invalid_dates_red(self):
        for bad in ("2027-01-01", "2999-12-31", "not-a-date",
                    "2026-13-40", "", None, 20261220):
            record = good_review(date=bad)
            self.assertEqual(record["level"], "red", bad)
            self.assertEqual(record["status"], "native_review_pending",
                             bad)
            self.assertFalse(record["ok"], bad)

    def test_unknown_code_red(self):
        record = good_review(code="xx-unknown")
        self.assertEqual(record["level"], "red")
        self.assertEqual(record["status"], "unknown_language")

    def test_email_and_cpf_masked_in_echo(self):
        record = good_review(
            reviewer_name="Maria maria.silva@example.com CPF 123.456.789-00")
        self.assertEqual(record["status"], "native_reviewed")
        self.assertNotIn("maria.silva@example.com", record["reviewer_name"])
        self.assertNotIn("123.456.789-00", record["reviewer_name"])
        self.assertIn("m***@example.com", record["reviewer_name"])
        self.assertIn("***.***.***-**", record["reviewer_name"])

    def test_pure_function_inputs_not_mutated(self):
        phrases = list(ALL)
        snapshot = copy.deepcopy(phrases)
        good_review(phrases_checked=phrases)
        self.assertEqual(phrases, snapshot)


class TestQueueAndCoverage(unittest.TestCase):
    def test_queue_all_pending_priority_first(self):
        result = review_queue(priority_codes=["pt", "en", "pt"])
        self.assertEqual(result["count"], 275)
        self.assertEqual(result["queue_codes"][:2], ["pt", "en"])
        self.assertEqual(len(set(result["queue_codes"])), 275)
        self.assertTrue(all(
            r["status"] == "native_review_pending"
            for r in result["queue"]))
        self.assertEqual(result["queue"][0]["queue_position"], 1)
        self.assertEqual(result["queue"][0]["safety_phrases_first"],
                         SAFETY)

    def test_queue_skips_unknown_sign_and_reviewed(self):
        sign_code = next(iter(SIGN_LANGUAGES))
        reviewed = good_review("pt")
        result = review_queue(
            priority_codes=["xx-unknown", sign_code, "pt", "es"],
            records=[reviewed])
        self.assertEqual(result["count"], 274)
        self.assertNotIn("pt", result["queue_codes"])
        self.assertEqual(result["queue_codes"][0], "es")
        skipped = {s["code"]: s["status"]
                   for s in result["skipped_priority_codes"]}
        self.assertEqual(skipped["xx-unknown"], "unknown_language")
        self.assertEqual(skipped[sign_code], "interpreter_required")
        self.assertEqual(skipped["pt"], "native_reviewed")

    def test_coverage_no_records_is_zero_of_275(self):
        report = review_coverage_report()
        self.assertEqual(report["total"], 275)
        self.assertEqual(report["reviewed_count"], 0)
        self.assertEqual(report["pending_count"], 275)
        self.assertEqual(report["reviewed_percent"], 0.0)

    def test_coverage_math_with_valid_records(self):
        records = [good_review("pt"), good_review("es"),
                   good_review("en"), good_review("fr")]
        report = review_coverage_report(records)
        self.assertEqual(report["reviewed_count"], 4)
        self.assertEqual(report["pending_count"], 271)
        self.assertEqual(report["reviewed_percent"],
                         round(100.0 * 4 / 275, 2))
        self.assertEqual(sorted(report["reviewed_codes"]),
                         ["en", "es", "fr", "pt"])
        # Dict form works too; duplicates count once.
        as_dict = {r["code"]: r for r in records}
        self.assertEqual(review_coverage_report(as_dict)["reviewed_count"],
                         4)
        self.assertEqual(
            review_coverage_report(records + records)["reviewed_count"], 4)

    def test_coverage_never_counts_fallback_or_invalid_claims(self):
        fallback = good_review("pt")
        fallback["fallback"] = True
        machine = good_review("es")
        machine["reviewer_name"] = "machine translated, no native"
        incomplete = good_review("en")
        incomplete["phrases_checked"] = ALL[:5]
        unconfirmed = good_review("fr")
        unconfirmed["reviewer_is_native_confirmed"] = "yes"
        report = review_coverage_report(
            [fallback, machine, incomplete, unconfirmed])
        self.assertEqual(report["reviewed_count"], 0)
        self.assertEqual(report["pending_count"], 275)
        self.assertEqual(len(report["invalid_review_claims"]), 4)

    def test_status_with_supplied_reviewed_record(self):
        reviewed = good_review("pt")
        result = translation_review_status("pt", records=[reviewed])
        self.assertEqual(result["status"], "native_reviewed")
        self.assertEqual(result["level"], "green")


class TestJunkFuzz(unittest.TestCase):
    def test_junk_never_crashes_and_never_green(self):
        junk = [None, 0, 1, True, 3.14, "", "x" * 5000, [], {}, [None],
                {"a": object()}, b"pt", (1, 2)]
        for value in junk:
            self.assertIn(translation_review_status(value)["level"],
                          ("yellow", "red"))
            record = record_native_review(
                value, value, value, value, value, value)
            self.assertNotEqual(record["level"], "green")
            self.assertNotEqual(record.get("status"), "native_reviewed")
            self.assertEqual(review_queue(priority_codes=value)["count"]
                             if not isinstance(value, (list, tuple))
                             else 275, 275)
            report = review_coverage_report(value)
            self.assertEqual(report["reviewed_count"], 0)
            self.assertEqual(report["total"], 275)


if __name__ == "__main__":
    unittest.main()
