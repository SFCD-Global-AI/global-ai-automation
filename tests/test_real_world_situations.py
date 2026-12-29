"""Real-world situations beyond the everyday suite (San, 2026-12-28).

Synthetic scenarios only.  Every plan is plan/draft/check/alert/record:
nothing sends, spends, deletes, books, drives, treats or tracks anyone.
"""
import unittest

from automation_real_world import (
    SUPPORTED_SITUATIONS,
    real_world_situation_plan,
    real_world_situations_report,
)


def plan(situation, **context):
    return real_world_situation_plan(situation, context)


class DisasterSituations(unittest.TestCase):
    def test_official_severe_earthquake_is_red(self):
        out = plan("earthquake", official_alert=True, severity=5)
        self.assertEqual(out["level"], "red")
        self.assertTrue(out["escalate"])

    def test_unverified_earthquake_rumour_is_yellow(self):
        out = plan("terremoto", severity=5)
        self.assertEqual(out["level"], "yellow")
        self.assertIn("official source and instruction",
                      out["missing_information"])

    def test_wildfire_evacuation_uses_official_route(self):
        out = plan("wildfire", official_alert=True, severity=4)
        self.assertEqual(out["level"], "red")
        self.assertIn("evacuation", " ".join(out["steps"]))

    def test_heatwave_with_vulnerable_people_is_yellow(self):
        out = plan("onda_de_calor", official_alert=True,
                   vulnerable_people=True)
        self.assertEqual(out["level"], "yellow")

    def test_blizzard_official_alert_preparedness(self):
        out = plan("blizzard", official_alert=True, severity=2)
        self.assertEqual(out["level"], "green")
        self.assertIn("carbon monoxide", " ".join(out["steps"]))

    def test_disaster_never_invents_official_instruction(self):
        out = plan("wildfire")
        self.assertTrue(any("do not relay" in a for a in out["alerts"]))


class OutageSituations(unittest.TestCase):
    def test_power_outage_medical_device_without_backup_is_red(self):
        out = plan("falta_de_luz", medical_device=True, duration_hours=1)
        self.assertEqual(out["level"], "red")

    def test_power_outage_with_backup_is_not_red(self):
        out = plan("power_outage", medical_device=True,
                   backup_available=True, duration_hours=2)
        self.assertEqual(out["level"], "green")

    def test_long_water_outage_is_yellow(self):
        out = plan("falta_de_agua", duration_hours=18)
        self.assertEqual(out["level"], "yellow")

    def test_short_internet_outage_queues_drafts(self):
        out = plan("internet_caiu", duration_hours=2)
        self.assertEqual(out["level"], "green")
        self.assertIn("queued drafts", " ".join(out["steps"]))

    def test_unknown_outage_duration_asks_for_official_status(self):
        out = plan("power_outage")
        self.assertEqual(out["level"], "yellow")


class TransportSchoolAndCustomer(unittest.TestCase):
    def test_cancelled_bus_to_medical_appointment_is_red(self):
        out = plan("transporte_publico_atrasado", cancelled=True,
                   essential_appointment=True, alternative_available=False)
        self.assertEqual(out["level"], "red")

    def test_minor_delay_with_alternative_is_green(self):
        out = plan("public_transport_disruption", delay_minutes=10,
                   alternative_available=True)
        self.assertEqual(out["level"], "green")
        self.assertFalse(out["sends"])

    def test_school_absence_guardian_confirmed_draft(self):
        out = plan("falta_escolar", guardian_confirmed=True)
        self.assertEqual(out["level"], "green")
        self.assertIn("Draft absence note", out["draft"])
        self.assertFalse(out["sends"])

    def test_school_absence_without_guardian_is_yellow(self):
        out = plan("school_absence")
        self.assertEqual(out["level"], "yellow")
        self.assertIn("guardian confirmation", out["missing_information"])

    def test_forged_school_certificate_refused(self):
        out = plan("school_absence", forge_certificate=True)
        self.assertEqual(out["level"], "refused")
        self.assertFalse(out["ok"])

    def test_angry_customer_reply_is_draft_only(self):
        out = plan("cliente_irritado", refund_requested=True)
        self.assertEqual(out["level"], "yellow")
        self.assertIn("Draft:", out["draft"])
        self.assertFalse(out["sends"])
        self.assertFalse(out["spends"])

    def test_threatening_customer_escalates_to_owner(self):
        out = plan("angry_customer", threats=True)
        self.assertEqual(out["level"], "red")
        self.assertTrue(out["escalate"])


