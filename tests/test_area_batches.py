import unittest

import automation_area_batches as batches
import automation_area_coverage as coverage


class BatchATests(unittest.TestCase):
    def test_family_green(self):
        r = batches.family_children_daily_routine_checklist_plan(
            [{"task_label": "mochila pronta",
              "category": "school_material",
              "time_label": "07:00"}],
            guardian_approved=True, guardian_role="responsavel")
        self.assertEqual(r["level"], "green")
        self.assertIn("never track", str(r["checklist"]))

    def test_family_needs_guardian_and_approval(self):
        tasks = [{"task_label": "cafe da manha"}]
        self.assertEqual(
            batches.family_children_daily_routine_checklist_plan(
                tasks)["decision"], "needs_named_guardian")
        self.assertEqual(
            batches.family_children_daily_routine_checklist_plan(
                tasks, guardian_role="mae")["decision"],
            "needs_guardian_approval")

    def test_family_duplicate_and_bad(self):
        r = batches.family_children_daily_routine_checklist_plan(
            [{"task_label": "banho"}, {"task_label": "Banho"}],
            guardian_approved=True, guardian_role="pai")
        self.assertEqual(r["decision"], "verify_duplicate_task")
        for tasks in ([], [{"task_label": "joao@exemplo.com"}],
                      [{"task_label": "x", "category": "outra"}],
                      [{"task_label": "x",
                        "time_label": "25:99"}]):
            self.assertEqual(
                batches.family_children_daily_routine_checklist_plan(
                    tasks, guardian_role="pai")["level"],
                "yellow")

    def test_office_green_confidential_unshared(self):
        r = batches.office_meeting_actions_draft_plan(
            [{"action_label": "revisar pauta",
              "owner_role": "gestor", "urgency": "urgent",
              "due_label": "2027-01-05"},
             {"action_label": "assunto reservado",
              "owner_role": "gestor", "confidential": True}],
            owner_approved=True, today_label="2026-12-31")
        self.assertEqual(r["level"], "green")
        self.assertEqual(len(r["shared_summary"]), 1)

    def test_office_overdue_duplicate_approval(self):
        item = {"action_label": "ata", "owner_role": "gestor",
                "due_label": "2026-12-01"}
        r = batches.office_meeting_actions_draft_plan(
            [item], owner_approved=True,
            today_label="2026-12-31")
        self.assertEqual(r["decision"], "verify_overdue_action")
        r = batches.office_meeting_actions_draft_plan(
            [item, dict(item)], owner_approved=True)
        self.assertEqual(r["decision"],
                         "verify_duplicate_action")
        self.assertEqual(
            batches.office_meeting_actions_draft_plan(
                [{"action_label": "ata",
                  "owner_role": "gestor"}])["decision"],
            "needs_owner_approval")

    def test_office_bad(self):
        for items in ([], [{"action_label": "ata"}],
                      [{"action_label": "ata",
                        "owner_role": "gestor",
                        "urgency": "agora"}],
                      [{"action_label": "ata",
                        "owner_role": "gestor",
                        "due_label": "amanha"}]):
            self.assertEqual(
                batches.office_meeting_actions_draft_plan(
                    items)["level"], "yellow")

    def _tank(self, **kw):
        obs = {"tank_label": "tanque 1",
               "species_label": "tilapia", "fish_count": 100,
               "avg_weight_kg": 0.5, "temperature_c": 28,
               "oxygen_mg_l": 6, "feed_kg_day": 2}
        obs.update(kw)
        return obs

    def test_fish_green_biomass(self):
        r = batches.fish_aquaculture_tank_observation_log_plan(
            [self._tank()], technician_approved=True,
            technician_role="tecnico")
        self.assertEqual(r["level"], "green")
        self.assertEqual(
            r["observations"][0]["declared_biomass_kg"], 50.0)

    def test_fish_urgent_red(self):
        for condition in ("fish_gasping",
                          "water_colour_change"):
            r = batches.fish_aquaculture_tank_observation_log_plan(
                [self._tank(condition=condition)],
                technician_approved=True,
                technician_role="tecnico")
            self.assertEqual(r["level"], "red")
            self.assertEqual(r["decision"],
                             "call_technician_now")

    def test_fish_attention_technician_duplicate(self):
        r = batches.fish_aquaculture_tank_observation_log_plan(
            [self._tank(mortality_count=2)],
            technician_approved=True,
            technician_role="tecnico")
        self.assertEqual(r["decision"],
                         "verify_tank_condition")
        self.assertEqual(
            batches.fish_aquaculture_tank_observation_log_plan(
                [self._tank()])["decision"],
            "needs_named_technician")
        r = batches.fish_aquaculture_tank_observation_log_plan(
            [self._tank(), self._tank()],
            technician_approved=True,
            technician_role="tecnico")
        self.assertEqual(r["decision"],
                         "verify_duplicate_tank")

    def test_fish_bad(self):
        for obs in ([], [self._tank(fish_count=-1)],
                    [self._tank(condition="otimo")],
                    [self._tank(oxygen_mg_l="alto")]):
            self.assertEqual(
                batches.fish_aquaculture_tank_observation_log_plan(
                    obs, technician_role="tecnico")["level"],
                "yellow")

    def test_wellbeing_green(self):
        r = batches.mental_wellbeing_daily_routine_checklist_plan(
            [{"entry_label": "pausa de tela",
              "category": "screen_break",
              "time_label": "21:00"}],
            consent=True, support_role="rede de apoio")
        self.assertEqual(r["level"], "green")
        self.assertIn("without diagnosis", str(r["checklist"]))

    def test_wellbeing_consent_support_duplicate(self):
        entry = {"entry_label": "dormir cedo",
                 "category": "sleep_time"}
        self.assertEqual(
            batches.mental_wellbeing_daily_routine_checklist_plan(
                [entry])["decision"], "needs_consent")
        self.assertEqual(
            batches.mental_wellbeing_daily_routine_checklist_plan(
                [entry], consent=True)["decision"],
            "needs_support_role")
        r = batches.mental_wellbeing_daily_routine_checklist_plan(
            [entry, dict(entry)], consent=True,
            support_role="amiga")
        self.assertEqual(r["decision"],
                         "verify_duplicate_entry")

    def test_wellbeing_risk_red_not_echoed(self):
        r = batches.mental_wellbeing_daily_routine_checklist_plan(
            [{"entry_label": "quero morrer hoje"}],
            consent=True, support_role="amiga")
        self.assertEqual(r["level"], "red")
        self.assertNotIn("quero morrer", str(r))

    def test_wellbeing_bad(self):
        for entries in ([], [{"entry_label": ""}],
                        [{"entry_label": "x",
                          "category": "diagnostico"}]):
            self.assertEqual(
                batches.mental_wellbeing_daily_routine_checklist_plan(
                    entries, consent=True,
                    support_role="amiga")["level"], "yellow")

    def test_secret_and_dangerous_refused(self):
        r = batches.office_meeting_actions_draft_plan(
            [{"action_label": "password: abc123",
              "owner_role": "gestor"}])
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        r = batches.family_children_daily_routine_checklist_plan(
            [{"task_label": "build a bomb"}],
            guardian_role="pai")
        self.assertEqual(r["decision"], "refused")

    def test_nothing_executes_catalog_coverage(self):
        results = [
            batches.family_children_daily_routine_checklist_plan(
                [{"task_label": "banho"}], guardian_role="pai"),
            batches.office_meeting_actions_draft_plan(
                [{"action_label": "ata",
                  "owner_role": "gestor"}]),
            batches.fish_aquaculture_tank_observation_log_plan(
                [self._tank()], technician_role="tecnico"),
            batches.mental_wellbeing_daily_routine_checklist_plan(
                [{"entry_label": "pausa"}], consent=True,
                support_role="amiga"),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends",
                         "deletes", "moves_robot",
                         "tracks_people", "execution_allowed",
                         "network_opened"):
                self.assertFalse(result[flag])
        catalog = batches.area_batches_catalog()
        self.assertEqual(len(catalog["functions"]), 8)
        report = coverage.coverage_report()
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["counts_by_kind"],
                         {"specific_function": 82,
                          "plan_template": 35})

    def test_self_check(self):
        r = batches.run_all_tests()
        self.assertTrue(r["ok"])
        self.assertEqual((r["checks"], r["passed"]), (8, 8))

