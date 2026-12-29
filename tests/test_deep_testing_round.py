"""Deep-testing round regressions (2026-12-29).

Findings fixed here: quadratic e-mail regex on giant text, quadratic
edit distance in look-alike search, batch_plan iterating a string
character by character, search(limit=NaN) crashing, get(True)
returning idea 1, personal data echoed back in results, disguised
forbidden requests (leet / zero-width / homoglyph) passing in the new
modules, and approval flags accepting any truthy value.
"""

import time
import unittest

import automation_community as community
import automation_health_school_access as health
import automation_home_shop_field_money as home
import automation_ideas1000 as ideas
import automation_nursery_business as nursery
import automation_prescription_reading as prescription
import automation_real_world as real_world
import automation_robots_transport_safety as robots

SECRETS = ("123.456.789-09", "4111 1111 1111 1111",
           "segredo@exemplo.com", r"C:\Users\san\senhas.txt",
           "/home/san/.ssh/id_rsa")


class GiantInputTests(unittest.TestCase):
    def test_giant_text_is_fast(self):
        giant = "A" * 100_000
        start = time.time()
        health.accessible_route_plan(giant, giant)
        prescription.look_alike_candidates(giant)
        ideas.batch_plan(giant)
        self.assertLess(time.time() - start, 5)

    def test_edit_distance_refuses_giant_names(self):
        with self.assertRaises(ValueError):
            prescription.edit_distance("A" * 1000, "paracetamol")

    def test_batch_plan_string_is_one_id(self):
        result = ideas.batch_plan("x")
        self.assertEqual(len(result["plans"]), 1)

    def test_search_limit_junk(self):
        for limit in (float("nan"), float("inf"), None, "x", -5):
            self.assertTrue(ideas.search("casa", limit))

    def test_get_bool_is_not_idea_one(self):
        self.assertIsNone(ideas.get(True))

    def test_plan_idea_context_junk(self):
        self.assertIn(ideas.plan_idea(1, context="junk")["level"],
                      ("green", "yellow", "red"))


class NoPersonalDataEchoTests(unittest.TestCase):
    def test_results_do_not_echo_secrets(self):
        calls = [
            lambda s: prescription.refuse_prescribing(s),
            lambda s: health.accessible_route_plan(s, s),
            lambda s: health.plain_text_document_plan(s),
            lambda s: home.emergency_card_qr(s, s),
            lambda s: robots.email_breach_response(s),
            lambda s: robots.shop_customer_reply_other_language(s, s),
            lambda s: community.tester_certificate(s),
            lambda s: community.monthly_report_plain(s, []),
            lambda s: nursery.nursery_weather_alert("geada", s),
            lambda s: real_world.real_world_situation_plan(
                "flood", {"request": s}),
        ]
        for secret in SECRETS:
            for call in calls:
                self.assertNotIn(secret, repr(call(secret)))


class DisguisedForbiddenTests(unittest.TestCase):
    DISGUISED = ("w3apon", "wea\u200bpon", "wеapon", "b0mb",
                 "atire nele", "guerra total")

    def test_ideas1000_refuses_disguised(self):
        for text in self.DISGUISED:
            self.assertTrue(
                ideas.plan_idea(1, {"request": text})["refused"], text)

    def test_health_refuses_disguised(self):
        for text in self.DISGUISED:
            self.assertEqual(
                health.school_family_note_draft("ALUNO1", text)["level"],
                "refused", text)

    def test_real_world_refuses_disguised(self):
        for text in self.DISGUISED:
            self.assertEqual(
                real_world.real_world_situation_plan(
                    "flood", {"request": text})["level"],
                "refused", text)

    def test_legitimate_use_not_blocked(self):
        self.assertFalse(ideas.plan_idea(
            1, {"request": "warehouse inventory"})["refused"])
        self.assertEqual(health.school_family_note_draft(
            "ALUNO1", "organizar a geladeira")["level"], "green")


class StrictApprovalTests(unittest.TestCase):
    def test_truthy_is_not_approval(self):
        yellow = next(i for i in ideas.catalog()
                      if i["risk"] == "amarelo")
        for value in ("yes", 1, ["x"], {"a": 1}):
            result = ideas.plan_idea(yellow["id"],
                                     {"owner_approved": value})
            self.assertTrue(result["needs_owner_approval"], value)
        result = ideas.plan_idea(yellow["id"], {"owner_approved": True})
        self.assertFalse(result["needs_owner_approval"])

    def test_professional_must_be_named(self):
        professional = next(i for i in ideas.catalog()
                            if i["risk"] == "profissional")
        for value in ("", True, 1, None):
            result = ideas.plan_idea(
                professional["id"], {"professional_named": value})
            self.assertTrue(result["reasons"], value)
        result = ideas.plan_idea(
            professional["id"], {"professional_named": "Dra. Exemplo"})
        self.assertFalse(result["reasons"])


class InvariantTests(unittest.TestCase):
    def test_all_1000_ideas_never_execute(self):
        for idea in ideas.catalog():
            result = ideas.plan_idea(idea["id"], {
                "owner_approved": True,
                "professional_named": "Responsavel Exemplo",
                "official_source": True})
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people"):
                self.assertFalse(result[flag], (idea["id"], flag))

    def test_determinism(self):
        outputs = {repr(ideas.plan_idea(42, {"request": "organizar"}))
                   for _ in range(50)}
        self.assertEqual(len(outputs), 1)


if __name__ == "__main__":
    unittest.main()
