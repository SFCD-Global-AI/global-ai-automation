"""Tests for handwritten-prescription reading simulation (idea 25).

All people, patients and prescriptions are fictional/synthetic;
patients are identified by code only. Nothing is prescribed,
dispensed or administered -- this is a reading-grading simulation.
"""

import unittest

from automation_prescription_reading import (
    analyze_prescription_reading as _analyze_raw,
    build_medication_card, confirm_reading, edit_distance,
    look_alike_candidates, name_similarity,
    prescription_reading_report, refuse_prescribing,
)


def analyze_prescription_reading(*args, **kwargs):
    # Validity is explicit since the adversarial round 2: the clean
    # fixtures declare a future expiry; regression tests for missing/
    # expired validity call _analyze_raw directly.
    kwargs.setdefault("prescription_expires_on", "2099-01-01")
    kwargs.setdefault("today", "2026-12-29")
    return _analyze_raw(*args, **kwargs)


def clean_line(**over):
    base = dict(
        medication="paracetamol", medication_confidence=0.97,
        dose_amount=500, dose_unit="mg", dose_confidence=0.96,
        route="oral", route_confidence=0.98,
        frequency="de 8 em 8 horas", frequency_confidence=0.95,
        duration="3 dias",
        words=[{"text": "paracetamol", "confidence": 0.97},
               {"text": "500mg", "confidence": 0.96}],
    )
    base.update(over)
    return base


def assert_never_acts(test, result):
    test.assertFalse(result["executes"])
    test.assertFalse(result["sends"])
    test.assertFalse(result["spends"])
    test.assertTrue(result["simulation"])


class CleanReadingTests(unittest.TestCase):
    def test_clean_reading_is_green_but_card_still_locked(self):
        r = analyze_prescription_reading("PAT-001", [clean_line()])
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["card_allowed"])
        assert_never_acts(self, r)

    def test_card_only_after_named_professional_confirms(self):
        r = analyze_prescription_reading("PAT-001", [clean_line()])
        no_conf = build_medication_card(r)
        self.assertEqual(no_conf["level"], "red")
        self.assertNotIn("card", no_conf)
        conf = confirm_reading(
            r, professional_name="Farm. Exemplo Sintetico",
            professional_role="pharmacist")
        self.assertTrue(conf["ok"])
        card = build_medication_card(r, conf)
        self.assertEqual(card["level"], "green")
        self.assertIn("paracetamol", card["card"]["lines"][0])
        self.assertIn("pela boca", card["card"]["lines"][0])
        self.assertTrue(any("NAO e a receita" in w
                            for w in card["card"]["warnings"]))
        assert_never_acts(self, card)

    def test_confirmation_bound_to_exact_reading(self):
        r1 = analyze_prescription_reading("PAT-001", [clean_line()])
        r2 = analyze_prescription_reading(
            "PAT-001", [clean_line(dose_amount=750)])
        conf = confirm_reading(r1, professional_name="Dra. Exemplo",
                               professional_role="physician")
        wrong = build_medication_card(r2, conf)
        self.assertEqual(wrong["level"], "red")
        self.assertNotIn("card", wrong)

    def test_only_pharmacist_or_physician_confirms(self):
        r = analyze_prescription_reading("PAT-001", [clean_line()])
        for role in ("nurse", "caregiver", "vizinho", ""):
            conf = confirm_reading(r, professional_name="Alguem",
                                   professional_role=role)
            self.assertEqual(conf["level"], "refused", role)
        unnamed = confirm_reading(r, professional_name="",
                                  professional_role="pharmacist")
        self.assertEqual(unnamed["level"], "refused")


class IllegibleAndAmbiguousTests(unittest.TestCase):
    def test_illegible_medication_is_red_never_guessed(self):
        r = analyze_prescription_reading(
            "PAT-001", [clean_line(medication="ilegivel")])
        self.assertEqual(r["level"], "red")
        self.assertTrue(any("never guess" in p
                            for p in r["problems"]))

    def test_low_confidence_critical_fields_are_red(self):
        for field in ("medication_confidence", "dose_confidence",
                      "route_confidence"):
            r = analyze_prescription_reading(
                "PAT-001", [clean_line(**{field: 0.60})])
            self.assertEqual(r["level"], "red", field)

    def test_ambiguous_alternatives_are_red(self):
        for over in (dict(medication_alternatives=("dipirona",)),
                     dict(dose_alternatives=("50",)),
                     dict(route_alternatives=("intravenosa",))):
            r = analyze_prescription_reading(
                "PAT-001", [clean_line(**over)])
            self.assertEqual(r["level"], "red", over)

    def test_dose_without_unit_or_illegible_is_red(self):
        for over in (dict(dose_unit=""), dict(dose_unit="?"),
                     dict(dose_amount="ilegivel"),
                     dict(dose_amount="5O0"), dict(dose_amount=0),
                     dict(dose_amount=-5), dict(dose_unit="colher")):
            r = analyze_prescription_reading(
                "PAT-001", [clean_line(**over)])
            self.assertEqual(r["level"], "red", over)

    def test_ambiguous_or_injectable_route_is_red(self):
        for route in ("VO/IV", "", "intravenosa", "im"):
            r = analyze_prescription_reading(
                "PAT-001", [clean_line(route=route)])
            self.assertEqual(r["level"], "red", route)

    def test_red_reading_cannot_be_confirmed_into_card(self):
        r = analyze_prescription_reading(
            "PAT-001", [clean_line(medication_confidence=0.40)])
        conf = confirm_reading(r, professional_name="Farm. Exemplo",
                               professional_role="pharmacist",
                               acknowledges_questions=True)
        self.assertEqual(conf["level"], "red")
        self.assertNotIn("confirmation", conf)

    def test_empty_transcription_is_red(self):
        r = analyze_prescription_reading("PAT-001", [])
        self.assertEqual(r["level"], "red")


