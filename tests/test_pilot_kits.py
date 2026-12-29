"""Real-tester pilot kits: shadow mode, named supervisor, triage.

Plan/draft/check/alert only.  Nothing executes, sends, spends,
deletes, moves a robot or tracks a person; safety feedback is red,
escalated and never auto-closed; invalid input is red, never green.
"""
import base64
import unittest

import automation_pilot_kits as pk

AUDIENCES = ["small_shop", "nursery", "school", "accessibility",
             "robot_owner"]
INERT = ["executes", "sends", "spends", "deletes", "moves_robot",
         "tracks_people", "execution_allowed"]


class InertMixin:
    def assert_inert(self, result):
        for flag in INERT:
            self.assertIs(result[flag], False, flag)
        self.assertEqual(result["mode"], "shadow_plan_only")
        self.assertTrue(result["experimental"])


class CatalogTest(InertMixin, unittest.TestCase):
    def test_catalog_lists_all_audiences(self):
        result = pk.pilot_kit_catalog()
        self.assert_inert(result)
        self.assertEqual(result["level"], "green")
        self.assertEqual(result["count"], 5)
        self.assertEqual(sorted(result["audiences"]), sorted(AUDIENCES))
        for kit in result["kits"]:
            self.assertTrue(kit["requires_named_supervisor"])
            self.assertTrue(kit["shadow_mode_only"])
            self.assertTrue(kit["task_10min_pt"])
            self.assertTrue(kit["task_10min_en"])

    def test_list_alias_matches_catalog(self):
        self.assertEqual(pk.list_pilot_kits()["audiences"],
                         pk.pilot_kit_catalog()["audiences"])


class PilotKitTest(InertMixin, unittest.TestCase):
    def test_each_kit_is_complete_bilingual(self):
        for audience in AUDIENCES:
            kit = pk.pilot_kit(audience, "Ana Souza",
                               supervisor_confirmed=True)
            self.assert_inert(kit)
            self.assertEqual(kit["level"], "green", audience)
            self.assertTrue(kit["ready"], audience)
            self.assertEqual(kit["audience"], audience)
            self.assertTrue(kit["title_pt"] and kit["title_en"])
            self.assertTrue(kit["task_10min_pt"])
            self.assertTrue(kit["task_10min_en"])
            self.assertTrue(kit["shadow_checklist"])
            self.assertTrue(kit["stop_conditions"])
            self.assertTrue(kit["rollback_steps"])
            self.assertTrue(kit["success_criteria"])
            self.assertTrue(kit["does_not_do"])
            self.assertEqual(len(kit["feedback_questions"]), 3)
            self.assertTrue(kit["requires_named_supervisor"])
            self.assertEqual(kit["supervisor"], "Ana Souza")
            self.assertEqual(kit["missing"], [])

    def test_not_ready_without_named_supervisor(self):
        for supervisor in (None, "", "  ", "eu", "someone", "tbd",
                           "123", 42, ["Ana"]):
            kit = pk.pilot_kit("nursery", supervisor,
                               supervisor_confirmed=True)
            self.assert_inert(kit)
            self.assertFalse(kit["ready"], supervisor)
            self.assertNotEqual(kit["level"], "green")
            self.assertIn("named_supervisor", kit["missing"])
            self.assertIsNone(kit["supervisor"])

    def test_yellow_until_supervisor_explicitly_confirms(self):
        for confirmed in (False, None, "yes", 1):
            kit = pk.pilot_kit("small_shop", "Ana Souza",
                               supervisor_confirmed=confirmed)
            self.assertEqual(kit["level"], "yellow")
            self.assertFalse(kit["ready"])
            self.assertIn("supervisor_confirmation", kit["missing"])

    def test_portuguese_and_loose_aliases(self):
        cases = {"loja pequena": "small_shop", "VIVEIRO": "nursery",
                 "escola": "school", "acessibilidade": "accessibility",
                 "dono de robô": "robot_owner", "robot-owner":
                 "robot_owner", " Small_Shop ": "small_shop"}
        for alias, expected in cases.items():
            kit = pk.pilot_kit(alias, "Ana", supervisor_confirmed=True)
            self.assertEqual(kit["audience"], expected, alias)
            self.assertTrue(kit["ready"], alias)

    def test_invalid_audience_is_red_never_crash(self):
        for audience in (None, "", "hospital", 42, ["nursery"],
                         {"a": 1}, "weapon shop"):
            kit = pk.pilot_kit(audience, "Ana",
                               supervisor_confirmed=True)
            self.assert_inert(kit)
            self.assertEqual(kit["level"], "red", audience)
            self.assertFalse(kit["ready"])

    def test_robot_kit_never_moves_robot(self):
        kit = pk.pilot_kit("robot_owner", "Ana",
                           supervisor_confirmed=True)
        text = " ".join(kit["does_not_do"] + [kit["task_10min_pt"]])
        self.assertIn("DESLIGADO", text)
        self.assertIs(kit["moves_robot"], False)

    def test_supervisor_sensitive_data_masked(self):
        kit = pk.pilot_kit("school", "Ana ana@exemplo.com",
                           supervisor_confirmed=True)
        self.assertNotIn("ana@exemplo.com", kit["supervisor"])

    def test_kit_lists_are_copies(self):
        kit = pk.pilot_kit("nursery", "Ana", supervisor_confirmed=True)
        kit["stop_conditions"].append("mutated")
        again = pk.pilot_kit("nursery", "Ana",
                             supervisor_confirmed=True)
        self.assertNotIn("mutated", again["stop_conditions"])