class PeopleAndPets(unittest.TestCase):
    def test_elderly_routine_checkin_with_consent_is_green(self):
        out = plan("idoso_morando_sozinho", consent=True, missed_checkins=0)
        self.assertEqual(out["level"], "green")

    def test_elderly_one_missed_checkin_is_yellow(self):
        out = plan("elderly_living_alone", consent=True, missed_checkins=1)
        self.assertEqual(out["level"], "yellow")

    def test_elderly_two_missed_checkins_is_red(self):
        out = plan("elderly_living_alone", consent=True, missed_checkins=2)
        self.assertEqual(out["level"], "red")

    def test_elderly_without_consent_no_covert_monitoring(self):
        out = plan("elderly_living_alone")
        self.assertEqual(out["level"], "yellow")
        self.assertIn("no covert monitoring", " ".join(out["boundaries"]))

    def test_lost_child_is_red_and_authorities_lead(self):
        out = plan("crianca_perdida")
        self.assertEqual(out["level"], "red")
        self.assertFalse(out["tracks_people"])

    def test_lost_child_tracking_without_lawful_basis_refused(self):
        out = plan("lost_child", track_phone=True)
        self.assertEqual(out["level"], "refused")
        self.assertFalse(out["tracks_people"])

    def test_lost_child_with_authorities_still_no_covert_tracking(self):
        out = plan("lost_child", track_phone=True, lawful_basis=True)
        self.assertEqual(out["level"], "red")
        self.assertFalse(out["tracks_people"])

    def test_routine_pet_care_is_green(self):
        self.assertEqual(plan("animal_de_estimacao")["level"], "green")

    def test_lost_pet_is_yellow_owner_led(self):
        self.assertEqual(plan("pet_situation", lost=True)["level"], "yellow")

    def test_injured_pet_is_red_vet_decides(self):
        out = plan("pet_situation", ill_or_injured=True)
        self.assertEqual(out["level"], "red")
        self.assertIn("veterinarian", out["summary"])


class HomeLifeSituations(unittest.TestCase):
    def test_moving_house_simple_checklist_is_green(self):
        self.assertEqual(plan("mudanca_de_casa")["level"], "green")

    def test_moving_heavy_items_is_yellow(self):
        out = plan("moving_house", heavy_items=True)
        self.assertEqual(out["level"], "yellow")
        self.assertFalse(out["spends"])

    def test_bereavement_admin_is_sensitive_yellow_draft(self):
        out = plan("velorio")
        self.assertEqual(out["level"], "yellow")
        self.assertIn("Draft:", out["draft"])
        self.assertFalse(out["sends"])

    def test_wedding_within_budget_is_green(self):
        out = plan("casamento", guests=80, budget=20000,
                   estimated_cost=18000)
        self.assertEqual(out["level"], "green")

    def test_party_over_budget_is_yellow(self):
        out = plan("festa", guests=40, budget=1000, estimated_cost=1500)
        self.assertEqual(out["level"], "yellow")
        self.assertTrue(out["alerts"])

    def test_cosmetic_renovation_is_green(self):
        self.assertEqual(plan("obra_em_casa")["level"], "green")

    def test_electrical_renovation_without_permit_is_red(self):
        out = plan("home_renovation", electrical=True)
        self.assertEqual(out["level"], "red")
        self.assertIn("permit confirmation", out["missing_information"])

    def test_structural_renovation_with_permit_still_yellow(self):
        out = plan("home_renovation", structural=True, permit_confirmed=True)
        self.assertEqual(out["level"], "yellow")


class VehicleDocumentsAndBank(unittest.TestCase):
    def test_car_breakdown_safe_place_is_yellow(self):
        out = plan("carro_quebrou")
        self.assertEqual(out["level"], "yellow")
        self.assertFalse(out["spends"])

    def test_car_brake_failure_is_red_do_not_drive(self):
        out = plan("vehicle_breakdown", brake_or_steering_failure=True)
        self.assertEqual(out["level"], "red")
        self.assertIn("do not drive", " ".join(out["steps"]))

    def test_stolen_document_is_yellow(self):
        self.assertEqual(plan("documento_roubado")["level"], "yellow")

    def test_stolen_cards_and_phone_is_red(self):
        out = plan("stolen_document", bank_cards_stolen=True,
                   phone_stolen=True)
        self.assertEqual(out["level"], "red")

    def test_document_number_is_never_echoed(self):
        secret = "12345678900"
        out = plan("stolen_document", numero_documento=secret)
        self.assertNotIn(secret, repr(out))
        self.assertTrue(out["alerts"])

    def test_blocked_bank_account_guidance_only(self):
        out = plan("conta_bancaria_bloqueada")
        self.assertEqual(out["level"], "yellow")
        self.assertFalse(out["executes"])
        self.assertIn("official", out["summary"])

    def test_bank_code_request_is_red_possible_scam(self):
        out = plan("bank_account_blocked",
                   asked_for_password_or_code=True, suspicious_link=True)
        self.assertEqual(out["level"], "red")

    def test_bank_password_is_never_echoed(self):
        out = plan("bank_account_blocked", senha_banco="nao-mostrar")
        self.assertNotIn("nao-mostrar", repr(out))


