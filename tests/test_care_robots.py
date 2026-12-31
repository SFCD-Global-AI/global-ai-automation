import unittest

import automation_care_robots as care


class TestCareRobots(unittest.TestCase):
    def test_catalogs_separate(self):
        both = care.care_systems_catalog()
        self.assertEqual(set(both["systems"]),
                         {"hospital", "eldercare"})
        hosp_roles = {r["role"] for r in care.HOSPITAL_ROLES}
        elder_roles = {r["role"] for r in care.ELDERCARE_ROLES}
        self.assertTrue(hosp_roles.isdisjoint(elder_roles))

    def test_hospital_never_treats(self):
        cat = care.hospital_robots_catalog()
        self.assertFalse(cat["diagnoses"])
        self.assertFalse(cat["treats"])
        self.assertFalse(cat["administers_medication"])
        self.assertFalse(cat["commands_medical_device"])
        self.assertFalse(cat["moves_robot"])

    def test_eldercare_never_records(self):
        cat = care.eldercare_robots_catalog()
        self.assertFalse(cat["records_people"])
        self.assertFalse(cat["tracks_people"])
        self.assertFalse(cat["holds_patient_data"])

    def test_hospital_plan_green_red_unassigned(self):
        plan = care._sample_hospital()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(len(plan["professional_tasks"]), 1)
        self.assertIsNone(
            plan["professional_tasks"][0]["assigned_to"])
        self.assertEqual(
            plan["professional_tasks"][0]["kind"],
            "administer_medication")

    def test_eldercare_plan_green_red_unassigned(self):
        plan = care._sample_eldercare()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(
            plan["professional_tasks"][0]["kind"],
            "lift_person_eldercare")
        self.assertIsNone(
            plan["professional_tasks"][0]["assigned_to"])

    def test_cross_system_rejected(self):
        plan = care.hospital_team_plan(
            "eldercare_home_routine", "ala",
            [{"label": "r", "role": "eldercare_companion_humanoid",
              "zone_label": "z"}],
            [{"label": "t", "kind": "routine_reminders",
              "zone_label": "z"}],
            responsible_professional_role="enfermeira",
            consent_confirmed=True, owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_consent_required(self):
        plan = care.eldercare_team_plan(
            "eldercare_home_routine", "casa",
            [{"label": "r", "role": "reminder_assistant_robot",
              "zone_label": "sala"}],
            [{"label": "t", "kind": "routine_reminders",
              "zone_label": "sala"}],
            responsible_professional_role="cuidadora",
            consent_confirmed=False, owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(any("consent" in v
                            for v in plan["verify"]))

    def test_professional_required(self):
        plan = care.hospital_team_plan(
            "hospital_ward_logistics", "ala",
            [{"label": "r", "role": "hospital_logistics_carrier",
              "zone_label": "z"}],
            [{"label": "t", "kind": "supply_delivery_ward",
              "zone_label": "z"}],
            consent_confirmed=True, owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_possible_fall_yellow_privacy_red(self):
        plan = care._sample_eldercare()
        sim = care.eldercare_simulation_plan(
            plan, events=[{"label": "s", "kind": "possible_fall"}])
        self.assertEqual(sim["events"][0]["level"], "yellow")
        sim2 = care.eldercare_simulation_plan(
            plan,
            events=[{"label": "p", "kind": "privacy_request"}])
        self.assertEqual(sim2["level"], "red")
        self.assertTrue(sim2["simulated_only"])

    def test_uv_room_not_empty_red(self):
        plan = care._sample_hospital()
        sim = care.hospital_simulation_plan(
            plan, events=[{"label": "q", "kind": "room_not_empty"}])
        self.assertEqual(sim["level"], "red")

    def test_safety_gate(self):
        gate = care.eldercare_safety_gate_plan(
            {name: True for name in care._GATE_REQUIRED},
            responsible_professional_role="cuidadora nomeada",
            official_sources=["official: protocolo da equipe"])
        self.assertEqual(gate["level"], "green")
        self.assertFalse(gate["execution_allowed"])
        gate2 = care.eldercare_safety_gate_plan(
            {}, responsible_professional_role="cuidadora")
        self.assertEqual(gate2["level"], "yellow")

    def test_supplies(self):
        out = care.hospital_supplies_draft_plan(
            [{"supply_label": "luvas", "quantity": 100,
              "unit_label": "pares", "zone_label": "almoxarifado",
              "critical": True, "human_checked": False}],
            owner_approved=True)
        self.assertEqual(out["level"], "yellow")
        out2 = care.hospital_supplies_draft_plan(
            [{"supply_label": "luvas", "quantity": 100,
              "unit_label": "pares", "zone_label": "almoxarifado",
              "critical": True, "human_checked": True}],
            owner_approved=True)
        self.assertEqual(out2["level"], "green")
        self.assertEqual(out2["totals_by_unit"]["pares"], 100)

    def test_secret_and_dangerous_refused(self):
        plan = care.hospital_team_plan(
            "hospital_ward_logistics", "ala",
            [{"label": "r", "role": "hospital_logistics_carrier",
              "zone_label": "z"}],
            [{"label": "api_key=abc123",
              "kind": "supply_delivery_ward", "zone_label": "z"}],
            responsible_professional_role="enfermeira",
            consent_confirmed=True, owner_approved=True)
        self.assertEqual(plan["level"], "red")
        self.assertNotIn("abc123", str(plan))

    def test_self_check(self):
        out = care.run_all_tests()
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["passed"], out["checks"])


if __name__ == "__main__":
    unittest.main()
