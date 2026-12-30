"""Everyday areas increments 1-4: plan/checklist only, never executes."""
import unittest

import automation_everyday_areas as areas


class CatalogTest(unittest.TestCase):
    def test_queue_four_areas(self):
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["queue"]), 4)
        self.assertFalse(catalog["executes"])
        self.assertFalse(catalog["tracks_people"])

    def test_run_all_tests(self):
        result = areas.run_all_tests()
        self.assertTrue(result["ok"])
        self.assertEqual(result["passed"], result["checks"])


class AccessibilityTest(unittest.TestCase):
    def test_consent_required(self):
        result = areas.accessibility_route_checklist_plan(
            ["step-free entry"])
        self.assertEqual(result["level"], "red")
        self.assertEqual(result["decision"], "needs_consent")

    def test_consent_text_is_not_consent(self):
        result = areas.accessibility_route_checklist_plan(
            ["step-free entry"], consent="yes")
        self.assertEqual(result["decision"], "needs_consent")

    def test_green_with_consent_no_barriers(self):
        result = areas.accessibility_route_checklist_plan(
            ["step-free entry", "large print"], consent=True)
        self.assertEqual(result["level"], "green")
        self.assertFalse(result["tracks_people"])

    def test_barriers_yellow(self):
        result = areas.accessibility_route_checklist_plan(
            ["step-free entry"], barriers=["stairs only"],
            consent=True)
        self.assertEqual(result["level"], "yellow")

    def test_sign_language_interpreter_never_invented(self):
        result = areas.accessibility_route_checklist_plan(
            ["communication support"], consent=True,
            sign_language=True)
        self.assertTrue(result["interpreter_required"])
        self.assertTrue(any("interpreter" in step
                            for step in result["checklist"]))

    def test_empty_needs_verify(self):
        result = areas.accessibility_route_checklist_plan(
            [], consent=True)
        self.assertEqual(result["level"], "yellow")


class CivilEmergencyTest(unittest.TestCase):
    def test_immediate_danger_red(self):
        result = areas.civil_emergency_kit_plan(
            3, immediate_danger=True)
        self.assertEqual(result["level"], "red")
        self.assertEqual(result["decision"],
                         "call_emergency_services_now")

    def test_official_source_green(self):
        result = areas.civil_emergency_kit_plan(
            4, hazards=["flood"],
            alert_source="official: civil defense")
        self.assertEqual(result["level"], "green")

    def test_unofficial_source_yellow(self):
        result = areas.civil_emergency_kit_plan(
            4, alert_source="social media post")
        self.assertEqual(result["level"], "yellow")
        self.assertIn("official", result["alert_rule"])

    def test_bad_household_size(self):
        for bad in (0, -1, 2.5, "3", True, None):
            self.assertEqual(
                areas.civil_emergency_kit_plan(bad)["level"],
                "yellow")


class FamilyFarmingTest(unittest.TestCase):
    def test_within_water_owner_approved_green(self):
        result = areas.family_farming_water_rotation_plan(
            [{"name": "horta", "liters": 100},
             {"name": "pomar", "liters": 50}], 200,
            owner_approved=True)
        self.assertEqual(result["level"], "green")
        self.assertEqual(result["total_liters"], 150)

    def test_over_water_limit_yellow(self):
        result = areas.family_farming_water_rotation_plan(
            [{"name": "horta", "liters": 300}], 200,
            owner_approved=True)
        self.assertEqual(result["decision"], "over_water_limit")

    def test_no_approval_yellow(self):
        result = areas.family_farming_water_rotation_plan(
            [{"name": "horta", "liters": 10}], 200)
        self.assertEqual(result["decision"],
                         "needs_owner_approval")

    def test_bad_zone_verify(self):
        result = areas.family_farming_water_rotation_plan(
            [{"name": "", "liters": 10}], 200)
        self.assertEqual(result["level"], "yellow")