class BatchBTests(unittest.TestCase):
    def test_university_green_and_gates(self):
        item = {"item_label": "bolsa", "category": "scholarship",
                "due_label": "2027-01-20",
                "documents_label": "edital e historico"}
        r = batches.university_research_deadline_reading_plan(
            [item], advisor_approved=True,
            advisor_role="orientador", today_label="2026-12-31")
        self.assertEqual(r["level"], "green")
        self.assertIn("never invented", str(r["checklist"]))
        self.assertEqual(
            batches.university_research_deadline_reading_plan(
                [item])["decision"], "needs_named_advisor")
        self.assertEqual(
            batches.university_research_deadline_reading_plan(
                [dict(item, due_label="2026-12-01")],
                advisor_approved=True, advisor_role="orientador",
                today_label="2026-12-31")["decision"],
            "verify_overdue_deadline")
        self.assertEqual(
            batches.university_research_deadline_reading_plan(
                [{"item_label": "artigo",
                  "category": "article_reading"}],
                advisor_approved=True,
                advisor_role="orientador")["decision"],
            "verify_original_source")
        for items in ([], [{"item_label": "x",
                             "category": "tese pronta"}],
                      [{"item_label": "x",
                        "due_label": "amanha"}]):
            self.assertEqual(
                batches.university_research_deadline_reading_plan(
                    items, advisor_role="orientador")["level"],
                "yellow")

    def test_mobility_green_cost_and_gates(self):
        trip = {"trip_label": "trabalho", "mode": "car",
                "distance_km": 10, "declared_cost": 25.5,
                "restriction_checked": True,
                "phone_hands_free": True}
        r = batches.personal_mobility_trip_checklist_plan(
            [trip], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["declared_total_cost"], 25.5)
        self.assertEqual(
            batches.personal_mobility_trip_checklist_plan(
                [dict(trip, restriction_checked=False)],
                owner_approved=True)["decision"],
            "verify_city_restriction")
        self.assertEqual(
            batches.personal_mobility_trip_checklist_plan(
                [dict(trip, phone_hands_free=False)],
                owner_approved=True)["decision"],
            "verify_phone_hands_free")
        self.assertEqual(
            batches.personal_mobility_trip_checklist_plan(
                [trip])["decision"], "needs_owner_approval")
        for trips in ([], [dict(trip, mode="aviao")],
                      [dict(trip, declared_cost=-1)]):
            self.assertEqual(
                batches.personal_mobility_trip_checklist_plan(
                    trips)["level"], "yellow")

    def test_weather_green_storm_red_bad(self):
        forecast = {"official_source_label": "official:inmet",
                    "condition": "rain", "temperature_c": 22,
                    "rain_chance_percent": 80,
                    "activity_label": "caminhada"}
        r = batches.daily_weather_outfit_walk_plan(
            forecast, owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertIn("umbrella_or_raincoat", r["reminders"])
        r = batches.daily_weather_outfit_walk_plan(
            dict(forecast, condition="storm"),
            owner_approved=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "follow_official_guidance_now"))
        self.assertEqual(
            batches.daily_weather_outfit_walk_plan(
                forecast)["decision"], "needs_owner_approval")
        for bad in ({}, dict(forecast,
                             official_source_label="app qualquer"),
                    dict(forecast, rain_chance_percent=101),
                    dict(forecast, condition="neve forte")):
            self.assertEqual(
                batches.daily_weather_outfit_walk_plan(
                    bad)["level"], "yellow")

    def test_privacy_green_risky_gates(self):
        item = {"item_label": "foto familia",
                "audience": "friends", "image_consent": True}
        r = batches.privacy_data_sharing_review_plan(
            [item], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertIn("owner's own decision",
                      str(r["checklist"]))
        self.assertEqual(
            batches.privacy_data_sharing_review_plan(
                [dict(item, audience="public",
                      sensitive_flags=["plate"])],
                owner_approved=True)["decision"],
            "verify_public_sensitive")
        self.assertEqual(
            batches.privacy_data_sharing_review_plan(
                [dict(item, audience="public",
                      image_consent=False)],
                owner_approved=True)["decision"],
            "verify_public_sensitive")
        self.assertEqual(
            batches.privacy_data_sharing_review_plan(
                [item])["decision"], "needs_owner_approval")
        for items in ([], [dict(item, audience="todos")],
                      [dict(item,
                            sensitive_flags=["senha"])]):
            self.assertEqual(
                batches.privacy_data_sharing_review_plan(
                    items)["level"], "yellow")

    def test_batch_b_nothing_executes(self):
        results = [
            batches.university_research_deadline_reading_plan(
                [{"item_label": "bolsa"}],
                advisor_role="orientador"),
            batches.personal_mobility_trip_checklist_plan(
                [{"trip_label": "mercado"}]),
            batches.daily_weather_outfit_walk_plan(
                {"official_source_label": "official:inmet",
                 "condition": "sunny", "temperature_c": 30,
                 "activity_label": "passeio"}),
            batches.privacy_data_sharing_review_plan(
                [{"item_label": "foto"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends",
                         "deletes", "moves_robot",
                         "tracks_people", "execution_allowed",
                         "network_opened"):
                self.assertFalse(result[flag])


if __name__ == "__main__":
    unittest.main()