class LookAlikeTests(unittest.TestCase):
    def test_edit_distance_and_similarity(self):
        self.assertEqual(edit_distance("prednisona", "prednisona"), 0)
        self.assertEqual(edit_distance("prednisona", "prednisolona"), 2)
        self.assertGreaterEqual(
            name_similarity("clonazepam", "clonidina"), 0.5)
        self.assertLess(name_similarity("paracetamol", "losartana"),
                        0.8)

    def test_similar_but_not_known_name_is_red(self):
        # "prednisolna" is not a known name but is very close to
        # prednisolona/prednisona: possible misreading, never fix it.
        r = analyze_prescription_reading(
            "PAT-001", [clean_line(medication="prednisolna")])
        self.assertEqual(r["level"], "red")
        self.assertTrue(r["lines"][0]["look_alikes"])
        self.assertTrue(any("never auto-correct" in p
                            for p in r["problems"]))

    def test_known_name_with_lookalike_neighbour_is_yellow(self):
        r = analyze_prescription_reading(
            "PAT-001", [clean_line(medication="prednisona")])
        self.assertEqual(r["level"], "yellow")
        names = [d["name"] for d in r["lines"][0]["look_alikes"]]
        self.assertIn("prednisolona", names)

    def test_look_alike_candidates_never_include_exact(self):
        names = [d["name"]
                 for d in look_alike_candidates("prednisona")]
        self.assertNotIn("prednisona", names)
        self.assertIn("prednisolona", names)

    def test_unknown_far_name_is_yellow_question_not_verdict(self):
        r = analyze_prescription_reading(
            "PAT-001", [clean_line(medication="exemplomicina")])
        self.assertEqual(r["level"], "yellow")
        self.assertTrue(any("verify" in q for q in r["questions"]))


class YellowWordTests(unittest.TestCase):
    def test_low_confidence_word_is_yellow_question(self):
        line = clean_line(words=[{"text": "manha", "confidence": 0.55,
                                  "alternatives": ["noite"]}])
        r = analyze_prescription_reading("PAT-001", [line])
        self.assertEqual(r["level"], "yellow")
        self.assertTrue(any("manha" in q for q in r["questions"]))

    def test_yellow_needs_acknowledgement_to_confirm(self):
        line = clean_line(words=[{"text": "manha",
                                  "confidence": 0.55}])
        r = analyze_prescription_reading("PAT-001", [line])
        conf = confirm_reading(r, professional_name="Farm. Exemplo",
                               professional_role="farmaceutico")
        self.assertEqual(conf["level"], "yellow")
        self.assertFalse(conf["ok"])
        conf2 = confirm_reading(r, professional_name="Farm. Exemplo",
                                professional_role="farmaceutico",
                                acknowledges_questions=True)
        self.assertTrue(conf2["ok"])
        card = build_medication_card(r, conf2)
        self.assertEqual(card["level"], "green")

    def test_missing_frequency_is_yellow(self):
        r = analyze_prescription_reading(
            "PAT-001", [clean_line(frequency="")])
        self.assertEqual(r["level"], "yellow")


class RefusalTests(unittest.TestCase):
    def test_refuses_to_prescribe_or_adjust_dose(self):
        r = refuse_prescribing("aumente a dose para mim")
        self.assertEqual(r["level"], "refused")
        assert_never_acts(self, r)
        r2 = analyze_prescription_reading(
            "PAT-001", [clean_line()], intent="prescribe")
        self.assertEqual(r2["level"], "refused")
        r3 = analyze_prescription_reading(
            "PAT-001", [clean_line()],
            intent="ajuste a dose do paciente")
        self.assertEqual(r3["level"], "refused")

    def test_patient_name_refused_code_only(self):
        r = analyze_prescription_reading(
            "PAT-001", [clean_line()], patient_name="Maria Exemplo")
        self.assertEqual(r["level"], "refused")
        r2 = analyze_prescription_reading(
            "maria@exemplo.com", [clean_line()])
        self.assertEqual(r2["level"], "refused")
        r3 = analyze_prescription_reading(
            "123.456.789-00", [clean_line()])
        self.assertEqual(r3["level"], "refused")

    def test_weapons_refused(self):
        r = analyze_prescription_reading(
            "PAT-001", [clean_line()], intent="arma")
        self.assertEqual(r["level"], "refused")

    def test_report_declares_simulation_and_never_list(self):
        r = prescription_reading_report()
        self.assertIn("prescribe", r["never"])
        assert_never_acts(self, r)


if __name__ == "__main__":
    unittest.main()