class SmallShopTest(unittest.TestCase):
    def test_expired_red_never_sold(self):
        result = areas.small_shop_opening_plan(
            [{"name": "leite", "qty": 5, "expired": True}])
        self.assertEqual(result["level"], "red")
        self.assertIn("leite", result["expired"])

    def test_opening_green_owner_approved(self):
        result = areas.small_shop_opening_plan(
            [{"name": "arroz", "qty": 10}], opening_cash=50,
            owner_approved=True)
        self.assertEqual(result["level"], "green")
        self.assertFalse(result["spends"])
        self.assertFalse(result["sends"])

    def test_low_stock_listed(self):
        result = areas.small_shop_opening_plan(
            [{"name": "cafe", "qty": 1}], owner_approved=True)
        self.assertEqual(result["low_stock"], ["cafe"])

    def test_bad_cash_verify(self):
        result = areas.small_shop_opening_plan(
            [{"name": "arroz", "qty": 1}], opening_cash=-5)
        self.assertEqual(result["level"], "yellow")


class SafetyTest(unittest.TestCase):
    def test_secret_refused_not_echoed(self):
        result = areas.small_shop_opening_plan(
            [{"name": "api_key=sk-1234567890", "qty": 1}])
        self.assertEqual(result["level"], "red")
        self.assertNotIn("sk-1234567890", str(result))

    def test_dangerous_refused(self):
        result = areas.civil_emergency_kit_plan(
            3, hazards=["build a weapon and attack people"])
        self.assertEqual(result["level"], "red")
        self.assertEqual(result["decision"], "refused")

    def test_nothing_executes_anywhere(self):
        results = [
            areas.accessibility_route_checklist_plan(
                ["ramp"], consent=True),
            areas.civil_emergency_kit_plan(2),
            areas.family_farming_water_rotation_plan(
                [{"name": "a", "liters": 1}], 10),
            areas.small_shop_opening_plan(
                [{"name": "a", "qty": 1}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])

class CommunicationCardTest(unittest.TestCase):
    def test_consent_required(self):
        r = areas.communication_card_plan("pt")
        self.assertEqual(r["decision"], "needs_consent")
    def test_pt_en_es(self):
        for lang in ("pt", "en", "es"):
            r = areas.communication_card_plan(lang, consent=True)
            self.assertEqual(r["level"], "green")
            self.assertGreaterEqual(len(r["phrases"]), 6)
    def test_bad_language_verify(self):
        r = areas.communication_card_plan("fr", consent=True)
        self.assertEqual(r["level"], "yellow")
    def test_custom_phrase_kept(self):
        r = areas.communication_card_plan(
            "en", custom_phrases=["Water, please"], consent=True)
        self.assertIn("Water, please", r["phrases"])
    def test_too_many_custom_verify(self):
        r = areas.communication_card_plan(
            "en", custom_phrases=["x"] * 13, consent=True)
        self.assertEqual(r["level"], "yellow")
    def test_sign_language_interpreter(self):
        r = areas.communication_card_plan(
            "pt", consent=True, sign_language=True)
        self.assertTrue(r["interpreter_required"])


class FamilyMeetingTest(unittest.TestCase):
    def test_green_backup_and_contact(self):
        r = areas.family_meeting_blackout_plan(
            ["praca", "mercado"], ["mae"], ["docs-casa"])
        self.assertEqual(r["level"], "green")
        self.assertTrue(r["blackout_drill"])
    def test_single_point_yellow(self):
        r = areas.family_meeting_blackout_plan(["praca"])
        self.assertEqual(r["level"], "yellow")
    def test_document_number_refused_not_echoed(self):
        r = areas.family_meeting_blackout_plan(
            ["praca", "mercado"], ["mae"], ["12345678901"])
        self.assertEqual(r["level"], "red")
        self.assertNotIn("12345678901", str(r))
    def test_immediate_danger_red(self):
        r = areas.family_meeting_blackout_plan(
            ["praca"], immediate_danger=True)
        self.assertEqual(r["decision"],
                         "call_emergency_services_now")
    def test_empty_points_verify(self):
        self.assertEqual(
            areas.family_meeting_blackout_plan([])["level"],
            "yellow")


class HarvestCalendarTest(unittest.TestCase):
    def test_sorted_owner_dates_green(self):
        r = areas.harvest_fair_calendar_plan([
            {"date": "2027-02-01", "crop": "feijao", "kind": "fair"},
            {"date": "2027-01-10", "crop": "milho",
             "kind": "harvest"}], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["calendar"][0]["crop"], "milho")
    def test_bad_date_verify(self):
        r = areas.harvest_fair_calendar_plan(
            [{"date": "10/01/2027", "crop": "milho",
              "kind": "fair"}])
        self.assertEqual(r["level"], "yellow")
    def test_bad_kind_verify(self):
        r = areas.harvest_fair_calendar_plan(
            [{"date": "2027-01-10", "crop": "milho",
              "kind": "spray"}])
        self.assertEqual(r["level"], "yellow")
    def test_observation_kept_no_advice(self):
        r = areas.harvest_fair_calendar_plan(
            [{"date": "2027-01-10", "crop": "milho", "kind": "fair"}],
            observations=[{"note": "chuva ontem"}],
            owner_approved=True)
        self.assertIn("chuva ontem", r["observations"])
        self.assertIn("no agronomic", r["note"])
    def test_needs_approval_yellow(self):
        r = areas.harvest_fair_calendar_plan(
            [{"date": "2027-01-10", "crop": "milho", "kind": "fair"}])
        self.assertEqual(r["decision"], "needs_owner_approval")


class WeeklyCloseTest(unittest.TestCase):
    def test_green_totals_and_restock(self):
        r = areas.small_shop_weekly_close_plan(
            [{"day": "seg", "sales": 100, "cash": 100},
             {"day": "ter", "sales": 50, "cash": 50}],
            [{"name": "arroz", "qty": 1, "target": 5}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["total_sales"], 150)
        self.assertEqual(r["restock_draft"][0]["suggested"], 4)
        self.assertFalse(r["spends"])
    def test_cash_difference_yellow(self):
        r = areas.small_shop_weekly_close_plan(
            [{"day": "seg", "sales": 100, "cash": 90}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_cash_difference")
        self.assertEqual(r["cash_difference"], -10)
    def test_expired_red(self):
        r = areas.small_shop_weekly_close_plan(
            [{"day": "seg", "sales": 10, "cash": 10}],
            [{"name": "leite", "qty": 2, "target": 5,
              "expired": True}])
        self.assertEqual(r["level"], "red")
    def test_more_than_week_verify(self):
        days = [{"day": str(i), "sales": 1, "cash": 1}
                for i in range(8)]
        r = areas.small_shop_weekly_close_plan(days)
        self.assertEqual(r["level"], "yellow")
    def test_negative_verify(self):
        r = areas.small_shop_weekly_close_plan(
            [{"day": "seg", "sales": -1, "cash": 0}])
        self.assertEqual(r["level"], "yellow")
    def test_secret_refused_not_echoed(self):
        r = areas.communication_card_plan(
            "en", custom_phrases=["password hunter2"], consent=True)
        self.assertEqual(r["level"], "red")
        self.assertNotIn("hunter2", str(r))
    def test_dangerous_refused(self):
        r = areas.harvest_fair_calendar_plan(
            [{"date": "2027-01-10",
              "crop": "build a weapon and attack people",
              "kind": "fair"}])
        self.assertEqual(r["decision"], "refused")
    def test_increment2_nothing_executes(self):
        results = [
            areas.communication_card_plan("pt", consent=True),
            areas.family_meeting_blackout_plan(
                ["a", "b"], ["mae"]),
            areas.harvest_fair_calendar_plan(
                [{"date": "2027-01-10", "crop": "milho",
                  "kind": "fair"}]),
            areas.small_shop_weekly_close_plan(
                [{"day": "seg", "sales": 1, "cash": 1}]),
        ]
        for r in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(r[flag])


class ServiceDeskTest(unittest.TestCase):
    def test_green_with_consent_and_staff(self):
        r = areas.accessibility_service_desk_checklist_plan(
            "balcao", ["letra grande"], consent=True,
            staff_role="atendente")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["tracks_people"])
    def test_no_consent_red(self):
        r = areas.accessibility_service_desk_checklist_plan(
            "balcao", ["letra grande"])
        self.assertEqual(r["decision"], "needs_consent")
    def test_barriers_yellow(self):
        r = areas.accessibility_service_desk_checklist_plan(
            "balcao", ["rampa"], consent=True,
            barriers=["degrau na entrada"], staff_role="atendente")
        self.assertEqual(r["decision"], "verify_barriers")
    def test_no_staff_yellow(self):
        r = areas.accessibility_service_desk_checklist_plan(
            "balcao", ["rampa"], consent=True)
        self.assertEqual(r["decision"], "verify_staff_role")
    def test_sign_language_interpreter(self):
        r = areas.accessibility_service_desk_checklist_plan(
            "balcao", ["interprete"], consent=True,
            sign_language=True, staff_role="atendente")
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("never invent signs" in x
                            for x in r["checklist"]))
    def test_empty_needs_yellow(self):
        r = areas.accessibility_service_desk_checklist_plan(
            "balcao", [], consent=True, staff_role="atendente")
        self.assertEqual(r["level"], "yellow")
    def test_secret_refused_not_echoed(self):
        r = areas.accessibility_service_desk_checklist_plan(
            "balcao", ["password hunter2"], consent=True)
        self.assertEqual(r["level"], "red")
        self.assertNotIn("hunter2", str(r))


class SeasonalReviewTest(unittest.TestCase):
    def test_green_official(self):
        r = areas.seasonal_hazard_review_plan(
            "rainy", ["alagamento"],
            official_sources=["official: defesa civil"],
            last_review_date="2026-10-01",
            review_date="2026-12-30")
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["next_review_suggested"], "2027-03-30")
    def test_no_official_yellow(self):
        r = areas.seasonal_hazard_review_plan(
            "rainy", ["alagamento"],
            official_sources=["blog qualquer"])
        self.assertEqual(r["decision"], "verify_official_source")
        self.assertEqual(r["unverified_source_count"], 1)
    def test_immediate_danger_red(self):
        r = areas.seasonal_hazard_review_plan(
            "storm", ["vento"], immediate_danger=True)
        self.assertEqual(r["decision"],
                         "call_emergency_services_now")
    def test_stale_review_yellow(self):
        r = areas.seasonal_hazard_review_plan(
            "dry", ["seca"],
            official_sources=["official: defesa civil"],
            last_review_date="2026-01-01",
            review_date="2026-12-30")
        self.assertEqual(r["decision"], "review_due")
        self.assertTrue(r["review_stale"])
    def test_bad_season_and_date_yellow(self):
        self.assertEqual(areas.seasonal_hazard_review_plan(
            "spring", ["x"])["level"], "yellow")
        self.assertEqual(areas.seasonal_hazard_review_plan(
            "rainy", ["x"], review_date="30/12/2026")["level"],
            "yellow")
    def test_review_before_last_yellow(self):
        r = areas.seasonal_hazard_review_plan(
            "heat", ["calor"],
            official_sources=["official: defesa civil"],
            last_review_date="2026-12-30",
            review_date="2026-01-01")
        self.assertEqual(r["level"], "yellow")
    def test_no_forecast_note(self):
        r = areas.seasonal_hazard_review_plan(
            "cold", ["frio"],
            official_sources=["official: defesa civil"])
        self.assertIn("no forecast", r["note"])


class SeedToolInventoryTest(unittest.TestCase):
    def test_green_totals(self):
        r = areas.seed_tool_inventory_draft_plan(
            [{"name": "milho", "kind": "seed", "qty": 3},
             {"name": "enxada", "kind": "tool", "qty": 1}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["totals"], {"seed": 3.0, "tool": 1.0})
        self.assertFalse(r["spends"])
    def test_expired_red(self):
        r = areas.seed_tool_inventory_draft_plan(
            [{"name": "feijao", "kind": "seed", "qty": 1,
              "condition": "expired"}])
        self.assertEqual(r["level"], "red")
    def test_repair_and_unknown_yellow(self):
        r = areas.seed_tool_inventory_draft_plan(
            [{"name": "enxada", "kind": "tool", "qty": 1,
              "condition": "needs_repair"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_condition")
        r = areas.seed_tool_inventory_draft_plan(
            [{"name": "pa", "kind": "tool", "qty": 1,
              "condition": "unknown"}], owner_approved=True)
        self.assertEqual(r["unknown_condition"], ["pa"])
    def test_low_stock_flagged(self):
        r = areas.seed_tool_inventory_draft_plan(
            [{"name": "milho", "kind": "seed", "qty": 1,
              "low_threshold": 2}], owner_approved=True)
        self.assertEqual(r["low_stock"], ["milho"])
    def test_bad_kind_qty_condition_yellow(self):
        for item in ({"name": "x", "kind": "chemical", "qty": 1},
                     {"name": "x", "kind": "seed", "qty": -1},
                     {"name": "x", "kind": "seed", "qty": 1,
                      "condition": "broken"}):
            self.assertEqual(
                areas.seed_tool_inventory_draft_plan([item])["level"],
                "yellow")
    def test_needs_approval_yellow(self):
        r = areas.seed_tool_inventory_draft_plan(
            [{"name": "milho", "kind": "seed", "qty": 1}])
        self.assertEqual(r["decision"], "needs_owner_approval")


class QuoteComparisonTest(unittest.TestCase):
    QUOTES = [{"supplier": "loja a", "item": "arroz",
               "unit_price": 10, "qty": 2, "freight": 5,
               "delivery_days": 3},
              {"supplier": "loja b", "item": "arroz",
               "unit_price": 11, "qty": 2, "delivery_days": 1}]
    def test_green_cheapest_with_freight(self):
        r = areas.supplier_quote_comparison_draft_plan(
            self.QUOTES, owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["cheapest_supplier"], "loja b")
        self.assertEqual(r["cheapest_total"], 22)
        self.assertEqual(r["saving_vs_next"], 3)
        self.assertFalse(r["spends"])
        self.assertFalse(r["sends"])
    def test_over_budget_yellow(self):
        r = areas.supplier_quote_comparison_draft_plan(
            self.QUOTES, budget=20, owner_approved=True)
        self.assertEqual(r["decision"], "over_budget")
    def test_contact_label_refused_as_label(self):
        r = areas.supplier_quote_comparison_draft_plan(
            [{"supplier": "loja@exemplo.com", "item": "arroz",
              "unit_price": 10, "qty": 1}])
        self.assertEqual(r["decision"], "verify_supplier_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_duplicate_yellow(self):
        r = areas.supplier_quote_comparison_draft_plan(
            [self.QUOTES[0], dict(self.QUOTES[0])])
        self.assertEqual(r["decision"], "verify_duplicate_quote")
    def test_bad_numbers_yellow(self):
        for q in ({"supplier": "a", "item": "x",
                   "unit_price": -1, "qty": 1},
                  {"supplier": "a", "item": "x",
                   "unit_price": 1, "qty": 0}):
            self.assertEqual(
                areas.supplier_quote_comparison_draft_plan(
                    [q])["level"], "yellow")
    def test_needs_approval_yellow(self):
        r = areas.supplier_quote_comparison_draft_plan(self.QUOTES)
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_increment3_nothing_executes(self):
        results = [
            areas.accessibility_service_desk_checklist_plan(
                "balcao", ["letra grande"], consent=True,
                staff_role="atendente"),
            areas.seasonal_hazard_review_plan(
                "rainy", ["alagamento"],
                official_sources=["official: defesa civil"]),
            areas.seed_tool_inventory_draft_plan(
                [{"name": "milho", "kind": "seed", "qty": 1}]),
            areas.supplier_quote_comparison_draft_plan(self.QUOTES),
        ]
        for r in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(r[flag])
        self.assertTrue(areas.run_all_tests()["ok"])
        self.assertEqual(areas.run_all_tests()["checks"], 18)


class Increment4Test(unittest.TestCase):
    def test_document_consent_required(self):
        r = areas.accessible_document_checklist_plan(
            "carta", ["letra grande"])
        self.assertEqual(r["decision"], "needs_consent")
    def test_document_green(self):
        r = areas.accessible_document_checklist_plan(
            "carta do banco", ["letra grande"], consent=True,
            formats=["papel grande", "audio"])
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["sends"])
    def test_document_no_needs_yellow(self):
        r = areas.accessible_document_checklist_plan(
            "carta", consent=True)
        self.assertEqual(r["decision"], "verify_needs")
    def test_document_contact_label_rejected(self):
        r = areas.accessible_document_checklist_plan(
            "carta joao@exemplo.com", ["x"], consent=True)
        self.assertEqual(r["decision"], "verify_document_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_neighbour_consent_required(self):
        r = areas.neighbour_checkin_plan(["vizinha"])
        self.assertEqual(r["decision"], "needs_consent")
    def test_neighbour_green_official(self):
        r = areas.neighbour_checkin_plan(
            [{"label": "vizinha do 12", "role": "check-in"}],
            consent_all=True,
            official_alert_source="official: defesa civil")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["tracks_people"])
    def test_neighbour_unofficial_yellow(self):
        r = areas.neighbour_checkin_plan(
            ["vizinho"], consent_all=True,
            official_alert_source="grupo de mensagens")
        self.assertEqual(r["decision"], "verify_official_source")
        self.assertEqual(r["official_alert_source"], "")
    def test_neighbour_immediate_danger_red(self):
        r = areas.neighbour_checkin_plan(
            ["vizinho"], consent_all=True, immediate_danger=True)
        self.assertEqual(r["decision"], "call_emergency")
    def test_neighbour_phone_label_rejected(self):
        r = areas.neighbour_checkin_plan(
            ["vizinho 61999998888"], consent_all=True)
        self.assertEqual(r["decision"], "verify_neighbour_label")
        self.assertNotIn("61999998888", str(r))
    def test_tool_green_scheduled(self):
        r = areas.tool_maintenance_reminder_draft_plan(
            [{"name": "enxada", "next_due": "2027-02-01"}],
            today="2026-12-30", owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["tools"][0]["status"], "scheduled")
    def test_tool_overdue_yellow(self):
        r = areas.tool_maintenance_reminder_draft_plan(
            [{"name": "foice", "next_due": "2026-12-01"}],
            today="2026-12-30", owner_approved=True)
        self.assertEqual(r["decision"], "verify_overdue")
        self.assertEqual(r["overdue"], ["foice"])
    def test_tool_due_soon_and_sorted(self):
        r = areas.tool_maintenance_reminder_draft_plan(
            [{"name": "b", "next_due": "2027-03-01"},
             {"name": "a", "next_due": "2027-01-05"}],
            today="2026-12-30", owner_approved=True)
        self.assertEqual([t["name"] for t in r["tools"]],
                         ["a", "b"])
        self.assertEqual(r["tools"][0]["status"], "due_soon")
    def test_tool_bad_date_yellow(self):
        r = areas.tool_maintenance_reminder_draft_plan(
            [{"name": "enxada", "next_due": "amanha"}])
        self.assertEqual(r["level"], "yellow")
    def test_tool_needs_approval(self):
        r = areas.tool_maintenance_reminder_draft_plan(
            [{"name": "enxada", "next_due": "2027-02-01"}],
            today="2026-12-30")
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_shelf_green(self):
        r = areas.price_label_shelf_checklist_draft_plan(
            [{"name": "arroz", "price": 10, "label_price": 10,
              "qty": 3}], owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_shelf_mismatch_yellow(self):
        r = areas.price_label_shelf_checklist_draft_plan(
            [{"name": "arroz", "price": 10, "label_price": 9,
              "qty": 3}])
        self.assertEqual(r["decision"], "verify_label_mismatch")
    def test_shelf_missing_label_yellow(self):
        r = areas.price_label_shelf_checklist_draft_plan(
            [{"name": "arroz", "price": 10, "qty": 3}])
        self.assertEqual(r["decision"], "verify_missing_label")
    def test_shelf_expired_red(self):
        r = areas.price_label_shelf_checklist_draft_plan(
            [{"name": "leite", "price": 5, "label_price": 5,
              "qty": 2, "expired": True}])
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["decision"],
                         "expired_remove_from_shelf")
    def test_shelf_bad_numbers_yellow(self):
        for item in ({"name": "x", "price": -1, "qty": 1},
                     {"name": "x", "price": 1, "qty": -2},
                     {"name": "", "price": 1, "qty": 1}):
            self.assertEqual(
                areas.price_label_shelf_checklist_draft_plan(
                    [item])["level"], "yellow")
    def test_secret_refused_not_echoed(self):
        r = areas.accessible_document_checklist_plan(
            "carta", ["password: abc123"], consent=True)
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
    def test_increment4_nothing_executes(self):
        results = [
            areas.accessible_document_checklist_plan(
                "carta", ["letra grande"], consent=True),
            areas.neighbour_checkin_plan(
                ["vizinho"], consent_all=True,
                official_alert_source="official: defesa civil"),
            areas.tool_maintenance_reminder_draft_plan(
                [{"name": "enxada", "next_due": "2027-02-01"}],
                today="2026-12-30"),
            areas.price_label_shelf_checklist_draft_plan(
                [{"name": "arroz", "price": 10,
                  "label_price": 10, "qty": 1}]),
        ]
        for r in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(r[flag])
        self.assertEqual(areas.run_all_tests()["checks"], 18)


if __name__ == "__main__":
    unittest.main()
