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
        self.assertEqual(len(catalog["functions"]), 43)
        report = coverage.coverage_report()
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["counts_by_kind"],
                         {"specific_function": 117,
                          "plan_template": 0})

    def test_self_check(self):
        r = batches.run_all_tests()
        self.assertTrue(r["ok"])
        self.assertEqual((r["checks"], r["passed"]), (43, 43))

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


class BatchCTests(unittest.TestCase):
    def test_public_services_green_and_gates(self):
        item = {"item_label": "renovar documento",
                "agency_label": "orgao oficial",
                "official_source_label": "official:gov",
                "due_label": "2027-01-20",
                "documents_label": "documentos do edital"}
        r = batches.public_services_citizenship_deadline_plan(
            [item], citizen_approved=True,
            today_label="2026-12-31")
        self.assertEqual(r["level"], "green")
        self.assertIn("official agency source",
                      str(r["checklist"]))
        self.assertEqual(
            batches.public_services_citizenship_deadline_plan(
                [dict(item, due_label="2026-12-01")],
                citizen_approved=True,
                today_label="2026-12-31")["decision"],
            "verify_overdue_deadline")
        self.assertEqual(
            batches.public_services_citizenship_deadline_plan(
                [item])["decision"], "needs_citizen_approval")
        for items in ([], [dict(item,
                                 official_source_label="site qualquer")],
                      [dict(item, category="favor")],
                      [dict(item, due_label="amanha")]):
            self.assertEqual(
                batches.public_services_citizenship_deadline_plan(
                    items)["level"], "yellow")

    def test_environment_green_totals_hazardous_red(self):
        entry = {"entry_label": "reciclavel",
                 "category": "recycling",
                 "declared_quantity": 2, "unit": "kg"}
        r = batches.environment_home_habits_observation_plan(
            [entry, dict(entry, entry_label="papelao",
                         declared_quantity=1.5)],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["declared_totals"]["recycling:kg"], 3.5)
        r = batches.environment_home_habits_observation_plan(
            [dict(entry, condition="hazardous_waste")],
            owner_approved=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "special_collection_only"))
        self.assertEqual(
            batches.environment_home_habits_observation_plan(
                [entry])["decision"], "needs_owner_approval")
        for entries in ([], [dict(entry, unit="sacos")],
                        [dict(entry, declared_quantity=-1)]):
            self.assertEqual(
                batches.environment_home_habits_observation_plan(
                    entries)["level"], "yellow")

    def test_sport_green_stop_red_gates(self):
        act = {"activity_label": "trilha", "category": "hike",
               "intensity": "moderate", "duration_minutes": 90,
               "water_checked": True, "route_checked": True}
        r = batches.sport_leisure_tourism_activity_checklist_plan(
            [act], participant_approved=True)
        self.assertEqual(r["level"], "green")
        for condition in ("pain", "dizziness", "extreme_heat"):
            r = batches.sport_leisure_tourism_activity_checklist_plan(
                [dict(act, condition=condition)],
                participant_approved=True)
            self.assertEqual((r["level"], r["decision"]),
                             ("red", "stop_seek_professional"))
        self.assertEqual(
            batches.sport_leisure_tourism_activity_checklist_plan(
                [dict(act, water_checked=False)],
                participant_approved=True)["decision"],
            "verify_water_route")
        self.assertEqual(
            batches.sport_leisure_tourism_activity_checklist_plan(
                [dict(act, intensity="high")],
                participant_approved=True)["decision"],
            "needs_named_professional")
        self.assertEqual(
            batches.sport_leisure_tourism_activity_checklist_plan(
                [act])["decision"], "needs_participant_approval")
        for acts in ([], [dict(act, category="luta")],
                     [dict(act, duration_minutes=-5)]):
            self.assertEqual(
                batches.sport_leisure_tourism_activity_checklist_plan(
                    acts)["level"], "yellow")

    def test_culture_green_permission_credit_gates(self):
        proj = {"project_label": "curta", "category": "script",
                "rights_status": "own_work"}
        r = batches.culture_media_creation_rights_draft_plan(
            [proj], creator_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertIn("author credit", str(r["checklist"]))
        self.assertEqual(
            batches.culture_media_creation_rights_draft_plan(
                [dict(proj, category="music",
                      rights_status="permission_missing")],
                creator_approved=True)["decision"],
            "verify_permission")
        self.assertEqual(
            batches.culture_media_creation_rights_draft_plan(
                [dict(proj, category="image",
                      rights_status="permission_recorded")],
                creator_approved=True)["decision"],
            "verify_author_credit")
        self.assertEqual(
            batches.culture_media_creation_rights_draft_plan(
                [proj])["decision"], "needs_creator_approval")
        for projects in ([], [dict(proj, category="copia")],
                         [dict(proj, date_label="amanha")]):
            self.assertEqual(
                batches.culture_media_creation_rights_draft_plan(
                    projects)["level"], "yellow")

    def test_batch_c_nothing_executes(self):
        results = [
            batches.public_services_citizenship_deadline_plan(
                [{"item_label": "documento",
                  "agency_label": "orgao",
                  "official_source_label": "official:gov"}]),
            batches.environment_home_habits_observation_plan(
                [{"entry_label": "reciclavel"}]),
            batches.sport_leisure_tourism_activity_checklist_plan(
                [{"activity_label": "caminhada",
                  "water_checked": True}]),
            batches.culture_media_creation_rights_draft_plan(
                [{"project_label": "curta",
                  "rights_status": "own_work"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends",
                         "deletes", "moves_robot",
                         "tracks_people", "execution_allowed",
                         "network_opened"):
                self.assertFalse(result[flag])


if __name__ == "__main__":
    unittest.main()


class BatchDTests(unittest.TestCase):
    def test_world_green_stop_red_gates(self):
        item = {"place_label": "rota seca",
                "season": "dry_season",
                "local_risk": "desert_heat",
                "official_source_label": "official:local",
                "water_shade_rest_checked": True}
        r = batches.world_contexts_local_adaptation_plan(
            [item], guide_approved=True, guide_role="guia local")
        self.assertEqual(r["level"], "green")
        self.assertIn("never copied", str(r["checklist"]))
        for condition in ("official_alert", "no_water_on_route"):
            r = batches.world_contexts_local_adaptation_plan(
                [dict(item, condition=condition)],
                guide_approved=True, guide_role="guia local")
            self.assertEqual((r["level"], r["decision"]),
                             ("red",
                              "follow_local_official_alert"))
        self.assertEqual(
            batches.world_contexts_local_adaptation_plan(
                [item])["decision"], "needs_named_local_guide")
        self.assertEqual(
            batches.world_contexts_local_adaptation_plan(
                [dict(item, water_shade_rest_checked=False)],
                guide_approved=True,
                guide_role="guia")["decision"],
            "verify_water_shade_rest")
        for items in ([], [dict(item, season="verao")],
                      [dict(item,
                            official_source_label="blog")]):
            self.assertEqual(
                batches.world_contexts_local_adaptation_plan(
                    items, guide_role="guia")["level"], "yellow")

    def test_pregnancy_green_urgent_red_gates(self):
        entry = {"entry_label": "consulta pre-natal",
                 "category": "prenatal_appointment",
                 "date_label": "2027-01-20"}
        r = batches.pregnancy_baby_care_reminder_log_plan(
            [entry], family_approved=True,
            professional_role="obstetra")
        self.assertEqual(r["level"], "green")
        self.assertIn("seek care now", str(r["checklist"]))
        for condition in ("bleeding", "strong_pain",
                          "baby_fever"):
            r = batches.pregnancy_baby_care_reminder_log_plan(
                [dict(entry, condition=condition)],
                family_approved=True,
                professional_role="pediatra")
            self.assertEqual((r["level"], r["decision"]),
                             ("red", "seek_care_now"))
        self.assertEqual(
            batches.pregnancy_baby_care_reminder_log_plan(
                [entry])["decision"], "needs_named_professional")
        self.assertEqual(
            batches.pregnancy_baby_care_reminder_log_plan(
                [entry], professional_role="obstetra")["decision"],
            "needs_family_approval")
        for entries in ([], [dict(entry, category="remedio")],
                        [dict(entry, date_label="amanha")]):
            self.assertEqual(
                batches.pregnancy_baby_care_reminder_log_plan(
                    entries,
                    professional_role="obstetra")["level"],
                "yellow")

    def test_rehab_green_stop_red_gates(self):
        sess = {"exercise_label": "exercicio prescrito",
                "prescribed_by_professional": True,
                "pain_before": 3, "pain_after": 2,
                "support_checked": True}
        r = batches.rehabilitation_prescribed_exercise_log_plan(
            [sess], therapist_approved=True,
            therapist_role="fisioterapeuta")
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["sessions"][0]["pain_delta"], -1.0)
        for condition in ("pain_increased", "dizziness", "fall"):
            r = batches.rehabilitation_prescribed_exercise_log_plan(
                [dict(sess, condition=condition)],
                therapist_approved=True,
                therapist_role="fisioterapeuta")
            self.assertEqual((r["level"], r["decision"]),
                             ("red",
                              "stop_exercise_seek_therapist"))
        self.assertEqual(
            batches.rehabilitation_prescribed_exercise_log_plan(
                [dict(sess, prescribed_by_professional=False)],
                therapist_approved=True,
                therapist_role="fisio")["decision"],
            "verify_prescription")
        self.assertEqual(
            batches.rehabilitation_prescribed_exercise_log_plan(
                [dict(sess, pain_after=5)],
                therapist_approved=True,
                therapist_role="fisio")["decision"],
            "verify_pain_increase")
        for sessions in ([], [dict(sess, pain_before=11)],
                         [dict(sess, condition="otimo")]):
            self.assertEqual(
                batches.rehabilitation_prescribed_exercise_log_plan(
                    sessions, therapist_role="fisio")["level"],
                "yellow")

    def test_ergonomics_green_stop_red_gates(self):
        station = {"station_label": "posto 1",
                   "chair_screen_keyboard_checked": True,
                   "feet_support_checked": True,
                   "break_recorded": True}
        r = batches.worker_ergonomics_workstation_check_plan(
            [station], employer_approved=True,
            professional_role="saude do trabalho")
        self.assertEqual(r["level"], "green")
        self.assertIn("without punishing", str(r["checklist"]))
        for symptom in ("persistent_pain", "tingling"):
            r = batches.worker_ergonomics_workstation_check_plan(
                [dict(station, symptom=symptom)],
                employer_approved=True,
                professional_role="saude do trabalho")
            self.assertEqual((r["level"], r["decision"]),
                             ("red", "stop_seek_evaluation"))
        self.assertEqual(
            batches.worker_ergonomics_workstation_check_plan(
                [dict(station, break_recorded=False)],
                employer_approved=True,
                professional_role="saude")["decision"],
            "verify_workstation_breaks")
        self.assertEqual(
            batches.worker_ergonomics_workstation_check_plan(
                [station])["decision"],
                "needs_named_professional")
        for stations in ([], [dict(station, symptom="dor")],
                         [dict(station,
                               break_recorded="sim")]):
            self.assertEqual(
                batches.worker_ergonomics_workstation_check_plan(
                    stations, professional_role="saude")["level"],
                "yellow")

    def test_batch_d_nothing_executes(self):
        results = [
            batches.world_contexts_local_adaptation_plan(
                [{"place_label": "rota", "season": "summer",
                  "local_risk": "normal",
                  "official_source_label": "official:local"}],
                guide_role="guia"),
            batches.pregnancy_baby_care_reminder_log_plan(
                [{"entry_label": "mala maternidade",
                  "category": "maternity_bag"}],
                professional_role="obstetra"),
            batches.rehabilitation_prescribed_exercise_log_plan(
                [{"exercise_label": "exercicio",
                  "prescribed_by_professional": True,
                  "support_checked": True}],
                therapist_role="fisio"),
            batches.worker_ergonomics_workstation_check_plan(
                [{"station_label": "posto",
                  "chair_screen_keyboard_checked": True,
                  "feet_support_checked": True,
                  "break_recorded": True}],
                professional_role="saude"),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends",
                         "deletes", "moves_robot",
                         "tracks_people", "execution_allowed",
                         "network_opened"):
                self.assertFalse(result[flag])


class BatchETests(unittest.TestCase):
    def test_food_green_stop_red_gates(self):
        batch = {"batch_label": "lote 1",
                 "ingredient_label": "ingrediente a",
                 "chamber_temperature_c": 4,
                 "declared_min_c": 2, "declared_max_c": 6,
                 "hygiene_checked": True,
                 "water_refrigeration_checked": True,
                 "expiry_label": "2027-01-20"}
        r = batches.food_industry_batch_quality_log_plan(
            [batch], technician_approved=True,
            technician_role="responsavel tecnico",
            today_label="2026-12-31")
        self.assertEqual(r["level"], "green")
        self.assertIn("traceable", str(r["checklist"]))
        for condition in ("expired_product", "no_hygiene",
                          "no_water", "no_refrigeration"):
            r = batches.food_industry_batch_quality_log_plan(
                [dict(batch, condition=condition)],
                technician_approved=True,
                technician_role="tecnico",
                today_label="2026-12-31")
            self.assertEqual((r["level"], r["decision"]),
                             ("red",
                              "stop_line_call_technician"))
        r = batches.food_industry_batch_quality_log_plan(
            [dict(batch, expiry_label="2026-12-01")],
            technician_approved=True, technician_role="tecnico",
            today_label="2026-12-31")
        self.assertEqual(r["level"], "red")
        self.assertEqual(
            batches.food_industry_batch_quality_log_plan(
                [dict(batch, chamber_temperature_c=9)],
                technician_approved=True,
                technician_role="tecnico",
                today_label="2026-12-31")["decision"],
            "verify_temperature_range")
        self.assertEqual(
            batches.food_industry_batch_quality_log_plan(
                [batch])["decision"], "needs_named_technician")
        for batches_in in ([], [dict(batch, declared_min_c=7)],
                           [dict(batch, condition="otimo")]):
            self.assertEqual(
                batches.food_industry_batch_quality_log_plan(
                    batches_in,
                    technician_role="tecnico")["level"],
                "yellow")

    def test_textile_green_stop_red_gates(self):
        item = {"fabric_label": "tecido a",
                "composition_label": "algodao",
                "meters_available": 10, "pieces": 4,
                "meters_per_piece": 2,
                "leftover_reuse_label": "retalho para bolso",
                "pattern_matches_fabric": True,
                "sewing_checked": True}
        r = batches.textile_garment_cutting_waste_plan(
            [item], workshop_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(
            r["items"][0]["declared_meters_needed"], 8.0)
        self.assertEqual(
            r["items"][0]["declared_meters_remaining"], 2.0)
        for bad in (dict(item, condition="pattern_mismatch"),
                    dict(item, pattern_matches_fabric=False)):
            r = batches.textile_garment_cutting_waste_plan(
                [bad], workshop_approved=True)
            self.assertEqual((r["level"], r["decision"]),
                             ("red",
                              "stop_cutting_verify_pattern"))
        self.assertEqual(
            batches.textile_garment_cutting_waste_plan(
                [dict(item, pieces=6)],
                workshop_approved=True)["decision"],
            "verify_fabric_shortage")
        self.assertEqual(
            batches.textile_garment_cutting_waste_plan(
                [item])["decision"], "needs_workshop_approval")
        for items in ([], [dict(item, meters_available=-1)],
                      [dict(item, sewing_checked="sim")]):
            self.assertEqual(
                batches.textile_garment_cutting_waste_plan(
                    items)["level"], "yellow")

    def test_solar_green_stop_red_gates(self):
        entry = {"system_label": "sistema 1",
                 "monthly_consumption_kwh": 300,
                 "monthly_generation_kwh": 240,
                 "battery_percent": 80,
                 "visual_inspection_checked": True}
        r = batches.solar_battery_generation_observation_plan(
            [entry], installer_approved=True,
            installer_role="instalador")
        self.assertEqual(r["level"], "green")
        self.assertEqual(
            r["entries"][0]
            ["declared_generation_share_percent"], 80.0)
        self.assertIn("never a savings promise",
                      str(r["checklist"]))
        for condition in ("exposed_wire", "burning_smell",
                          "swollen_battery"):
            r = batches.solar_battery_generation_observation_plan(
                [dict(entry, condition=condition)],
                installer_approved=True,
                installer_role="eletricista")
            self.assertEqual((r["level"], r["decision"]),
                             ("red", "stop_call_installer_now"))
        self.assertEqual(
            batches.solar_battery_generation_observation_plan(
                [entry])["decision"], "needs_named_installer")
        self.assertEqual(
            batches.solar_battery_generation_observation_plan(
                [dict(entry,
                      visual_inspection_checked=False)],
                installer_approved=True,
                installer_role="instalador")["decision"],
            "verify_visual_inspection")
        for entries in ([], [dict(entry, battery_percent=101)],
                        [dict(entry, condition="otimo")]):
            self.assertEqual(
                batches.solar_battery_generation_observation_plan(
                    entries,
                    installer_role="instalador")["level"],
                "yellow")

    def test_sanitation_green_urgent_red_gates(self):
        report = {"report_label": "vazamento esquina",
                  "category": "street_leak",
                  "street_reference_label":
                      "rua a esquina rua b",
                  "agency_label": "orgao de saneamento",
                  "protocol_label": "protocolo aberto"}
        r = batches.municipal_sanitation_report_draft_plan(
            [report], resident_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertIn("without exposing", str(r["checklist"]))
        r = batches.municipal_sanitation_report_draft_plan(
            [dict(report,
                  condition="open_sewage_near_school")],
            resident_approved=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "notify_official_agency_now"))
        self.assertEqual(
            batches.municipal_sanitation_report_draft_plan(
                [report])["decision"],
            "needs_resident_approval")
        self.assertEqual(
            batches.municipal_sanitation_report_draft_plan(
                [report, report],
                resident_approved=True)["decision"],
            "verify_duplicate_report")
        for reports in ([], [dict(report, category="buraco")],
                        [dict(report, agency_label="")]):
            self.assertEqual(
                batches.municipal_sanitation_report_draft_plan(
                    reports)["level"], "yellow")

    def test_batch_e_nothing_executes(self):
        results = [
            batches.food_industry_batch_quality_log_plan(
                [{"batch_label": "lote",
                  "ingredient_label": "ingrediente",
                  "chamber_temperature_c": 4,
                  "declared_min_c": 2, "declared_max_c": 6,
                  "hygiene_checked": True,
                  "water_refrigeration_checked": True}],
                technician_role="tecnico"),
            batches.textile_garment_cutting_waste_plan(
                [{"fabric_label": "tecido",
                  "composition_label": "algodao",
                  "meters_available": 5, "pieces": 2,
                  "meters_per_piece": 2,
                  "pattern_matches_fabric": True,
                  "sewing_checked": True}]),
            batches.solar_battery_generation_observation_plan(
                [{"system_label": "sistema",
                  "monthly_consumption_kwh": 100,
                  "monthly_generation_kwh": 50,
                  "visual_inspection_checked": True}],
                installer_role="instalador"),
            batches.municipal_sanitation_report_draft_plan(
                [{"report_label": "bueiro entupido",
                  "category": "clogged_drain",
                  "street_reference_label": "rua a",
                  "agency_label": "orgao municipal"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends",
                         "deletes", "moves_robot",
                         "tracks_people", "execution_allowed",
                         "network_opened"):
                self.assertFalse(result[flag])
        catalog = batches.area_batches_catalog()
        self.assertEqual(len(catalog["functions"]), 43)
        self.assertEqual(len(catalog["batch_e"]), 4)


class BatchFTests(unittest.TestCase):
    def test_terminal_green_stop_red_gates(self):
        trip = {"trip_label": "voo manha",
                "terminal_type": "airport",
                "document_label": "documento com foto",
                "document_expiry_label": "2028-01-20",
                "name_matches_ticket": True,
                "accessibility_checked": True,
                "arrival_time_label": "08:00"}
        r = batches.ports_airports_terminal_trip_checklist_plan(
            [trip], traveler_approved=True,
            today_label="2026-12-31")
        self.assertEqual(r["level"], "green")
        self.assertIn("accessible route", str(r["checklist"]))
        for bad in (dict(trip, condition="document_expired"),
                    dict(trip, condition="name_mismatch"),
                    dict(trip, name_matches_ticket=False),
                    dict(trip,
                         document_expiry_label="2026-01-01")):
            r = batches.ports_airports_terminal_trip_checklist_plan(
                [bad], traveler_approved=True,
                today_label="2026-12-31")
            self.assertEqual(
                (r["level"], r["decision"]),
                ("red", "stop_fix_document_or_name"))
        self.assertEqual(
            batches.ports_airports_terminal_trip_checklist_plan(
                [dict(trip, accessibility_checked=False)],
                traveler_approved=True,
                today_label="2026-12-31")["decision"],
            "verify_accessible_route")
        self.assertEqual(
            batches.ports_airports_terminal_trip_checklist_plan(
                [trip], today_label="2026-12-31")["decision"],
            "needs_traveler_approval")
        for trips in ([], [dict(trip, terminal_type="foguete")],
                      [dict(trip, arrival_time_label="25:99")]):
            self.assertEqual(
                batches.ports_airports_terminal_trip_checklist_plan(
                    trips, today_label="2026-12-31")["level"],
                "yellow")

    def test_rail_green_closed_red_gates(self):
        leg = {"leg_label": "metro centro", "mode": "metro",
               "official_source_label": "official:metro",
               "transfer_buffer_minutes": 10,
               "crowding": "normal",
               "alternative_label": "onibus avenida"}
        r = batches.rail_metro_urban_route_plan(
            [leg], passenger_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(
            r["declared_total_transfer_minutes"], 10.0)
        r = batches.rail_metro_urban_route_plan(
            [dict(leg, condition="line_closed")],
            passenger_approved=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "stop_line_closed_official"))
        self.assertEqual(
            batches.rail_metro_urban_route_plan(
                [dict(leg, transfer_buffer_minutes=2)],
                passenger_approved=True)["decision"],
            "verify_transfer_buffer")
        self.assertEqual(
            batches.rail_metro_urban_route_plan(
                [leg])["decision"], "needs_passenger_approval")
        for legs in ([], [dict(leg,
                                official_source_label="blog")],
                     [dict(leg, crowding="lotado")]):
            self.assertEqual(
                batches.rail_metro_urban_route_plan(
                    legs)["level"], "yellow")

    def test_telecom_green_unknown_device_red_gates(self):
        entry = {"entry_label": "internet casa",
                 "declared_plan_mbps": 300,
                 "declared_measured_mbps": 270,
                 "declared_devices": 6,
                 "vault_checked": True}
        r = batches.telecom_local_network_observation_plan(
            [entry], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(
            r["entries"][0]
            ["declared_speed_share_percent"], 90.0)
        r = batches.telecom_local_network_observation_plan(
            [dict(entry, condition="unknown_device")],
            owner_approved=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "stop_unknown_device_owner"))
        self.assertEqual(
            batches.telecom_local_network_observation_plan(
                [dict(entry, declared_drops=3)],
                owner_approved=True)["decision"],
            "verify_drops_protocol")
        self.assertEqual(
            batches.telecom_local_network_observation_plan(
                [entry])["decision"], "needs_owner_approval")
        for entries in ([], [dict(entry,
                                   declared_plan_mbps=-1)],
                        [dict(entry, condition="otimo")]):
            self.assertEqual(
                batches.telecom_local_network_observation_plan(
                    entries)["level"], "yellow")

    def test_cooperative_green_no_quorum_red_gates(self):
        item = {"item_label": "rateio telhado",
                "category": "cost_share",
                "declared_total_cost": 1200,
                "declared_members": 12}
        r = batches.cooperative_assembly_minutes_cost_share_plan(
            [item], assembly_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(
            r["items"][0]["declared_share_per_member"], 100.0)
        vote = {"item_label": "votacao obra",
                "category": "vote", "declared_present": 8,
                "declared_quorum": 10,
                "declared_votes_for": 6,
                "declared_votes_against": 1,
                "declared_abstentions": 1}
        r = batches.cooperative_assembly_minutes_cost_share_plan(
            [vote], assembly_approved=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "stop_vote_no_quorum"))
        self.assertEqual(
            batches.cooperative_assembly_minutes_cost_share_plan(
                [dict(vote, declared_present=12,
                      declared_votes_for=11)],
                assembly_approved=True)["decision"],
            "verify_vote_total")
        self.assertEqual(
            batches.cooperative_assembly_minutes_cost_share_plan(
                [item])["decision"], "needs_assembly_approval")
        for items in ([], [dict(item, category="festa")],
                      [dict(item, declared_members=-1)]):
            self.assertEqual(
                batches.cooperative_assembly_minutes_cost_share_plan(
                    items)["level"], "yellow")

    def test_batch_f_nothing_executes(self):
        results = [
            batches.ports_airports_terminal_trip_checklist_plan(
                [{"trip_label": "embarque",
                  "terminal_type": "port",
                  "document_label": "documento",
                  "name_matches_ticket": True,
                  "accessibility_checked": True}],
                today_label="2026-12-31"),
            batches.rail_metro_urban_route_plan(
                [{"leg_label": "metro",
                  "official_source_label": "official:metro",
                  "transfer_buffer_minutes": 10}]),
            batches.telecom_local_network_observation_plan(
                [{"entry_label": "rede",
                  "declared_plan_mbps": 100,
                  "declared_measured_mbps": 90,
                  "vault_checked": True}]),
            batches.cooperative_assembly_minutes_cost_share_plan(
                [{"item_label": "ata", "category": "minutes",
                  "minutes_read_back": True}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends",
                         "deletes", "moves_robot",
                         "tracks_people", "execution_allowed",
                         "network_opened"):
                self.assertFalse(result[flag])
        catalog = batches.area_batches_catalog()
        self.assertEqual(len(catalog["functions"]), 43)
        self.assertEqual(len(catalog["batch_f"]), 4)


class BatchGTests(unittest.TestCase):
    def test_insurance_green_unwritten_red_gates(self):
        policy = {"policy_label": "seguro casa",
                  "category": "home",
                  "coverage_label": "incendio e roubo",
                  "exclusions_read": True,
                  "inventory_photo_checked": True,
                  "inventory_offsite_checked": True,
                  "declared_premium": 120,
                  "renewal_label": "2027-01-20"}
        r = batches.insurance_family_protection_policy_review_plan(
            [policy], family_approved=True,
            broker_role="corretor", today_label="2026-12-31")
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["declared_premium_total"], 120.0)
        r = batches.insurance_family_protection_policy_review_plan(
            [dict(policy, promised_coverage_written=False)],
            family_approved=True, broker_role="corretor")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "stop_coverage_not_written"))
        self.assertEqual(
            batches.insurance_family_protection_policy_review_plan(
                [dict(policy, exclusions_read=False)],
                family_approved=True,
                broker_role="corretor")["decision"],
            "verify_exclusions_read")
        self.assertEqual(
            batches.insurance_family_protection_policy_review_plan(
                [policy], family_approved=True)["decision"],
            "needs_named_broker")
        for policies in ([], [dict(policy, category="aposta")],
                         [dict(policy, declared_premium=-1)]):
            self.assertEqual(
                batches.insurance_family_protection_policy_review_plan(
                    policies, broker_role="corretor")["level"],
                "yellow")

    def test_real_estate_green_debt_red_gates(self):
        prop = {"property_label": "casa bairro a",
                "category": "buy", "declared_price": 300000,
                "declared_taxes_fees": 15000,
                "documents_checked": True,
                "visit_notes_label": "visita registrada"}
        r = batches.real_estate_purchase_sale_checklist_plan(
            [prop], buyer_approved=True,
            professional_role="advogado")
        self.assertEqual(r["level"], "green")
        self.assertEqual(
            r["properties"][0]["declared_total_cost"], 315000.0)
        for bad in (dict(prop, declared_debt_amount=5000),
                    dict(prop, document_missing=True)):
            r = batches.real_estate_purchase_sale_checklist_plan(
                [bad], buyer_approved=True,
                professional_role="advogado")
            self.assertEqual(
                (r["level"], r["decision"]),
                ("red", "stop_debt_or_missing_document"))
        self.assertEqual(
            batches.real_estate_purchase_sale_checklist_plan(
                [dict(prop, documents_checked=False)],
                buyer_approved=True,
                professional_role="advogado")["decision"],
            "verify_documents")
        self.assertEqual(
            batches.real_estate_purchase_sale_checklist_plan(
                [prop], buyer_approved=True)["decision"],
            "needs_named_professional")
        for props in ([], [dict(prop, category="leilao")],
                      [dict(prop, declared_price=-1)]):
            self.assertEqual(
                batches.real_estate_purchase_sale_checklist_plan(
                    props,
                    professional_role="advogado")["level"],
                "yellow")

    def test_hr_green_hours_mismatch_red_gates(self):
        record = {"record_label": "equipe vendas",
                  "category": "vacation",
                  "coverage_checked": True}
        r = batches.small_team_hr_schedule_records_plan(
            [record], manager_approved=True,
            accountant_role="contador")
        self.assertEqual(r["level"], "green")
        hours = {"record_label": "turno manha",
                 "category": "overtime", "declared_hours": 10,
                 "agreed_hours": 8,
                 "shown_to_employee": True}
        r = batches.small_team_hr_schedule_records_plan(
            [hours], manager_approved=True,
            accountant_role="contador")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "stop_hours_mismatch"))
        self.assertEqual(
            r["records"][0]["declared_hours_difference"], 2.0)
        self.assertEqual(
            batches.small_team_hr_schedule_records_plan(
                [dict(record, coverage_checked=False)],
                manager_approved=True,
                accountant_role="contador")["decision"],
            "verify_team_coverage")
        self.assertEqual(
            batches.small_team_hr_schedule_records_plan(
                [record], manager_approved=True)["decision"],
            "needs_named_accountant")
        for records in ([], [dict(record, category="vigilancia")],
                        [dict(record, declared_hours=-1)]):
            self.assertEqual(
                batches.small_team_hr_schedule_records_plan(
                    records,
                    accountant_role="contador")["level"],
                "yellow")

    def test_photo_green_consent_red_gates(self):
        job = {"job_label": "ensaio familia",
               "category": "photo", "equipment_checked": True,
               "image_consent_recorded": True,
               "contract_label": "contrato assinado",
               "declared_backup_places": 2}
        r = batches.photography_video_design_job_checklist_plan(
            [job], creator_approved=True, client_approved=True)
        self.assertEqual(r["level"], "green")
        r = batches.photography_video_design_job_checklist_plan(
            [dict(job, image_consent_recorded=False)],
            creator_approved=True, client_approved=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "stop_no_image_consent"))
        r = batches.photography_video_design_job_checklist_plan(
            [dict(job, declared_backup_places=1,
                  card_cleared=True)],
            creator_approved=True, client_approved=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "stop_card_cleared_early"))
        self.assertEqual(
            batches.photography_video_design_job_checklist_plan(
                [dict(job, declared_backup_places=1)],
                creator_approved=True,
                client_approved=True)["decision"],
            "verify_two_place_backup")
        self.assertEqual(
            batches.photography_video_design_job_checklist_plan(
                [job], creator_approved=True)["decision"],
            "needs_client_approval")
        for jobs in ([], [dict(job, category="vigilancia")],
                     [dict(job, declared_backup_places=-1)]):
            self.assertEqual(
                batches.photography_video_design_job_checklist_plan(
                    jobs)["level"], "yellow")

    def test_batch_g_nothing_executes(self):
        results = [
            batches.insurance_family_protection_policy_review_plan(
                [{"policy_label": "seguro casa",
                  "exclusions_read": True,
                  "inventory_photo_checked": True,
                  "inventory_offsite_checked": True}],
                broker_role="corretor"),
            batches.real_estate_purchase_sale_checklist_plan(
                [{"property_label": "casa bairro a",
                  "documents_checked": True}],
                professional_role="advogado"),
            batches.small_team_hr_schedule_records_plan(
                [{"record_label": "equipe vendas",
                  "category": "vacation",
                  "coverage_checked": True}],
                accountant_role="contador"),
            batches.photography_video_design_job_checklist_plan(
                [{"job_label": "ensaio familia",
                  "equipment_checked": True,
                  "image_consent_recorded": True,
                  "contract_label": "contrato assinado",
                  "declared_backup_places": 2}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends",
                         "deletes", "moves_robot",
                         "tracks_people", "execution_allowed",
                         "network_opened"):
                self.assertFalse(result[flag])
        catalog = batches.area_batches_catalog()
        self.assertEqual(len(catalog["functions"]), 43)
        self.assertEqual(len(catalog["batch_g"]), 4)
        report = coverage.coverage_report()
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["counts_by_kind"],
                         {"specific_function": 117,
                          "plan_template": 0})



class BatchHTests(unittest.TestCase):
    def test_batch_green_red_gates(self):
        item={"item_label":"item exemplo","category":'hive_observation',"checked":True}
        self.assertEqual(batches.beekeeping_pollinators_agroforestry_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.beekeeping_pollinators_agroforestry_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_agitated_swarm_or_allergy')
        self.assertEqual(batches.beekeeping_pollinators_agroforestry_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'vaccine_calendar',"checked":True}
        self.assertEqual(batches.preventive_veterinary_wellbeing_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.preventive_veterinary_wellbeing_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_sick_or_injured_animal')
        self.assertEqual(batches.preventive_veterinary_wellbeing_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'underwater_simulation',"checked":True}
        self.assertEqual(batches.extreme_environment_robots_simulation_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.extreme_environment_robots_simulation_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_no_rescue_or_communications')
        self.assertEqual(batches.extreme_environment_robots_simulation_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'urban_report',"checked":True}
        self.assertEqual(batches.smart_cities_open_data_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.smart_cities_open_data_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_data_could_identify_person')
        self.assertEqual(batches.smart_cities_open_data_plan([item])["level"],"yellow")
    def test_batch_catalog_coverage(self):
        catalog=batches.area_batches_catalog();self.assertEqual(len(catalog["batch_h"]),4);self.assertEqual(len(catalog["functions"]),43)
        report=coverage.coverage_report();self.assertTrue(report["ok"],report);self.assertEqual(report["counts_by_kind"],{"specific_function":117,"plan_template":0})
    def test_batch_bad_duplicate_secret(self):
        item={"item_label":"item exemplo","category":'hive_observation',"checked":True}
        self.assertEqual(batches.beekeeping_pollinators_agroforestry_plan([item,dict(item)],approved=True,responsible_role="responsavel")["decision"],"verify_duplicate_item")
        self.assertEqual(batches.beekeeping_pollinators_agroforestry_plan([dict(item,category="outra")],approved=True,responsible_role="responsavel")["level"],"yellow")
        r=batches.beekeeping_pollinators_agroforestry_plan([dict(item,item_label="password: abc123")]);self.assertEqual(r["decision"],"refused");self.assertNotIn("abc123",str(r))
    def test_batch_nothing_executes(self):
        r=batches.beekeeping_pollinators_agroforestry_plan([{"item_label":"item exemplo","category":'hive_observation',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.preventive_veterinary_wellbeing_plan([{"item_label":"item exemplo","category":'vaccine_calendar',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.extreme_environment_robots_simulation_plan([{"item_label":"item exemplo","category":'underwater_simulation',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.smart_cities_open_data_plan([{"item_label":"item exemplo","category":'urban_report',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
    def test_batch_self_check(self):self.assertTrue(batches.run_all_tests()["ok"])


class BatchITests(unittest.TestCase):
    def test_batch_green_red_gates(self):
        item={"item_label":"item exemplo","category":'volunteer_roster',"checked":True}
        self.assertEqual(batches.faith_community_neutral_logistics_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.faith_community_neutral_logistics_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_room_over_safe_capacity')
        self.assertEqual(batches.faith_community_neutral_logistics_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'route',"checked":True}
        self.assertEqual(batches.bus_van_charter_transport_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.bus_van_charter_transport_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_vehicle_safety_defect')
        self.assertEqual(batches.bus_van_charter_transport_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'sleep_routine',"checked":True}
        self.assertEqual(batches.mental_health_routine_support_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.mental_health_routine_support_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_seek_help_now')
        self.assertEqual(batches.mental_health_routine_support_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'feeding_routine',"checked":True}
        self.assertEqual(batches.animal_shelter_adoption_care_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.animal_shelter_adoption_care_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_unsafe_adoption_home')
        self.assertEqual(batches.animal_shelter_adoption_care_plan([item])["level"],"yellow")
    def test_batch_catalog_coverage(self):
        catalog=batches.area_batches_catalog();self.assertEqual(len(catalog["batch_i"]),4);self.assertEqual(len(catalog["functions"]),43)
        report=coverage.coverage_report();self.assertTrue(report["ok"],report);self.assertEqual(report["counts_by_kind"],{"specific_function":117,"plan_template":0})
    def test_batch_bad_duplicate_secret(self):
        item={"item_label":"item exemplo","category":'volunteer_roster',"checked":True}
        self.assertEqual(batches.faith_community_neutral_logistics_plan([item,dict(item)],approved=True,responsible_role="responsavel")["decision"],"verify_duplicate_item")
        self.assertEqual(batches.faith_community_neutral_logistics_plan([dict(item,category="outra")],approved=True,responsible_role="responsavel")["level"],"yellow")
        r=batches.faith_community_neutral_logistics_plan([dict(item,item_label="password: abc123")]);self.assertEqual(r["decision"],"refused");self.assertNotIn("abc123",str(r))
    def test_batch_nothing_executes(self):
        r=batches.faith_community_neutral_logistics_plan([{"item_label":"item exemplo","category":'volunteer_roster',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.bus_van_charter_transport_plan([{"item_label":"item exemplo","category":'route',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.mental_health_routine_support_plan([{"item_label":"item exemplo","category":'sleep_routine',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.animal_shelter_adoption_care_plan([{"item_label":"item exemplo","category":'feeding_routine',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
    def test_batch_self_check(self):self.assertTrue(batches.run_all_tests()["ok"])


class BatchJTests(unittest.TestCase):
    def test_batch_green_red_gates(self):
        item={"item_label":"item exemplo","category":'balcony_garden',"checked":True}
        self.assertEqual(batches.home_gardening_compost_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.home_gardening_compost_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_pests_or_strong_odour')
        self.assertEqual(batches.home_gardening_compost_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'tank_cleaning',"checked":True}
        self.assertEqual(batches.home_water_tank_leak_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.home_water_tank_leak_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_contaminated_water_or_no_lid')
        self.assertEqual(batches.home_water_tank_leak_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'exam_plan',"checked":True}
        self.assertEqual(batches.exam_language_study_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.exam_language_study_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_official_notice_changed')
        self.assertEqual(batches.exam_language_study_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'inspection_simulation',"checked":True}
        self.assertEqual(batches.civil_drone_inspection_mapping_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.civil_drone_inspection_mapping_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_no_authorization_or_people_below')
        self.assertEqual(batches.civil_drone_inspection_mapping_plan([item])["level"],"yellow")
    def test_batch_catalog_coverage(self):
        catalog=batches.area_batches_catalog();self.assertEqual(len(catalog["batch_j"]),4);self.assertEqual(len(catalog["functions"]),43)
        report=coverage.coverage_report();self.assertTrue(report["ok"],report);self.assertEqual(report["counts_by_kind"],{"specific_function":117,"plan_template":0})
    def test_batch_bad_duplicate_secret(self):
        item={"item_label":"item exemplo","category":'balcony_garden',"checked":True}
        self.assertEqual(batches.home_gardening_compost_plan([item,dict(item)],approved=True,responsible_role="responsavel")["decision"],"verify_duplicate_item")
        self.assertEqual(batches.home_gardening_compost_plan([dict(item,category="outra")],approved=True,responsible_role="responsavel")["level"],"yellow")
        r=batches.home_gardening_compost_plan([dict(item,item_label="password: abc123")]);self.assertEqual(r["decision"],"refused");self.assertNotIn("abc123",str(r))
    def test_batch_nothing_executes(self):
        r=batches.home_gardening_compost_plan([{"item_label":"item exemplo","category":'balcony_garden',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.home_water_tank_leak_plan([{"item_label":"item exemplo","category":'tank_cleaning',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.exam_language_study_plan([{"item_label":"item exemplo","category":'exam_plan',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.civil_drone_inspection_mapping_plan([{"item_label":"item exemplo","category":'inspection_simulation',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
    def test_batch_self_check(self):self.assertTrue(batches.run_all_tests()["ok"])


class BatchKTests(unittest.TestCase):
    def test_batch_green_red_gates(self):
        item={"item_label":"item exemplo","category":'park_upkeep',"checked":True}
        self.assertEqual(batches.city_upkeep_parks_lighting_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.city_upkeep_parks_lighting_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_fallen_wire_or_tree')
        self.assertEqual(batches.city_upkeep_parks_lighting_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'lab_inventory',"checked":True}
        self.assertEqual(batches.university_lab_library_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.university_lab_library_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_leaking_or_unlabelled_reagent')
        self.assertEqual(batches.university_lab_library_plan([item])["level"],"yellow")
        item={"item_label":"item exemplo","category":'family_documents',"checked":True}
        self.assertEqual(batches.bereavement_inventory_family_plan([item],approved=True,responsible_role="responsavel")["level"],"green")
        self.assertEqual(batches.bereavement_inventory_family_plan([dict(item,red_flag=True)],approved=True,responsible_role="responsavel")["decision"],'stop_no_legal_guidance_for_signature')
        self.assertEqual(batches.bereavement_inventory_family_plan([item])["level"],"yellow")
    def test_batch_catalog_coverage(self):
        catalog=batches.area_batches_catalog();self.assertEqual(len(catalog["batch_k"]),3);self.assertEqual(len(catalog["functions"]),43)
        report=coverage.coverage_report();self.assertTrue(report["ok"],report);self.assertEqual(report["counts_by_kind"],{"specific_function":117,"plan_template":0})
    def test_batch_bad_duplicate_secret(self):
        item={"item_label":"item exemplo","category":'park_upkeep',"checked":True}
        self.assertEqual(batches.city_upkeep_parks_lighting_plan([item,dict(item)],approved=True,responsible_role="responsavel")["decision"],"verify_duplicate_item")
        self.assertEqual(batches.city_upkeep_parks_lighting_plan([dict(item,category="outra")],approved=True,responsible_role="responsavel")["level"],"yellow")
        r=batches.city_upkeep_parks_lighting_plan([dict(item,item_label="password: abc123")]);self.assertEqual(r["decision"],"refused");self.assertNotIn("abc123",str(r))
    def test_batch_nothing_executes(self):
        r=batches.city_upkeep_parks_lighting_plan([{"item_label":"item exemplo","category":'park_upkeep',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.university_lab_library_plan([{"item_label":"item exemplo","category":'lab_inventory',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
        r=batches.bereavement_inventory_family_plan([{"item_label":"item exemplo","category":'family_documents',"checked":True}],approved=True,responsible_role="responsavel")
        self.assertFalse(r["executes"] or r["sends"] or r["spends"] or r["deletes"] or r["moves_robot"] or r["tracks_people"] or r["execution_allowed"])
    def test_batch_self_check(self):self.assertTrue(batches.run_all_tests()["ok"])