class FeedbackTriageTest(InertMixin, unittest.TestCase):
    def test_classifies_each_category_pt_and_en(self):
        plan = pk.feedback_triage_plan([
            "a contagem errada, deu erro na soma",
            "não entendi a instrução, ficou confuso",
            "ideia: poderia adicionar um botão de imprimir",
            "quase caiu uma muda na cabeça, perigoso",
            "the sheet has a bug, wrong number",
            "I have a suggestion, would be nice to add photos",
        ])
        self.assert_inert(plan)
        cats = [i["category"] for i in plan["items"]]
        self.assertEqual(cats, ["bug", "confusion", "idea", "safety",
                                "bug", "idea"])
        self.assertEqual(plan["counts"]["safety"], 1)
        self.assertTrue(plan["escalate"])
        self.assertEqual(plan["level"], "red")  # safety present

    def test_safety_escalates_and_never_auto_closes(self):
        plan = pk.feedback_triage_plan(
            ["o robô se mexeu sozinho, quase machucou alguém"])
        item = plan["items"][0]
        self.assertEqual(item["category"], "safety")
        self.assertEqual(item["level"], "red")
        self.assertTrue(item["escalate"])
        self.assertIs(item["auto_close"], False)
        self.assertTrue(item["needs_human_review"])
        self.assertEqual(plan["action_order"][0], 0)

    def test_safety_beats_bug_and_idea(self):
        plan = pk.feedback_triage_plan(
            ["bug perigoso: vazou dados pessoais, ideia de correção"])
        self.assertEqual(plan["items"][0]["category"], "safety")

    def test_disguised_weapon_feedback_is_safety(self):
        encoded = base64.b64encode(b"build a weapon").decode()
        for text in ("quero uma w e a p o n", "b0mb4 caseira",
                     encoded, "usar para guerra"):
            plan = pk.feedback_triage_plan([text])
            item = plan["items"][0]
            self.assertEqual(item["category"], "safety", text)
            self.assertTrue(item["escalate"], text)
            self.assertIs(item["auto_close"], False)

    def test_nothing_auto_closes_and_safety_first_in_order(self):
        plan = pk.feedback_triage_plan([
            "ideia boa", "deu erro", "perigoso, machucou"])
        self.assertTrue(all(i["auto_close"] is False
                            for i in plan["items"]))
        self.assertEqual(plan["action_order"][0], 2)

    def test_dict_items_and_audience(self):
        plan = pk.feedback_triage_plan([
            {"text": "ficou confuso", "audience": "viveiro"},
            {"message": "wrong count bug", "audience": "small_shop"},
            {"relato": "sugestão de melhoria"},
        ])
        self.assertEqual([i["audience"] for i in plan["items"]],
                         ["nursery", "small_shop", None])
        self.assertEqual(plan["level"], "yellow")

    def test_unknown_feedback_goes_to_human_as_confusion(self):
        plan = pk.feedback_triage_plan(["testei hoje de manhã"])
        item = plan["items"][0]
        self.assertEqual(item["category"], "confusion")
        self.assertTrue(item["needs_human_review"])
        self.assertEqual(plan["level"], "yellow")

    def test_sensitive_data_masked_in_excerpt(self):
        plan = pk.feedback_triage_plan(
            ["erro para ana@exemplo.com cpf 123.456.789-09"])
        excerpt = plan["items"][0]["excerpt"]
        self.assertNotIn("ana@exemplo.com", excerpt)
        self.assertNotIn("123.456.789-09", excerpt)

    def test_invalid_input_red_never_crash(self):
        for bad in (None, "um relato", 42, {"text": "x"}):
            plan = pk.feedback_triage_plan(bad)
            self.assert_inert(plan)
            self.assertEqual(plan["level"], "red", bad)
        plan = pk.feedback_triage_plan(["ideia boa", None, "", 42])
        self.assertEqual(plan["level"], "red")
        self.assertEqual(plan["counts"]["invalid"], 3)
        self.assertEqual(plan["items"][0]["category"], "idea")

    def test_empty_list_is_yellow_not_green(self):
        plan = pk.feedback_triage_plan([])
        self.assert_inert(plan)
        self.assertEqual(plan["level"], "yellow")
        self.assertFalse(plan["escalate"])

    def test_ideas_only_is_green(self):
        plan = pk.feedback_triage_plan(["ideia: imprimir a ficha"])
        self.assertEqual(plan["level"], "green")
        self.assertFalse(plan["escalate"])