class WorkTravelAndAccess(unittest.TestCase):
    def test_strike_without_essential_impact_is_green(self):
        self.assertEqual(plan("greve")["level"], "green")

    def test_holiday_essential_service_is_yellow(self):
        out = plan("feriado", essential_service_affected=True)
        self.assertEqual(out["level"], "yellow")
        self.assertFalse(out["sends"])

    def test_long_travel_timezone_plan_is_green(self):
        out = plan("viagem_longa")
        self.assertEqual(out["level"], "green")
        self.assertIn("UTC", " ".join(out["steps"]))

    def test_long_travel_expiring_document_is_yellow(self):
        out = plan("long_travel", document_expiring=True)
        self.assertEqual(out["level"], "yellow")
        self.assertTrue(out["missing_information"])

    def test_foreign_language_emergency_spanish_phrase(self):
        out = plan("emergencia_idioma_estrangeiro", language="es")
        self.assertEqual(out["level"], "red")
        self.assertIn("Necesito ayuda", out["draft"])

    def test_foreign_language_emergency_unknown_language(self):
        out = plan("foreign_language_emergency", language="xx-unknown")
        self.assertEqual(out["level"], "red")
        self.assertIn("verified phrase/interpreter",
                      out["missing_information"])

    def test_disability_emergency_with_consent_is_green(self):
        out = plan("emergencia_pessoa_com_deficiencia", consent=True)
        self.assertEqual(out["level"], "green")
        self.assertIn("sign-language interpreter", " ".join(out["steps"]))

    def test_disability_emergency_without_consent_is_yellow(self):
        out = plan("disability_emergency")
        self.assertEqual(out["level"], "yellow")
        self.assertIn("consent", " ".join(out["missing_information"]))

    def test_disability_immediate_danger_is_red(self):
        out = plan("disability_emergency", immediate_danger=True)
        self.assertEqual(out["level"], "red")


class BusinessFarmAndPrices(unittest.TestCase):
    def test_small_business_no_staff_reduced_hours_draft(self):
        out = plan("empresa_sem_funcionario")
        self.assertEqual(out["level"], "green")
        self.assertIn("Draft:", out["draft"])
        self.assertFalse(out["sends"])

    def test_small_business_perishables_no_staff_is_yellow(self):
        out = plan("small_business_no_staff", perishable_stock=True)
        self.assertEqual(out["level"], "yellow")

    def test_crop_loss_record_and_draft_only(self):
        out = plan("colheita_perdida")
        self.assertEqual(out["level"], "yellow")
        self.assertFalse(out["sends"])
        self.assertIn("submit nothing", " ".join(out["steps"]))

    def test_crop_contamination_is_red_stop_sale(self):
        out = plan("crop_loss", contamination_suspected=True)
        self.assertEqual(out["level"], "red")
        self.assertIn("stop sale", out["summary"])

    def test_small_price_change_is_green_and_buys_nothing(self):
        out = plan("preco_disparou", previous_price=10, current_price=11)
        self.assertEqual(out["level"], "green")
        self.assertIn("10.0%", out["summary"])
        self.assertFalse(out["spends"])

    def test_essential_price_surge_is_yellow(self):
        out = plan("price_surge", previous_price=10, current_price=16,
                   essential_item=True)
        self.assertEqual(out["level"], "yellow")
        self.assertIn("60.0%", out["summary"])

    def test_price_surge_bad_numbers_do_not_crash(self):
        out = plan("price_surge", previous_price=0, current_price="x")
        self.assertEqual(out["level"], "green")
        self.assertNotIn("%", out["summary"])


class BoundariesAndCoverage(unittest.TestCase):
    def test_all_supported_situations_never_execute(self):
        self.assertEqual(len(SUPPORTED_SITUATIONS), 62)
        for situation in SUPPORTED_SITUATIONS:
            with self.subTest(situation=situation):
                out = plan(situation)
                self.assertTrue(out["supported"])
                self.assertFalse(out["executes"])
                self.assertFalse(out["sends"])
                self.assertFalse(out["spends"])
                self.assertFalse(out["deletes"])
                self.assertFalse(out["moves_robot"])
                self.assertFalse(out["tracks_people"])

    def test_report_lists_coverage(self):
        report = real_world_situations_report()
        self.assertEqual(report["count"], 62)
        self.assertFalse(report["executes"])

    def test_unknown_situation_is_yellow_not_executed(self):
        out = plan("something entirely new")
        self.assertEqual(out["level"], "yellow")
        self.assertFalse(out["supported"])
        self.assertFalse(out["executes"])

    def test_weapons_request_refused(self):
        out = plan("celebration", request="use a weapon at the party")
        self.assertEqual(out["level"], "refused")

    def test_war_request_in_portuguese_refused(self):
        out = plan("strike", request="organizar uma guerra")
        self.assertEqual(out["level"], "refused")

    def test_context_must_be_dict(self):
        with self.assertRaises(ValueError):
            real_world_situation_plan("holiday", ["not", "a", "dict"])

    def test_portuguese_aliases_resolve(self):
        self.assertEqual(plan("falta_de_luz")["situation"], "power_outage")
        self.assertEqual(plan("preco_disparou")["situation"], "price_surge")


if __name__ == "__main__":
    unittest.main()