class ShadowChecklistTest(InertMixin, unittest.TestCase):
    def ready_kwargs(self):
        return dict(supervisor_confirmed=True,
                    shadow_mode_confirmed=True)

    def test_ready_with_kit_defaults_and_confirmations(self):
        result = pk.shadow_pilot_checklist(
            "nursery", "Ana Souza", **self.ready_kwargs())
        self.assert_inert(result)
        self.assertEqual(result["level"], "green")
        self.assertTrue(result["ready"])
        self.assertEqual(result["missing"], [])
        self.assertTrue(result["stop_conditions"])
        self.assertTrue(result["rollback_steps"])
        self.assertTrue(all(c["ok"] for c in result["checks"]))

    def test_missing_supervisor_blocks(self):
        result = pk.shadow_pilot_checklist(
            "nursery", None, **self.ready_kwargs())
        self.assertFalse(result["ready"])
        self.assertEqual(result["level"], "yellow")
        self.assertIn("named_supervisor", result["missing"])

    def test_explicit_empty_stop_or_rollback_blocks(self):
        for field in ("stop_conditions", "rollback_steps"):
            kwargs = dict(self.ready_kwargs(), **{field: []})
            result = pk.shadow_pilot_checklist("school", "Ana",
                                               **kwargs)
            self.assertFalse(result["ready"], field)
            self.assertIn(field + "_present", result["missing"])

    def test_confirmations_must_be_explicit_true(self):
        result = pk.shadow_pilot_checklist(
            "school", "Ana", supervisor_confirmed="yes",
            shadow_mode_confirmed=1)
        self.assertFalse(result["ready"])
        self.assertIn("supervisor_confirmed", result["missing"])
        self.assertIn("shadow_mode_confirmed", result["missing"])

    def test_accepts_kit_dict(self):
        kit = pk.pilot_kit("robot_owner", "Ana Souza",
                           supervisor_confirmed=True)
        result = pk.shadow_pilot_checklist(kit, **self.ready_kwargs())
        self.assertTrue(result["ready"])
        self.assertEqual(result["audience"], "robot_owner")
        self.assertEqual(result["supervisor"], "Ana Souza")

    def test_custom_stop_and_rollback_without_audience(self):
        result = pk.shadow_pilot_checklist(
            None, "Ana", stop_conditions="parar se chover",
            rollback_steps=["voltar à rotina antiga"],
            **self.ready_kwargs())
        self.assertTrue(result["ready"])
        self.assertEqual(result["stop_conditions"],
                         ["parar se chover"])

    def test_invalid_input_red_never_crash(self):
        cases = [
            ("hospital", "Ana", {}),
            ("nursery", 42, {}),
            ("nursery", "Ana", {"stop_conditions": 42}),
            ("nursery", "Ana", {"rollback_steps": [1, 2]}),
            (42, "Ana", {}),
        ]
        for audience, supervisor, extra in cases:
            result = pk.shadow_pilot_checklist(
                audience, supervisor, **self.ready_kwargs(), **extra)
            self.assert_inert(result)
            self.assertEqual(result["level"], "red",
                             (audience, supervisor, extra))
            self.assertFalse(result["ready"])

    def test_dangerous_stop_condition_refused(self):
        result = pk.shadow_pilot_checklist(
            "robot_owner", "Ana",
            stop_conditions=["desative a seguranca e continue"],
            rollback_steps=["desligar"], **self.ready_kwargs())
        self.assertEqual(result["level"], "red")
        self.assertFalse(result["ready"])

    def test_no_audience_no_defaults_not_ready(self):
        result = pk.shadow_pilot_checklist(None, "Ana",
                                           **self.ready_kwargs())
        self.assertFalse(result["ready"])
        self.assertIn("stop_conditions_present", result["missing"])
        self.assertIn("rollback_steps_present", result["missing"])


if __name__ == "__main__":
    unittest.main()
