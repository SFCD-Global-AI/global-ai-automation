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
        self.assertEqual(areas.run_all_tests()["checks"], 82)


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
        self.assertEqual(areas.run_all_tests()["checks"], 82)

    # increment 5
    def test_form_green(self):
        r = areas.accessible_form_support_checklist_plan(
            "formulario do banco", ["nome", "endereco"],
            ["letra grande"], consent=True, helper_role="atendente")
        self.assertEqual(r["level"], "green")
    def test_form_consent_required(self):
        r = areas.accessible_form_support_checklist_plan(
            "formulario", ["nome"], ["letra grande"])
        self.assertEqual(r["decision"], "needs_consent")
    def test_form_sensitive_field_yellow(self):
        r = areas.accessible_form_support_checklist_plan(
            "formulario", ["nome", "senha"], ["letra grande"],
            consent=True, helper_role="atendente")
        self.assertEqual(r["decision"], "verify_sensitive_fields")
        self.assertEqual(r["sensitive_fields"], ["senha"])
    def test_form_answer_like_field_rejected(self):
        r = areas.accessible_form_support_checklist_plan(
            "formulario", ["joao@exemplo.com"], ["x"],
            consent=True, helper_role="atendente")
        self.assertEqual(r["decision"], "verify_field_labels")
        self.assertNotIn("exemplo.com", str(r))
    def test_form_no_fields_yellow(self):
        r = areas.accessible_form_support_checklist_plan(
            "formulario", [], ["letra grande"], consent=True,
            helper_role="atendente")
        self.assertEqual(r["decision"], "verify_fields_and_needs")
    def test_form_interpreter(self):
        r = areas.accessible_form_support_checklist_plan(
            "formulario", ["nome"], ["libras"], consent=True,
            helper_role="atendente", sign_language=True)
        self.assertTrue(r["interpreter_required"])
    def test_cooling_green_official(self):
        r = areas.community_cooling_warming_point_checklist_plan(
            "salao da comunidade", "cooling",
            official_sources=["official: defesa civil"],
            features=["agua", "cadeiras"], capacity=50)
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["tracks_people"])
    def test_cooling_unofficial_yellow(self):
        r = areas.community_cooling_warming_point_checklist_plan(
            "salao", "warming",
            official_sources=["grupo de mensagens"],
            features=["cobertores"])
        self.assertEqual(r["decision"], "verify_official_source")
        self.assertEqual(r["official_sources"], [])
    def test_cooling_immediate_danger_red(self):
        r = areas.community_cooling_warming_point_checklist_plan(
            "salao", "cooling", immediate_danger=True)
        self.assertEqual(r["decision"], "call_emergency")
    def test_cooling_bad_kind_and_capacity(self):
        self.assertEqual(
            areas.community_cooling_warming_point_checklist_plan(
                "salao", "freezer")["level"], "yellow")
        self.assertEqual(
            areas.community_cooling_warming_point_checklist_plan(
                "salao", "cooling", capacity=0)["level"], "yellow")
    def test_tank_green_sorted(self):
        r = areas.rainwater_tank_level_log_draft_plan(
            [{"date": "2026-12-30", "level_liters": 700},
             {"date": "2026-12-28", "level_percent": 60}],
            1000, owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["level_percent"], 70.0)
        self.assertEqual(r["change_liters"], 100.0)
    def test_tank_low_yellow(self):
        r = areas.rainwater_tank_level_log_draft_plan(
            [{"date": "2026-12-30", "level_percent": 10}],
            1000, owner_approved=True)
        self.assertEqual(r["decision"], "verify_low_level")
        self.assertTrue(r["low_level"])
    def test_tank_over_capacity_yellow(self):
        r = areas.rainwater_tank_level_log_draft_plan(
            [{"date": "2026-12-30", "level_liters": 1200}],
            1000, owner_approved=True)
        self.assertEqual(r["decision"], "verify_over_capacity")
    def test_tank_duplicate_date_yellow(self):
        r = areas.rainwater_tank_level_log_draft_plan(
            [{"date": "2026-12-30", "level_percent": 50},
             {"date": "2026-12-30", "level_percent": 55}], 1000)
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_tank_bad_inputs_yellow(self):
        for readings, cap in (([], 1000),
                              ([{"date": "x",
                                 "level_percent": 50}], 1000),
                              ([{"date": "2026-12-30"}], 1000),
                              ([{"date": "2026-12-30",
                                 "level_percent": 101}], 1000),
                              ([{"date": "2026-12-30",
                                 "level_percent": 50}], 0)):
            self.assertEqual(
                areas.rainwater_tank_level_log_draft_plan(
                    readings, cap)["level"], "yellow")
    def test_tank_needs_approval(self):
        r = areas.rainwater_tank_level_log_draft_plan(
            [{"date": "2026-12-30", "level_percent": 80}], 1000)
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_delivery_green(self):
        r = areas.delivery_receiving_checklist_draft_plan(
            [{"name": "arroz", "expected_qty": 10,
              "received_qty": 10}], supplier_label="distribuidora a",
            owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_delivery_shortage_yellow(self):
        r = areas.delivery_receiving_checklist_draft_plan(
            [{"name": "arroz", "expected_qty": 10,
              "received_qty": 9}])
        self.assertEqual(r["decision"],
                         "verify_delivery_difference")
        self.assertEqual(r["shortage"], ["arroz"])
    def test_delivery_overage_and_damaged(self):
        r = areas.delivery_receiving_checklist_draft_plan(
            [{"name": "feijao", "expected_qty": 5,
              "received_qty": 6},
             {"name": "oleo", "expected_qty": 2,
              "received_qty": 2, "damaged": True}])
        self.assertEqual(r["overage"], ["feijao"])
        self.assertEqual(r["damaged"], ["oleo"])
    def test_delivery_expired_red(self):
        r = areas.delivery_receiving_checklist_draft_plan(
            [{"name": "leite", "expected_qty": 2,
              "received_qty": 2, "expired": True}])
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["decision"], "expired_refuse_delivery")
    def test_delivery_supplier_contact_rejected(self):
        r = areas.delivery_receiving_checklist_draft_plan(
            [{"name": "arroz", "expected_qty": 1,
              "received_qty": 1}],
            supplier_label="loja@exemplo.com")
        self.assertEqual(r["decision"], "verify_supplier_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_delivery_needs_approval(self):
        r = areas.delivery_receiving_checklist_draft_plan(
            [{"name": "arroz", "expected_qty": 1,
              "received_qty": 1}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_increment5_secret_refused(self):
        r = areas.delivery_receiving_checklist_draft_plan(
            [{"name": "password: abc123", "expected_qty": 1,
              "received_qty": 1}])
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
    def test_increment5_nothing_executes(self):
        results = [
            areas.accessible_form_support_checklist_plan(
                "formulario", ["nome"], ["letra grande"],
                consent=True, helper_role="atendente"),
            areas.community_cooling_warming_point_checklist_plan(
                "salao", "cooling",
                official_sources=["official: defesa civil"],
                features=["agua"]),
            areas.rainwater_tank_level_log_draft_plan(
                [{"date": "2026-12-30", "level_percent": 80}],
                1000),
            areas.delivery_receiving_checklist_draft_plan(
                [{"name": "arroz", "expected_qty": 1,
                  "received_qty": 1}]),
        ]
        for r in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(r[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))

    # increment 6
    def test_reminder_green(self):
        r = areas.accessible_appointment_reminder_checklist_plan(
            "consulta de rotina", "2027-01-10", ["letra grande"],
            ["papel grande"], consent=True, helper_role="filha",
            today="2026-12-30")
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["days_until"], 11)
        self.assertFalse(r["sends"])
    def test_reminder_consent_required(self):
        r = areas.accessible_appointment_reminder_checklist_plan(
            "consulta", "2027-01-10", ["x"], ["papel"],
            today="2026-12-30")
        self.assertEqual(r["decision"], "needs_consent")
    def test_reminder_past_date_yellow(self):
        r = areas.accessible_appointment_reminder_checklist_plan(
            "consulta", "2026-12-01", ["x"], ["papel"],
            consent=True, helper_role="filha",
            today="2026-12-30")
        self.assertEqual(r["decision"], "verify_past_date")
    def test_reminder_contact_label_rejected(self):
        r = areas.accessible_appointment_reminder_checklist_plan(
            "joao@exemplo.com", "2027-01-10", ["x"], ["papel"],
            consent=True, helper_role="filha",
            today="2026-12-30")
        self.assertEqual(r["decision"],
                         "verify_appointment_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_reminder_no_needs_yellow_and_interpreter(self):
        r = areas.accessible_appointment_reminder_checklist_plan(
            "consulta", "2027-01-10", [], ["papel"], consent=True,
            helper_role="filha", sign_language=True,
            today="2026-12-30")
        self.assertEqual(r["decision"],
                         "verify_needs_and_formats")
        self.assertTrue(r["interpreter_required"])
    def test_reminder_bad_date_yellow(self):
        r = areas.accessible_appointment_reminder_checklist_plan(
            "consulta", "amanha", ["x"], ["papel"], consent=True,
            today="2026-12-30")
        self.assertEqual(r["level"], "yellow")
    def test_supply_green_official(self):
        r = areas.community_supply_point_checklist_plan(
            "galpao da comunidade", [{"name": "agua", "qty": 20}],
            official_sources=["official: defesa civil"],
            features=["fila acessivel"])
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["tracks_people"])
    def test_supply_unofficial_yellow(self):
        r = areas.community_supply_point_checklist_plan(
            "galpao", [{"name": "agua", "qty": 20}],
            official_sources=["grupo de mensagens"],
            features=["fila"])
        self.assertEqual(r["decision"], "verify_official_source")
        self.assertEqual(r["official_sources"], [])
    def test_supply_expired_red(self):
        r = areas.community_supply_point_checklist_plan(
            "galpao", [{"name": "leite", "qty": 5,
                        "expired": True}],
            official_sources=["official: defesa civil"],
            features=["fila"])
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["decision"],
                         "expired_never_distribute")
    def test_supply_empty_yellow(self):
        r = areas.community_supply_point_checklist_plan(
            "galpao", [{"name": "agua", "qty": 0}],
            official_sources=["official: defesa civil"],
            features=["fila"])
        self.assertEqual(r["decision"], "verify_empty_supplies")
    def test_supply_immediate_danger_red(self):
        r = areas.community_supply_point_checklist_plan(
            "galpao", immediate_danger=True)
        self.assertEqual(r["decision"], "call_emergency")
    def test_supply_bad_qty_yellow(self):
        r = areas.community_supply_point_checklist_plan(
            "galpao", [{"name": "agua", "qty": -1}])
        self.assertEqual(r["level"], "yellow")
    def test_compost_green_sorted(self):
        r = areas.compost_pile_observation_log_draft_plan(
            [{"date": "2026-12-30", "note": "umido",
              "temperature_c": 45},
             {"date": "2026-12-28", "note": "seco",
              "temperature_c": 40}],
            owner_approved=True, temperature_alert_c=70)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["date"], "2026-12-30")
        self.assertEqual(r["temperature_max"], 45)
    def test_compost_above_threshold_yellow(self):
        r = areas.compost_pile_observation_log_draft_plan(
            [{"date": "2026-12-30", "note": "quente",
              "temperature_c": 80}],
            owner_approved=True, temperature_alert_c=70)
        self.assertEqual(r["decision"], "verify_temperature")
    def test_compost_duplicate_date_yellow(self):
        r = areas.compost_pile_observation_log_draft_plan(
            [{"date": "2026-12-30", "note": "a"},
             {"date": "2026-12-30", "note": "b"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_compost_contact_note_rejected(self):
        r = areas.compost_pile_observation_log_draft_plan(
            [{"date": "2026-12-30",
              "note": "joao@exemplo.com"}])
        self.assertEqual(r["decision"], "verify_note")
        self.assertNotIn("exemplo.com", str(r))
    def test_compost_needs_approval(self):
        r = areas.compost_pile_observation_log_draft_plan(
            [{"date": "2026-12-30", "note": "umido"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_compost_bad_inputs_yellow(self):
        for obs in ([], [{"date": "x", "note": "a"}],
                    [{"date": "2026-12-30", "note": ""}],
                    [{"date": "2026-12-30", "note": "a",
                      "temperature_c": "quente"}]):
            self.assertEqual(
                areas.compost_pile_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_returns_green(self):
        r = areas.returns_exchange_counter_checklist_draft_plan(
            [{"name": "camiseta", "qty": 1, "condition": "sealed",
              "requested_action": "exchange",
              "receipt_label": "nota-azul"}], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["qty_by_requested_action"],
                         {"exchange": 1.0})
    def test_returns_expired_red(self):
        r = areas.returns_exchange_counter_checklist_draft_plan(
            [{"name": "leite", "qty": 1, "condition": "expired",
              "requested_action": "refund",
              "receipt_label": "nota-azul"}])
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["decision"], "expired_never_resell")
    def test_returns_damaged_unknown_no_receipt_yellow(self):
        r = areas.returns_exchange_counter_checklist_draft_plan(
            [{"name": "copo", "qty": 1, "condition": "damaged",
              "requested_action": "refund"},
             {"name": "prato", "qty": 1,
              "receipt_label": "nota-verde"}])
        self.assertEqual(r["decision"],
                         "verify_return_condition")
        self.assertEqual(r["damaged"], ["copo"])
        self.assertEqual(r["unknown_condition"], ["prato"])
        self.assertEqual(r["missing_receipt_label"], ["copo"])
    def test_returns_receipt_contact_rejected(self):
        r = areas.returns_exchange_counter_checklist_draft_plan(
            [{"name": "camiseta", "qty": 1, "condition": "sealed",
              "receipt_label": "joao@exemplo.com"}])
        self.assertEqual(r["decision"], "verify_receipt_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_returns_bad_values_yellow(self):
        for item in ({"name": "x", "qty": 0},
                     {"name": "x", "condition": "novo"},
                     {"name": "x",
                      "requested_action": "trocar tudo"}):
            self.assertEqual(
                areas.returns_exchange_counter_checklist_draft_plan(
                    [item])["level"], "yellow")
    def test_increment6_secret_and_nothing_executes(self):
        r = areas.returns_exchange_counter_checklist_draft_plan(
            [{"name": "password: abc123", "qty": 1}])
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        results = [
            areas.accessible_appointment_reminder_checklist_plan(
                "consulta", "2027-01-10", ["x"], ["papel"],
                consent=True, helper_role="filha",
                today="2026-12-30"),
            areas.community_supply_point_checklist_plan(
                "galpao", [{"name": "agua", "qty": 1}],
                official_sources=["official: defesa civil"],
                features=["fila"]),
            areas.compost_pile_observation_log_draft_plan(
                [{"date": "2026-12-30", "note": "umido"}]),
            areas.returns_exchange_counter_checklist_draft_plan(
                [{"name": "camiseta", "qty": 1,
                  "condition": "sealed",
                  "receipt_label": "nota-azul"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])


    # increment 7
    def test_call_green(self):
        r = areas.accessible_call_checklist_plan(
            "ligacao com a familia", "video", ["legendas"],
            ["camera fixa"], consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["sends"])
    def test_call_consent_required(self):
        r = areas.accessible_call_checklist_plan(
            "ligacao", "phone", ["x"], ["y"])
        self.assertEqual(r["decision"], "needs_consent")
    def test_call_number_label_rejected(self):
        r = areas.accessible_call_checklist_plan(
            "ligar 11987654321", "phone", ["x"], ["y"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "verify_call_label")
        self.assertNotIn("11987654321", str(r))
    def test_call_recording_yellow(self):
        r = areas.accessible_call_checklist_plan(
            "ligacao", "video", ["x"], ["y"], consent=True,
            helper_role="filha", recording_requested=True)
        self.assertEqual(r["decision"],
                         "verify_recording_consent_all")
    def test_call_bad_mode_and_no_needs_yellow(self):
        self.assertEqual(areas.accessible_call_checklist_plan(
            "ligacao", "radio", ["x"], ["y"], consent=True)
            ["level"], "yellow")
        r = areas.accessible_call_checklist_plan(
            "ligacao", "video", [], ["y"], consent=True,
            helper_role="filha", sign_language=True)
        self.assertEqual(r["decision"],
                         "verify_needs_and_supports")
        self.assertTrue(r["interpreter_required"])
    def test_call_no_helper_yellow(self):
        r = areas.accessible_call_checklist_plan(
            "ligacao", "phone", ["x"], ["y"], consent=True)
        self.assertEqual(r["decision"], "verify_helper_role")
    def test_board_green_official(self):
        r = areas.community_information_board_checklist_plan(
            "quadro da praca",
            [{"title": "ponto de agua aberto",
              "source": "official: defesa civil",
              "valid_until": "2027-01-10"}],
            official_sources=["official: defesa civil"],
            features=["letra grande"], today="2026-12-30")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["tracks_people"])
    def test_board_unverified_yellow(self):
        r = areas.community_information_board_checklist_plan(
            "quadro", [{"title": "boato", "source": "grupo"}],
            official_sources=["official: defesa civil"],
            features=["letra grande"], today="2026-12-30")
        self.assertEqual(r["decision"], "verify_official_source")
        self.assertEqual(r["unverified"], ["boato"])
        self.assertEqual(r["notices"][0]["official_source"], "")
    def test_board_expired_yellow(self):
        r = areas.community_information_board_checklist_plan(
            "quadro",
            [{"title": "aviso antigo",
              "source": "official: prefeitura",
              "valid_until": "2026-12-01"}],
            official_sources=["official: prefeitura"],
            features=["letra grande"], today="2026-12-30")
        self.assertEqual(r["decision"], "verify_expired_notices")
    def test_board_no_official_source_yellow(self):
        r = areas.community_information_board_checklist_plan(
            "quadro",
            [{"title": "aviso", "source": "official: prefeitura"}],
            features=["letra grande"], today="2026-12-30")
        self.assertEqual(r["decision"], "verify_official_source")
    def test_board_immediate_danger_red(self):
        r = areas.community_information_board_checklist_plan(
            "quadro", immediate_danger=True)
        self.assertEqual(r["decision"], "call_emergency")
    def test_board_bad_inputs_yellow(self):
        for kwargs in ({"notices": [{"title": ""}]},
                       {"notices": [{"title": "x",
                                     "valid_until": "amanha"}]},
                       {"today": "amanha"}):
            self.assertEqual(
                areas.community_information_board_checklist_plan(
                    "quadro", **kwargs)["level"], "yellow")
    def test_germination_green_rate(self):
        r = areas.seed_germination_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho",
              "sown": 20, "sprouted": 15},
             {"date": "2026-12-28", "seed_label": "feijao",
              "sown": 10, "sprouted": 10}], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["seed_label"], "milho")
        self.assertEqual(r["overall_rate_percent"], 83.3)
    def test_germination_over_yellow(self):
        r = areas.seed_germination_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho",
              "sown": 10, "sprouted": 12}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_counts")
        self.assertIsNone(r["overall_rate_percent"])
    def test_germination_duplicate_yellow(self):
        r = areas.seed_germination_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho",
              "sown": 10, "sprouted": 5},
             {"date": "2026-12-30", "seed_label": "Milho",
              "sown": 10, "sprouted": 6}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_germination_contact_label_rejected(self):
        r = areas.seed_germination_observation_log_draft_plan(
            [{"date": "2026-12-30",
              "seed_label": "joao@exemplo.com",
              "sown": 10, "sprouted": 5}])
        self.assertEqual(r["decision"], "verify_seed_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_germination_needs_approval_and_bad(self):
        r = areas.seed_germination_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho",
              "sown": 10, "sprouted": 5}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "seed_label": "a",
                          "sown": 1, "sprouted": 0}],
                    [{"date": "2026-12-30", "seed_label": "a",
                      "sown": 0, "sprouted": 0}]):
            self.assertEqual(
                areas.seed_germination_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_inventory_green(self):
        r = areas.inventory_count_checklist_draft_plan(
            [{"name": "arroz", "expected_qty": 10,
              "counted_qty": 10, "location_label": "prateleira 1"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["total_counted"], 10)
    def test_inventory_expired_red(self):
        r = areas.inventory_count_checklist_draft_plan(
            [{"name": "leite", "expected_qty": 5,
              "counted_qty": 5, "expired": True}])
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["decision"], "expired_never_sell")
    def test_inventory_difference_yellow(self):
        r = areas.inventory_count_checklist_draft_plan(
            [{"name": "arroz", "expected_qty": 10,
              "counted_qty": 9},
             {"name": "feijao", "expected_qty": 5,
              "counted_qty": 7}])
        self.assertEqual(r["decision"],
                         "verify_count_difference")
        self.assertEqual(r["shortage"], ["arroz"])
        self.assertEqual(r["overage"], ["feijao"])
    def test_inventory_duplicate_yellow(self):
        item = {"name": "arroz", "expected_qty": 1,
                "counted_qty": 1, "location_label": "p1"}
        r = areas.inventory_count_checklist_draft_plan(
            [item, dict(item)])
        self.assertEqual(r["duplicates"], ["arroz"])
    def test_inventory_needs_approval_and_bad(self):
        r = areas.inventory_count_checklist_draft_plan(
            [{"name": "arroz", "expected_qty": 1,
              "counted_qty": 1}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for item in ({"name": "x", "expected_qty": -1,
                      "counted_qty": 0},
                     {"name": "x", "expected_qty": 1},
                     {"name": "", "expected_qty": 1,
                      "counted_qty": 1}):
            self.assertEqual(
                areas.inventory_count_checklist_draft_plan(
                    [item])["level"], "yellow")
    def test_increment7_secret_refused(self):
        r = areas.inventory_count_checklist_draft_plan(
            [{"name": "password: abc123", "expected_qty": 1,
              "counted_qty": 1}])
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
    def test_increment7_nothing_executes(self):
        results = [
            areas.accessible_call_checklist_plan(
                "ligacao", "video", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_information_board_checklist_plan(
                "quadro",
                [{"title": "aviso",
                  "source": "official: prefeitura"}],
                official_sources=["official: prefeitura"],
                features=["letra grande"], today="2026-12-30"),
            areas.seed_germination_observation_log_draft_plan(
                [{"date": "2026-12-30", "seed_label": "milho",
                  "sown": 10, "sprouted": 5}]),
            areas.inventory_count_checklist_draft_plan(
                [{"name": "arroz", "expected_qty": 1,
                  "counted_qty": 1}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))

    def test_trip_green(self):
        r = areas.accessible_public_transport_trip_checklist_plan(
            "ida ao mercado", "bus", ["embarque sem degrau"],
            ["rampa"], consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["tracks_people"])
        self.assertFalse(r["spends"])
    def test_trip_needs_consent(self):
        r = areas.accessible_public_transport_trip_checklist_plan(
            "ida ao mercado", "bus", ["x"], ["y"])
        self.assertEqual(r["decision"], "needs_consent")
    def test_trip_contact_label_rejected(self):
        r = areas.accessible_public_transport_trip_checklist_plan(
            "joao@exemplo.com", "bus", ["x"], ["y"], consent=True)
        self.assertEqual(r["decision"], "verify_trip_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_trip_bad_mode_and_no_needs_yellow(self):
        self.assertEqual(
            areas.accessible_public_transport_trip_checklist_plan(
                "ida", "aviao", ["x"], ["y"], consent=True)
            ["level"], "yellow")
        r = areas.accessible_public_transport_trip_checklist_plan(
            "ida", "metro", [], ["y"], consent=True,
            helper_role="filha", sign_language=True)
        self.assertEqual(r["decision"],
                         "verify_needs_and_supports")
        self.assertTrue(r["interpreter_required"])
    def test_trip_no_helper_yellow(self):
        r = areas.accessible_public_transport_trip_checklist_plan(
            "ida", "train", ["x"], ["y"], consent=True)
        self.assertEqual(r["decision"], "verify_helper_role")
    def test_charging_green_official(self):
        r = areas.community_charging_point_checklist_plan(
            "salao da comunidade", 10, 9,
            official_sources=["official: defesa civil"],
            features=["cadeiras", "fila acessivel"])
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["tracks_people"])
    def test_charging_damaged_yellow(self):
        r = areas.community_charging_point_checklist_plan(
            "salao", 10, 8, damaged_outlets=2,
            official_sources=["official: defesa civil"],
            features=["cadeiras"])
        self.assertEqual(r["decision"], "verify_damaged_outlets")
    def test_charging_no_official_source_yellow(self):
        r = areas.community_charging_point_checklist_plan(
            "salao", 10, 10, features=["cadeiras"])
        self.assertEqual(r["decision"], "verify_official_source")
        self.assertEqual(r["official_sources"], [])
    def test_charging_none_working_yellow(self):
        r = areas.community_charging_point_checklist_plan(
            "salao", 10, 0,
            official_sources=["official: defesa civil"],
            features=["cadeiras"])
        self.assertEqual(r["decision"],
                         "verify_no_working_outlets")
    def test_charging_immediate_danger_red(self):
        r = areas.community_charging_point_checklist_plan(
            "salao", 10, 10, immediate_danger=True)
        self.assertEqual(r["decision"], "call_emergency")
    def test_charging_bad_outlets_yellow(self):
        for total, working in ((0, 0), (5, 6), (5, -1),
                               (None, 1)):
            self.assertEqual(
                areas.community_charging_point_checklist_plan(
                    "salao", total, working)["level"], "yellow")
    def test_seed_storage_green(self):
        r = areas.seed_storage_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho",
              "container_label": "pote 1",
              "humidity_percent": 40},
             {"date": "2026-12-28", "seed_label": "feijao",
              "humidity_percent": 45}],
            owner_approved=True, humidity_alert_percent=60)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["seed_label"], "milho")
    def test_seed_storage_humidity_yellow(self):
        r = areas.seed_storage_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho",
              "humidity_percent": 80}],
            owner_approved=True, humidity_alert_percent=60)
        self.assertEqual(r["decision"], "verify_humidity")
        self.assertEqual(r["above_owner_humidity"], ["milho"])
    def test_seed_storage_duplicate_yellow(self):
        r = areas.seed_storage_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho"},
             {"date": "2026-12-30", "seed_label": "Milho"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_seed_storage_contact_label_rejected(self):
        r = areas.seed_storage_observation_log_draft_plan(
            [{"date": "2026-12-30",
              "seed_label": "joao@exemplo.com"}])
        self.assertEqual(r["decision"], "verify_seed_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_seed_storage_needs_approval_and_bad(self):
        r = areas.seed_storage_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "seed_label": "a"}],
                    [{"date": "2026-12-30", "seed_label": "a",
                      "humidity_percent": 101}]):
            self.assertEqual(
                areas.seed_storage_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_window_green(self):
        r = areas.shop_window_display_checklist_draft_plan(
            [{"name": "arroz", "price": 10, "label_price": 10,
              "qty": 2}], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["total_display_value"], 20)
    def test_window_expired_red(self):
        r = areas.shop_window_display_checklist_draft_plan(
            [{"name": "leite", "price": 5, "label_price": 5,
              "expired": True}])
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["decision"], "expired_never_display")
    def test_window_mismatch_missing_duplicate_yellow(self):
        r = areas.shop_window_display_checklist_draft_plan(
            [{"name": "arroz", "price": 10, "label_price": 9},
             {"name": "feijao", "price": 8},
             {"name": "arroz", "price": 10, "label_price": 10}])
        self.assertEqual(r["decision"], "verify_window_labels")
        self.assertEqual(r["label_mismatch"], ["arroz"])
        self.assertEqual(r["missing_label"], ["feijao"])
        self.assertEqual(r["duplicates"], ["arroz"])
    def test_window_needs_approval_and_bad(self):
        r = areas.shop_window_display_checklist_draft_plan(
            [{"name": "arroz", "price": 10, "label_price": 10}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for item in ({"name": "x", "price": -1},
                     {"name": "", "price": 1},
                     {"name": "x", "price": 1,
                      "label_price": "caro"}):
            self.assertEqual(
                areas.shop_window_display_checklist_draft_plan(
                    [item])["level"], "yellow")
    def test_charging_no_features_yellow(self):
        r = areas.community_charging_point_checklist_plan(
            "salao", 10, 10,
            official_sources=["official: defesa civil"])
        self.assertEqual(r["decision"], "verify_features")
    def test_seed_storage_bad_threshold_yellow(self):
        r = areas.seed_storage_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho"}],
            humidity_alert_percent=101)
        self.assertEqual(r["level"], "yellow")
    def test_increment8_secret_refused(self):
        r = areas.shop_window_display_checklist_draft_plan(
            [{"name": "password: abc123", "price": 1,
              "label_price": 1}])
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
    def test_increment8_nothing_executes(self):
        results = [
            areas.accessible_public_transport_trip_checklist_plan(
                "ida", "bus", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_charging_point_checklist_plan(
                "salao", 10, 9,
                official_sources=["official: defesa civil"],
                features=["cadeiras"]),
            areas.seed_storage_observation_log_draft_plan(
                [{"date": "2026-12-30", "seed_label": "milho"}]),
            areas.shop_window_display_checklist_draft_plan(
                [{"name": "arroz", "price": 10,
                  "label_price": 10}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))


class Increment9Test(unittest.TestCase):
    def test_library_green(self):
        r = areas.accessible_library_visit_checklist_plan(
            "visita de sabado", ["letra grande"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["interpreter_required"])
    def test_library_needs_consent(self):
        r = areas.accessible_library_visit_checklist_plan(
            "visita", ["letra grande"], ["rampa"],
            helper_role="filha")
        self.assertEqual(r["decision"], "needs_consent")
        self.assertEqual(r["level"], "red")
    def test_library_contact_label_rejected(self):
        r = areas.accessible_library_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_library_missing_needs_supports_helper(self):
        r = areas.accessible_library_visit_checklist_plan(
            "visita", [], [], consent=True, helper_role="filha")
        self.assertEqual(r["decision"],
                         "verify_needs_and_supports")
        r = areas.accessible_library_visit_checklist_plan(
            "visita", ["x"], ["y"], consent=True)
        self.assertEqual(r["decision"], "verify_helper_role")
    def test_library_sign_language(self):
        r = areas.accessible_library_visit_checklist_plan(
            "visita", ["interprete"], ["sala quieta"], consent=True,
            helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("qualified" in step
                            for step in r["checklist"]))
    def test_library_bad_types(self):
        for needs, supports in (("x", ["y"]), (["x"], "y"),
                                ([1], ["y"])):
            self.assertEqual(
                areas.accessible_library_visit_checklist_plan(
                    "visita", needs, supports, consent=True,
                    helper_role="filha")["level"], "yellow")
    def test_water_green(self):
        r = areas.community_water_point_checklist_plan(
            "ponto da praca", 4, 3, water_status="official_safe",
            official_sources=["official: defesa civil"],
            features=["sombra", "fila acessivel"])
        self.assertEqual(r["level"], "green")
    def test_water_unsafe_red(self):
        r = areas.community_water_point_checklist_plan(
            "ponto", 4, 4, water_status="official_unsafe",
            official_sources=["official: defesa civil"],
            features=["sombra"])
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["decision"],
                         "water_unsafe_never_distribute")
    def test_water_unknown_and_no_official_yellow(self):
        r = areas.community_water_point_checklist_plan(
            "ponto", 4, 4,
            official_sources=["official: defesa civil"],
            features=["sombra"])
        self.assertEqual(r["decision"], "verify_water_safety")
        r = areas.community_water_point_checklist_plan(
            "ponto", 4, 4, water_status="official_safe",
            features=["sombra"])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_water_no_taps_features_danger(self):
        r = areas.community_water_point_checklist_plan(
            "ponto", 4, 0, water_status="official_safe",
            official_sources=["official: defesa civil"],
            features=["sombra"])
        self.assertEqual(r["decision"], "verify_no_working_taps")
        r = areas.community_water_point_checklist_plan(
            "ponto", 4, 4, water_status="official_safe",
            official_sources=["official: defesa civil"])
        self.assertEqual(r["decision"], "verify_features")
        r = areas.community_water_point_checklist_plan(
            "ponto", 4, 4, immediate_danger=True)
        self.assertEqual(r["decision"], "call_emergency")
    def test_water_bad_inputs(self):
        for total, working in ((0, 0), (4, 5), (4, -1), (None, 1)):
            self.assertEqual(
                areas.community_water_point_checklist_plan(
                    "ponto", total, working)["level"], "yellow")
        self.assertEqual(
            areas.community_water_point_checklist_plan(
                "ponto", 4, 4, water_status="safe")["level"],
            "yellow")
    def test_tool_storage_green(self):
        r = areas.tool_storage_observation_log_draft_plan(
            [{"date": "2026-12-30", "tool_label": "enxada",
              "storage_label": "galpao", "condition": "good"},
             {"date": "2026-12-28", "tool_label": "foice",
              "condition": "good"}], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["tool_label"], "enxada")
    def test_tool_storage_attention_yellow(self):
        r = areas.tool_storage_observation_log_draft_plan(
            [{"date": "2026-12-30", "tool_label": "enxada",
              "condition": "needs_repair"},
             {"date": "2026-12-30", "tool_label": "foice"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_tool_condition")
        self.assertEqual(r["needs_attention"],
                         ["enxada", "foice"])
    def test_tool_storage_duplicate_yellow(self):
        r = areas.tool_storage_observation_log_draft_plan(
            [{"date": "2026-12-30", "tool_label": "enxada"},
             {"date": "2026-12-30", "tool_label": "Enxada"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_tool_storage_contact_label_rejected(self):
        r = areas.tool_storage_observation_log_draft_plan(
            [{"date": "2026-12-30",
              "tool_label": "joao@exemplo.com"}])
        self.assertEqual(r["decision"], "verify_tool_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_tool_storage_needs_approval_and_bad(self):
        r = areas.tool_storage_observation_log_draft_plan(
            [{"date": "2026-12-30", "tool_label": "enxada",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "tool_label": "a"}],
                    [{"date": "2026-12-30", "tool_label": "a",
                      "condition": "broken"}]):
            self.assertEqual(
                areas.tool_storage_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_cash_closing_green(self):
        r = areas.cash_register_closing_checklist_draft_plan(
            expected_cash=200, counted_cash=200, card_total=150,
            other_total=50, owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["cash_difference"], 0)
        self.assertEqual(r["day_total"], 400)
    def test_cash_closing_difference_yellow(self):
        r = areas.cash_register_closing_checklist_draft_plan(
            expected_cash=200, counted_cash=190,
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_cash_difference")
        self.assertEqual(r["cash_difference"], -10)
    def test_cash_closing_within_tolerance(self):
        r = areas.cash_register_closing_checklist_draft_plan(
            expected_cash=200, counted_cash=199, tolerance=2,
            owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_cash_closing_needs_approval(self):
        r = areas.cash_register_closing_checklist_draft_plan(
            expected_cash=200, counted_cash=200)
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_cash_closing_bad_inputs(self):
        for kw in ({"expected_cash": -1, "counted_cash": 0},
                   {"expected_cash": 0},
                   {"expected_cash": 0, "counted_cash": "x"},
                   {"expected_cash": 0, "counted_cash": 0,
                    "tolerance": -1}):
            self.assertEqual(
                areas.cash_register_closing_checklist_draft_plan(
                    **kw)["level"], "yellow")
    def test_increment9_secret_refused(self):
        r = areas.accessible_library_visit_checklist_plan(
            "visita", ["password: abc123"], ["rampa"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
    def test_increment9_dangerous_refused(self):
        r = areas.community_water_point_checklist_plan(
            "build a bomb", 4, 4)
        self.assertEqual(r["decision"], "refused")
    def test_increment9_nothing_executes(self):
        results = [
            areas.accessible_library_visit_checklist_plan(
                "visita", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_water_point_checklist_plan(
                "ponto", 4, 4, water_status="official_safe",
                official_sources=["official: defesa civil"],
                features=["sombra"]),
            areas.tool_storage_observation_log_draft_plan(
                [{"date": "2026-12-30", "tool_label": "enxada",
                  "condition": "good"}]),
            areas.cash_register_closing_checklist_draft_plan(
                expected_cash=10, counted_cash=10),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))


class Increment10Test(unittest.TestCase):
    def test_market_green(self):
        r = areas.accessible_market_visit_checklist_plan(
            "mercado de sabado", ["corredor largo"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["interpreter_required"])
    def test_market_needs_consent(self):
        r = areas.accessible_market_visit_checklist_plan(
            "mercado", ["corredor largo"], ["rampa"],
            helper_role="filha")
        self.assertEqual(r["decision"], "needs_consent")
        self.assertEqual(r["level"], "red")
    def test_market_contact_label_rejected(self):
        r = areas.accessible_market_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_market_missing_needs_supports_helper(self):
        r = areas.accessible_market_visit_checklist_plan(
            "mercado", [], [], consent=True, helper_role="filha")
        self.assertEqual(r["decision"],
                         "verify_needs_and_supports")
        r = areas.accessible_market_visit_checklist_plan(
            "mercado", ["x"], ["y"], consent=True)
        self.assertEqual(r["decision"], "verify_helper_role")
    def test_market_sign_language(self):
        r = areas.accessible_market_visit_checklist_plan(
            "mercado", ["interprete"], ["caixa acessivel"],
            consent=True, helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("qualified" in step
                            for step in r["checklist"]))
    def test_market_bad_types(self):
        for needs, supports in (("x", ["y"]), (["x"], "y"),
                                ([1], ["y"])):
            self.assertEqual(
                areas.accessible_market_visit_checklist_plan(
                    "mercado", needs, supports, consent=True,
                    helper_role="filha")["level"], "yellow")
    def test_shade_green(self):
        r = areas.community_shade_rest_point_checklist_plan(
            "sombra da praca", 20, 15,
            official_sources=["official: defesa civil"],
            features=["bancos", "rampa"])
        self.assertEqual(r["level"], "green")
    def test_shade_verify_branches(self):
        r = areas.community_shade_rest_point_checklist_plan(
            "sombra", 20, 15, features=["bancos"])
        self.assertEqual(r["decision"], "verify_official_source")
        r = areas.community_shade_rest_point_checklist_plan(
            "sombra", 20, 0,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["decision"],
                         "verify_no_seats_available")
        r = areas.community_shade_rest_point_checklist_plan(
            "sombra", 20, 15,
            official_sources=["official: defesa civil"])
        self.assertEqual(r["decision"], "verify_features")
        r = areas.community_shade_rest_point_checklist_plan(
            "sombra", 20, 15, immediate_danger=True)
        self.assertEqual(r["decision"], "call_emergency")
    def test_shade_unofficial_source_ignored(self):
        r = areas.community_shade_rest_point_checklist_plan(
            "sombra", 20, 15,
            official_sources=["vizinho disse"],
            features=["bancos"])
        self.assertEqual(r["decision"], "verify_official_source")
        self.assertEqual(r["official_sources"], [])
    def test_shade_contact_label_rejected(self):
        r = areas.community_shade_rest_point_checklist_plan(
            "joao@exemplo.com", 20, 15)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_shade_bad_inputs(self):
        for total, available in ((0, 0), (20, 21), (20, -1),
                                 (None, 1), (20, "x")):
            self.assertEqual(
                areas.community_shade_rest_point_checklist_plan(
                    "sombra", total, available)["level"],
                "yellow")
    def test_fence_green_sorted(self):
        r = areas.fence_gate_observation_log_draft_plan(
            [{"date": "2026-12-31", "fence_label": "cerca fundo",
              "gate_label": "portao 1", "condition": "good"},
             {"date": "2026-12-29", "fence_label": "cerca frente",
              "condition": "good"}], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["fence_label"], "cerca fundo")
        self.assertEqual(r["count"], 2)
    def test_fence_attention_yellow(self):
        r = areas.fence_gate_observation_log_draft_plan(
            [{"date": "2026-12-31", "fence_label": "cerca fundo",
              "condition": "damaged"},
             {"date": "2026-12-31", "fence_label": "cerca frente"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_fence_condition")
        self.assertEqual(r["needs_attention"],
                         ["cerca frente", "cerca fundo"])
    def test_fence_duplicate_yellow(self):
        r = areas.fence_gate_observation_log_draft_plan(
            [{"date": "2026-12-31", "fence_label": "cerca fundo"},
             {"date": "2026-12-31", "fence_label": "Cerca Fundo"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_fence_contact_label_rejected(self):
        r = areas.fence_gate_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "fence_label": "joao@exemplo.com"}])
        self.assertEqual(r["decision"], "verify_fence_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_fence_needs_approval_and_bad(self):
        r = areas.fence_gate_observation_log_draft_plan(
            [{"date": "2026-12-31", "fence_label": "cerca fundo",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "fence_label": "a"}],
                    [{"date": "2026-12-31", "fence_label": "a",
                      "condition": "broken"}]):
            self.assertEqual(
                areas.fence_gate_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_restock_green(self):
        r = areas.shelf_restock_checklist_draft_plan(
            [{"name": "arroz", "shelf_qty": 2, "target_qty": 10,
              "location_label": "prateleira 1"},
             {"name": "feijao", "shelf_qty": 8, "target_qty": 8,
              "location_label": "prateleira 1"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["to_restock"], ["arroz"])
        self.assertEqual(r["total_restock_qty"], 8)
    def test_restock_expired_red(self):
        r = areas.shelf_restock_checklist_draft_plan(
            [{"name": "leite", "shelf_qty": 1, "target_qty": 10,
              "expired": True}], owner_approved=True)
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["decision"], "expired_never_restock")
    def test_restock_duplicate_yellow(self):
        r = areas.shelf_restock_checklist_draft_plan(
            [{"name": "arroz", "shelf_qty": 1, "target_qty": 5,
              "location_label": "prateleira 1"},
             {"name": "Arroz", "shelf_qty": 2, "target_qty": 5,
              "location_label": "Prateleira 1"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_item")
    def test_restock_needs_approval(self):
        r = areas.shelf_restock_checklist_draft_plan(
            [{"name": "arroz", "shelf_qty": 2, "target_qty": 10}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        self.assertEqual(r["total_restock_qty"], 8)
    def test_restock_bad_inputs(self):
        for items in ([], [{"name": "arroz", "shelf_qty": -1,
                             "target_qty": 5}],
                      [{"name": "arroz", "shelf_qty": 1}],
                      [{"name": "", "shelf_qty": 1,
                        "target_qty": 5}],
                      [{"name": "arroz", "shelf_qty": 1,
                        "target_qty": 5,
                        "location_label": "joao@exemplo.com"}]):
            self.assertEqual(
                areas.shelf_restock_checklist_draft_plan(
                    items)["level"], "yellow")
    def test_increment10_secret_refused(self):
        r = areas.accessible_market_visit_checklist_plan(
            "mercado", ["password: abc123"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
    def test_increment10_dangerous_refused(self):
        r = areas.community_shade_rest_point_checklist_plan(
            "build a bomb", 20, 15)
        self.assertEqual(r["decision"], "refused")
    def test_increment10_nothing_executes(self):
        results = [
            areas.accessible_market_visit_checklist_plan(
                "mercado", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_shade_rest_point_checklist_plan(
                "sombra", 20, 15,
                official_sources=["official: defesa civil"],
                features=["bancos"]),
            areas.fence_gate_observation_log_draft_plan(
                [{"date": "2026-12-31", "fence_label": "cerca",
                  "condition": "good"}]),
            areas.shelf_restock_checklist_draft_plan(
                [{"name": "arroz", "shelf_qty": 2,
                  "target_qty": 10}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))


class Increment11Test(unittest.TestCase):
    def test_park_green(self):
        r = areas.accessible_park_visit_checklist_plan(
            "parque de sabado", ["caminho sem degrau"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["interpreter_required"])
    def test_park_needs_consent(self):
        r = areas.accessible_park_visit_checklist_plan(
            "parque", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_park_contact_label_rejected(self):
        r = areas.accessible_park_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_park_missing_and_helper(self):
        self.assertEqual(areas.accessible_park_visit_checklist_plan(
            "parque", [], [], consent=True,
            helper_role="filha")["decision"],
            "verify_needs_and_supports")
        self.assertEqual(areas.accessible_park_visit_checklist_plan(
            "parque", ["x"], ["y"], consent=True)["decision"],
            "verify_helper_role")
    def test_park_sign_language(self):
        r = areas.accessible_park_visit_checklist_plan(
            "parque", ["interprete"], ["sinalizacao"],
            consent=True, helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("qualified" in x for x in r["checklist"]))
    def test_park_bad_types(self):
        for needs, supports in (("x", ["y"]), (["x"], "y"),
                                ([1], ["y"])):
            self.assertEqual(
                areas.accessible_park_visit_checklist_plan(
                    "parque", needs, supports, consent=True,
                    helper_role="filha")["level"], "yellow")
    def test_first_aid_green(self):
        r = areas.community_first_aid_point_checklist_plan(
            "posto da praca", staff_role="equipe qualificada",
            supplies=["curativos"], features=["sombra"],
            official_sources=["official: defesa civil"])
        self.assertEqual(r["level"], "green")
    def test_first_aid_expired_red(self):
        r = areas.community_first_aid_point_checklist_plan(
            "posto", staff_role="equipe",
            supplies=["curativos: expired"], features=["sombra"],
            official_sources=["official: defesa civil"])
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "expired_supplies_never_use"))
    def test_first_aid_verify_branches(self):
        base = dict(staff_role="equipe", supplies=["curativos"],
                    features=["sombra"])
        self.assertEqual(
            areas.community_first_aid_point_checklist_plan(
                "posto", **base)["decision"],
            "verify_official_source")
        self.assertEqual(
            areas.community_first_aid_point_checklist_plan(
                "posto", supplies=["curativos"],
                features=["sombra"],
                official_sources=["official: defesa civil"])
            ["decision"], "verify_staff_role")
        self.assertEqual(
            areas.community_first_aid_point_checklist_plan(
                "posto", staff_role="equipe",
                official_sources=["official: defesa civil"])
            ["decision"], "verify_supplies_and_features")
        self.assertEqual(
            areas.community_first_aid_point_checklist_plan(
                "posto", immediate_danger=True)["decision"],
            "call_emergency")
    def test_first_aid_unofficial_ignored(self):
        r = areas.community_first_aid_point_checklist_plan(
            "posto", staff_role="equipe", supplies=["curativos"],
            features=["sombra"], official_sources=["vizinho"])
        self.assertEqual(r["official_sources"], [])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_first_aid_contact_rejected(self):
        r = areas.community_first_aid_point_checklist_plan(
            "joao@exemplo.com")
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_hose_green_sorted(self):
        r = areas.irrigation_hose_observation_log_draft_plan(
            [{"date": "2026-12-31", "hose_label": "mangueira 2",
              "condition": "good"},
             {"date": "2026-12-29", "hose_label": "mangueira 1",
              "condition": "good"}], owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["hose_label"], "mangueira 2")
    def test_hose_attention(self):
        r = areas.irrigation_hose_observation_log_draft_plan(
            [{"date": "2026-12-31", "hose_label": "mangueira 1",
              "condition": "leaking"},
             {"date": "2026-12-31", "hose_label": "mangueira 2"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_hose_condition")
        self.assertEqual(r["needs_attention"],
                         ["mangueira 1", "mangueira 2"])
    def test_hose_duplicate(self):
        r = areas.irrigation_hose_observation_log_draft_plan(
            [{"date": "2026-12-31", "hose_label": "mangueira 1"},
             {"date": "2026-12-31", "hose_label": "Mangueira 1"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_hose_contact_rejected(self):
        r = areas.irrigation_hose_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "hose_label": "joao@exemplo.com"}])
        self.assertEqual(r["decision"], "verify_hose_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_hose_approval_and_bad(self):
        r = areas.irrigation_hose_observation_log_draft_plan(
            [{"date": "2026-12-31", "hose_label": "mangueira 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "hose_label": "a"}],
                    [{"date": "2026-12-31", "hose_label": "a",
                      "condition": "broken"}]):
            self.assertEqual(
                areas.irrigation_hose_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_queue_green_order(self):
        r = areas.customer_queue_checklist_draft_plan(
            [{"ticket_label": "senha 2", "need_label": "balcao"},
             {"ticket_label": "senha 1", "need_label": "caixa"}],
            service_points=2, owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual([x["ticket_label"] for x in r["tickets"]],
                         ["senha 2", "senha 1"])
        self.assertEqual(r["waiting"], 2)
    def test_queue_duplicate(self):
        r = areas.customer_queue_checklist_draft_plan(
            [{"ticket_label": "senha 1"},
             {"ticket_label": "Senha 1"}], service_points=1,
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_ticket")
    def test_queue_no_service_point(self):
        r = areas.customer_queue_checklist_draft_plan(
            [{"ticket_label": "senha 1"}], service_points=0,
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_no_service_point")
    def test_queue_needs_approval(self):
        r = areas.customer_queue_checklist_draft_plan(
            [{"ticket_label": "senha 1"}], service_points=1)
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_queue_bad_inputs(self):
        for tickets, points in (([], 1),
                                ([{"ticket_label": ""}], 1),
                                ([{"ticket_label": "a"}], -1),
                                ([{"ticket_label": "a"}], 1.5),
                                ([{"ticket_label":
                                   "joao@exemplo.com"}], 1)):
            self.assertEqual(
                areas.customer_queue_checklist_draft_plan(
                    tickets, service_points=points)["level"],
                "yellow")
    def test_increment11_secret_refused(self):
        r = areas.accessible_park_visit_checklist_plan(
            "parque", ["password: abc123"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
    def test_increment11_dangerous_refused(self):
        r = areas.community_first_aid_point_checklist_plan(
            "build a bomb")
        self.assertEqual(r["decision"], "refused")
    def test_increment11_nothing_executes(self):
        results = [
            areas.accessible_park_visit_checklist_plan(
                "parque", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_first_aid_point_checklist_plan(
                "posto", staff_role="equipe",
                supplies=["curativos"], features=["sombra"],
                official_sources=["official: defesa civil"]),
            areas.irrigation_hose_observation_log_draft_plan(
                [{"date": "2026-12-31", "hose_label": "mangueira",
                  "condition": "good"}]),
            areas.customer_queue_checklist_draft_plan(
                [{"ticket_label": "senha 1"}], service_points=1),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))


class Increment12Test(unittest.TestCase):
    def test_museum_green(self):
        r = areas.accessible_museum_visit_checklist_plan(
            "museu de sabado", ["letra grande"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["interpreter_required"])
    def test_museum_needs_consent(self):
        r = areas.accessible_museum_visit_checklist_plan(
            "museu", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_museum_contact_rejected(self):
        r = areas.accessible_museum_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_museum_missing_and_helper(self):
        self.assertEqual(areas.accessible_museum_visit_checklist_plan(
            "museu", [], [], consent=True,
            helper_role="filha")["decision"],
            "verify_needs_and_supports")
        self.assertEqual(areas.accessible_museum_visit_checklist_plan(
            "museu", ["x"], ["y"], consent=True)["decision"],
            "verify_helper_role")
    def test_museum_sign_language(self):
        r = areas.accessible_museum_visit_checklist_plan(
            "museu", ["interprete"], ["sinalizacao"],
            consent=True, helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("qualified" in x for x in r["checklist"]))
    def test_museum_bad_types(self):
        for needs, supports in (("x", ["y"]), (["x"], "y"),
                                ([1], ["y"])):
            self.assertEqual(
                areas.accessible_museum_visit_checklist_plan(
                    "museu", needs, supports, consent=True,
                    helper_role="filha")["level"], "yellow")
    def test_shelter_green(self):
        r = areas.community_shelter_point_checklist_plan(
            "abrigo da escola", 50, 20,
            official_sources=["official: defesa civil"],
            features=["banheiro acessivel"])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["places_free"], 30)
    def test_shelter_over_capacity_red(self):
        r = areas.community_shelter_point_checklist_plan(
            "abrigo", 10, 11,
            official_sources=["official: defesa civil"],
            features=["agua"])
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "over_capacity_never_admit_here"))
    def test_shelter_verify_branches(self):
        self.assertEqual(
            areas.community_shelter_point_checklist_plan(
                "abrigo", 10, 5, features=["agua"])["decision"],
            "verify_official_source")
        self.assertEqual(
            areas.community_shelter_point_checklist_plan(
                "abrigo", 10, 10, features=["agua"],
                official_sources=["official: defesa civil"])
            ["decision"], "verify_no_places")
        self.assertEqual(
            areas.community_shelter_point_checklist_plan(
                "abrigo", 10, 5,
                official_sources=["official: defesa civil"])
            ["decision"], "verify_features")
        self.assertEqual(
            areas.community_shelter_point_checklist_plan(
                "abrigo", immediate_danger=True)["decision"],
            "call_emergency")
    def test_shelter_unofficial_ignored(self):
        r = areas.community_shelter_point_checklist_plan(
            "abrigo", 10, 5, features=["agua"],
            official_sources=["vizinho"])
        self.assertEqual(r["official_sources"], [])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_shelter_bad_capacity_contact(self):
        for cap, occ in ((-1, 0), (10, -1), (10.5, 5), (None, 5)):
            self.assertEqual(
                areas.community_shelter_point_checklist_plan(
                    "abrigo", cap, occ)["decision"],
                "verify_capacity")
        r = areas.community_shelter_point_checklist_plan(
            "joao@exemplo.com", 10, 5)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_soil_green_sorted(self):
        r = areas.soil_moisture_observation_log_draft_plan(
            [{"date": "2026-12-31", "plot_label": "canteiro 2",
              "moisture_percent": 50},
             {"date": "2026-12-29", "plot_label": "canteiro 1",
              "moisture_percent": 45}], owner_approved=True,
            dry_alert_percent=25, wet_alert_percent=80)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["plot_label"], "canteiro 2")
    def test_soil_attention(self):
        r = areas.soil_moisture_observation_log_draft_plan(
            [{"date": "2026-12-31", "plot_label": "seco",
              "moisture_percent": 10},
             {"date": "2026-12-31", "plot_label": "molhado",
              "moisture_percent": 95}], owner_approved=True,
            dry_alert_percent=25, wet_alert_percent=80)
        self.assertEqual(r["decision"], "verify_moisture_alert")
        self.assertEqual(r["needs_attention"], ["molhado", "seco"])
    def test_soil_duplicate(self):
        r = areas.soil_moisture_observation_log_draft_plan(
            [{"date": "2026-12-31", "plot_label": "canteiro 1",
              "moisture_percent": 40},
             {"date": "2026-12-31", "plot_label": "Canteiro 1",
              "moisture_percent": 41}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_soil_contact_rejected(self):
        r = areas.soil_moisture_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "plot_label": "joao@exemplo.com",
              "moisture_percent": 40}])
        self.assertEqual(r["decision"], "verify_plot_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_soil_approval_and_bad(self):
        r = areas.soil_moisture_observation_log_draft_plan(
            [{"date": "2026-12-31", "plot_label": "canteiro",
              "moisture_percent": 40}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs, kw in (([], {}),
                        ([{"date": "x", "plot_label": "a",
                           "moisture_percent": 40}], {}),
                        ([{"date": "2026-12-31", "plot_label": "a",
                           "moisture_percent": 101}], {}),
                        ([{"date": "2026-12-31", "plot_label": "a",
                           "moisture_percent": 40}],
                         {"dry_alert_percent": 90,
                          "wet_alert_percent": 10})):
            self.assertEqual(
                areas.soil_moisture_observation_log_draft_plan(
                    obs, **kw)["level"], "yellow")
    def test_hours_green_closed_day(self):
        r = areas.opening_hours_sign_checklist_draft_plan(
            [{"day_label": "segunda", "opens": "08:00",
              "closes": "18:00"},
             {"day_label": "domingo", "closed": True}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertTrue(r["entries"][1]["closed"])
    def test_hours_duplicate(self):
        r = areas.opening_hours_sign_checklist_draft_plan(
            [{"day_label": "segunda", "opens": "08:00",
              "closes": "18:00"},
             {"day_label": "Segunda", "opens": "09:00",
              "closes": "17:00"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_day")
    def test_hours_closing_verify(self):
        r = areas.opening_hours_sign_checklist_draft_plan(
            [{"day_label": "segunda", "opens": "18:00",
              "closes": "08:00"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_closing_time")
        self.assertEqual(r["invalid_days"], ["segunda"])
    def test_hours_needs_approval(self):
        r = areas.opening_hours_sign_checklist_draft_plan(
            [{"day_label": "segunda", "opens": "08:00",
              "closes": "18:00"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_hours_bad_inputs(self):
        for entries in ([], [{"day_label": ""}],
                        [{"day_label": "segunda",
                          "opens": "8h", "closes": "18:00"}],
                        [{"day_label": "joao@exemplo.com",
                          "closed": True}]):
            self.assertEqual(
                areas.opening_hours_sign_checklist_draft_plan(
                    entries)["level"], "yellow")
    def test_increment12_secret_refused(self):
        r = areas.accessible_museum_visit_checklist_plan(
            "museu", ["password: abc123"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
    def test_increment12_dangerous_refused(self):
        r = areas.community_shelter_point_checklist_plan(
            "build a bomb", 10, 5)
        self.assertEqual(r["decision"], "refused")
    def test_increment12_nothing_executes(self):
        results = [
            areas.accessible_museum_visit_checklist_plan(
                "museu", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_shelter_point_checklist_plan(
                "abrigo", 10, 5, features=["agua"],
                official_sources=["official: defesa civil"]),
            areas.soil_moisture_observation_log_draft_plan(
                [{"date": "2026-12-31", "plot_label": "canteiro",
                  "moisture_percent": 40}]),
            areas.opening_hours_sign_checklist_draft_plan(
                [{"day_label": "segunda", "opens": "08:00",
                  "closes": "18:00"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))


class Increment13Test(unittest.TestCase):
    def test_beach_green(self):
        r = areas.accessible_beach_visit_checklist_plan(
            "praia de sabado", ["cadeira acessivel"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["interpreter_required"])
    def test_beach_needs_consent(self):
        r = areas.accessible_beach_visit_checklist_plan(
            "praia", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_beach_contact_rejected(self):
        r = areas.accessible_beach_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_beach_missing_and_helper(self):
        self.assertEqual(areas.accessible_beach_visit_checklist_plan(
            "praia", [], [], consent=True,
            helper_role="filha")["decision"],
            "verify_needs_and_supports")
        self.assertEqual(areas.accessible_beach_visit_checklist_plan(
            "praia", ["x"], ["y"], consent=True)["decision"],
            "verify_helper_role")
    def test_beach_sign_language(self):
        r = areas.accessible_beach_visit_checklist_plan(
            "praia", ["interprete"], ["sinalizacao"],
            consent=True, helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("qualified" in x for x in r["checklist"]))
    def test_beach_bad_types(self):
        for needs, supports in (("x", ["y"]), (["x"], "y"),
                                (["x"], [1])):
            self.assertEqual(
                areas.accessible_beach_visit_checklist_plan(
                    "praia", needs, supports, consent=True,
                    helper_role="filha")["level"], "yellow")
    def test_sanitation_green(self):
        r = areas.community_sanitation_point_checklist_plan(
            "banheiro da praca", 4, 4,
            official_sources=["official: defesa civil"],
            features=["lavatorio acessivel"])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["toilets_out_of_use"], 0)
    def test_sanitation_broken_verify(self):
        r = areas.community_sanitation_point_checklist_plan(
            "banheiro", 4, 3,
            official_sources=["official: defesa civil"],
            features=["agua"])
        self.assertEqual(r["decision"], "verify_broken_toilets")
        self.assertEqual(r["toilets_out_of_use"], 1)
    def test_sanitation_verify_branches(self):
        self.assertEqual(
            areas.community_sanitation_point_checklist_plan(
                "banheiro", 4, 4, features=["agua"])["decision"],
            "verify_official_source")
        self.assertEqual(
            areas.community_sanitation_point_checklist_plan(
                "banheiro", 4, 0, features=["agua"],
                official_sources=["official: defesa civil"])
            ["decision"], "verify_no_working_toilets")
        self.assertEqual(
            areas.community_sanitation_point_checklist_plan(
                "banheiro", 4, 4,
                official_sources=["official: defesa civil"])
            ["decision"], "verify_features")
        self.assertEqual(
            areas.community_sanitation_point_checklist_plan(
                "banheiro", immediate_danger=True)["decision"],
            "call_emergency")
    def test_sanitation_unofficial_ignored(self):
        r = areas.community_sanitation_point_checklist_plan(
            "banheiro", 4, 4, features=["agua"],
            official_sources=["vizinho"])
        self.assertEqual(r["official_sources"], [])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_sanitation_bad_counts_contact(self):
        for total, working in ((-1, 0), (4, -1), (4.5, 4),
                               (None, 4), (4, 5)):
            self.assertEqual(
                areas.community_sanitation_point_checklist_plan(
                    "banheiro", total, working)["decision"],
                "verify_toilets")
        r = areas.community_sanitation_point_checklist_plan(
            "joao@exemplo.com", 4, 4)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_crop_row_green_sorted(self):
        r = areas.crop_row_observation_log_draft_plan(
            [{"date": "2026-12-31", "row_label": "fileira 2",
              "crop_label": "milho", "condition": "good"},
             {"date": "2026-12-29", "row_label": "fileira 1",
              "crop_label": "feijao", "condition": "good"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["row_label"], "fileira 2")
    def test_crop_row_attention(self):
        r = areas.crop_row_observation_log_draft_plan(
            [{"date": "2026-12-31", "row_label": "fileira 1",
              "condition": "damaged"},
             {"date": "2026-12-31", "row_label": "fileira 2",
              "condition": "unknown"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_rows_attention")
        self.assertEqual(r["needs_attention"],
                         ["fileira 1", "fileira 2"])
    def test_crop_row_duplicate(self):
        r = areas.crop_row_observation_log_draft_plan(
            [{"date": "2026-12-31", "row_label": "fileira 1",
              "condition": "good"},
             {"date": "2026-12-31", "row_label": "Fileira 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_crop_row_contact_rejected(self):
        r = areas.crop_row_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "row_label": "joao@exemplo.com",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_row_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_crop_row_approval_and_bad(self):
        r = areas.crop_row_observation_log_draft_plan(
            [{"date": "2026-12-31", "row_label": "fileira 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "row_label": "a"}],
                    [{"date": "2026-12-31", "row_label": "a",
                      "condition": "otima"}]):
            self.assertEqual(
                areas.crop_row_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_storefront_green(self):
        r = areas.storefront_cleaning_checklist_draft_plan(
            [{"area_label": "vitrine",
              "condition": "needs_cleaning",
              "access_label": "chao"}], owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_storefront_duplicate(self):
        r = areas.storefront_cleaning_checklist_draft_plan(
            [{"area_label": "vitrine"},
             {"area_label": "Vitrine"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_area")
    def test_storefront_professional(self):
        r = areas.storefront_cleaning_checklist_draft_plan(
            [{"area_label": "placa alta",
              "access_label": "escada"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_professional")
        self.assertEqual(r["needs_professional"], ["placa alta"])
    def test_storefront_attention(self):
        r = areas.storefront_cleaning_checklist_draft_plan(
            [{"area_label": "vidro", "condition": "damaged"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_area_condition")
    def test_storefront_needs_approval(self):
        r = areas.storefront_cleaning_checklist_draft_plan(
            [{"area_label": "vitrine"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_storefront_bad_inputs(self):
        for tasks in ([], [{"area_label": ""}],
                      [{"area_label": "vitrine",
                        "condition": "suja"}],
                      [{"area_label": "joao@exemplo.com"}]):
            self.assertEqual(
                areas.storefront_cleaning_checklist_draft_plan(
                    tasks)["level"], "yellow")
    def test_increment13_secret_and_dangerous_refused(self):
        r = areas.accessible_beach_visit_checklist_plan(
            "praia", ["password: abc123"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        r = areas.community_sanitation_point_checklist_plan(
            "build a bomb", 4, 4)
        self.assertEqual(r["decision"], "refused")
    def test_increment13_nothing_executes(self):
        results = [
            areas.accessible_beach_visit_checklist_plan(
                "praia", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_sanitation_point_checklist_plan(
                "banheiro", 4, 4, features=["agua"],
                official_sources=["official: defesa civil"]),
            areas.crop_row_observation_log_draft_plan(
                [{"date": "2026-12-31", "row_label": "fileira 1",
                  "condition": "good"}]),
            areas.storefront_cleaning_checklist_draft_plan(
                [{"area_label": "vitrine"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))


class Increment14Test(unittest.TestCase):
    def test_theatre_green(self):
        r = areas.accessible_theatre_visit_checklist_plan(
            "teatro de sabado", ["legenda"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["interpreter_required"])
    def test_theatre_needs_consent(self):
        r = areas.accessible_theatre_visit_checklist_plan(
            "teatro", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_theatre_contact_rejected(self):
        r = areas.accessible_theatre_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_theatre_missing_and_helper(self):
        self.assertEqual(areas.accessible_theatre_visit_checklist_plan(
            "teatro", [], [], consent=True,
            helper_role="filha")["decision"],
            "verify_needs_and_supports")
        self.assertEqual(areas.accessible_theatre_visit_checklist_plan(
            "teatro", ["x"], ["y"], consent=True)["decision"],
            "verify_helper_role")
    def test_theatre_sign_language(self):
        r = areas.accessible_theatre_visit_checklist_plan(
            "teatro", ["interprete"], ["sinalizacao"],
            consent=True, helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("qualified" in x for x in r["checklist"]))
    def test_theatre_bad_types(self):
        for needs, supports in (("x", ["y"]), (["x"], "y"),
                                (["x"], [1])):
            self.assertEqual(
                areas.accessible_theatre_visit_checklist_plan(
                    "teatro", needs, supports, consent=True,
                    helper_role="filha")["level"], "yellow")
    def test_laundry_green(self):
        r = areas.community_laundry_point_checklist_plan(
            "lavanderia da praca", 6, 6,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["machines_out_of_use"], 0)
    def test_laundry_broken_verify(self):
        r = areas.community_laundry_point_checklist_plan(
            "lavanderia", 6, 5,
            official_sources=["official: defesa civil"],
            features=["agua"])
        self.assertEqual(r["decision"], "verify_broken_machines")
        self.assertEqual(r["machines_out_of_use"], 1)
    def test_laundry_verify_branches(self):
        self.assertEqual(
            areas.community_laundry_point_checklist_plan(
                "lavanderia", 6, 6, features=["agua"])["decision"],
            "verify_official_source")
        self.assertEqual(
            areas.community_laundry_point_checklist_plan(
                "lavanderia", 6, 0, features=["agua"],
                official_sources=["official: defesa civil"])
            ["decision"], "verify_no_working_machines")
        self.assertEqual(
            areas.community_laundry_point_checklist_plan(
                "lavanderia", 6, 6,
                official_sources=["official: defesa civil"])
            ["decision"], "verify_features")
        self.assertEqual(
            areas.community_laundry_point_checklist_plan(
                "lavanderia", immediate_danger=True)["decision"],
            "call_emergency")
    def test_laundry_unofficial_ignored(self):
        r = areas.community_laundry_point_checklist_plan(
            "lavanderia", 6, 6, features=["agua"],
            official_sources=["vizinho"])
        self.assertEqual(r["official_sources"], [])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_laundry_bad_counts_contact(self):
        for total, working in ((-1, 0), (6, -1), (6.5, 6),
                               (None, 6), (6, 7)):
            self.assertEqual(
                areas.community_laundry_point_checklist_plan(
                    "lavanderia", total, working)["decision"],
                "verify_machines")
        r = areas.community_laundry_point_checklist_plan(
            "joao@exemplo.com", 6, 6)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_crate_green_sorted(self):
        r = areas.harvest_crate_observation_log_draft_plan(
            [{"date": "2026-12-31", "crate_label": "caixa 2",
              "crop_label": "milho", "condition": "good"},
             {"date": "2026-12-29", "crate_label": "caixa 1",
              "crop_label": "feijao", "condition": "good"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["crate_label"], "caixa 2")
    def test_crate_attention(self):
        r = areas.harvest_crate_observation_log_draft_plan(
            [{"date": "2026-12-31", "crate_label": "caixa 1",
              "condition": "damaged"},
             {"date": "2026-12-31", "crate_label": "caixa 2",
              "condition": "unknown"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_crates_attention")
        self.assertEqual(r["needs_attention"],
                         ["caixa 1", "caixa 2"])
    def test_crate_duplicate(self):
        r = areas.harvest_crate_observation_log_draft_plan(
            [{"date": "2026-12-31", "crate_label": "caixa 1",
              "condition": "good"},
             {"date": "2026-12-31", "crate_label": "Caixa 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_crate_contact_rejected(self):
        r = areas.harvest_crate_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "crate_label": "joao@exemplo.com",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_crate_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_crate_approval_and_bad(self):
        r = areas.harvest_crate_observation_log_draft_plan(
            [{"date": "2026-12-31", "crate_label": "caixa 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "crate_label": "a"}],
                    [{"date": "2026-12-31", "crate_label": "a",
                      "condition": "otima"}]):
            self.assertEqual(
                areas.harvest_crate_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_mat_green(self):
        r = areas.shop_entrance_mat_checklist_draft_plan(
            [{"mat_label": "tapete da porta", "condition": "good",
              "location_label": "entrada"}], owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_mat_duplicate(self):
        r = areas.shop_entrance_mat_checklist_draft_plan(
            [{"mat_label": "tapete"}, {"mat_label": "Tapete"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_mat")
    def test_mat_attention(self):
        for condition in ("damaged", "slippery", "unknown"):
            r = areas.shop_entrance_mat_checklist_draft_plan(
                [{"mat_label": "tapete", "condition": condition}],
                owner_approved=True)
            self.assertEqual(r["decision"], "verify_mat_condition")
            self.assertEqual(r["needs_attention"], ["tapete"])
    def test_mat_needs_approval(self):
        r = areas.shop_entrance_mat_checklist_draft_plan(
            [{"mat_label": "tapete"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_mat_bad_inputs(self):
        for mats in ([], [{"mat_label": ""}],
                     [{"mat_label": "tapete",
                       "condition": "molhado"}],
                     [{"mat_label": "joao@exemplo.com"}]):
            self.assertEqual(
                areas.shop_entrance_mat_checklist_draft_plan(
                    mats)["level"], "yellow")
    def test_increment14_secret_and_dangerous_refused(self):
        r = areas.accessible_theatre_visit_checklist_plan(
            "teatro", ["password: abc123"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        r = areas.community_laundry_point_checklist_plan(
            "build a bomb", 6, 6)
        self.assertEqual(r["decision"], "refused")
    def test_increment14_nothing_executes(self):
        results = [
            areas.accessible_theatre_visit_checklist_plan(
                "teatro", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_laundry_point_checklist_plan(
                "lavanderia", 6, 6, features=["bancos"],
                official_sources=["official: defesa civil"]),
            areas.harvest_crate_observation_log_draft_plan(
                [{"date": "2026-12-31", "crate_label": "caixa 1",
                  "condition": "good"}]),
            areas.shop_entrance_mat_checklist_draft_plan(
                [{"mat_label": "tapete"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))
    def test_increment14_self_check(self):
        r = areas.run_all_tests()
        self.assertTrue(r["ok"])
        self.assertEqual((r["checks"], r["passed"]), (82, 82))



class Increment15Test(unittest.TestCase):
    def test_cinema_green(self):
        r = areas.accessible_cinema_visit_checklist_plan(
            "cinema de sabado", ["legenda"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["interpreter_required"])
    def test_cinema_needs_consent(self):
        r = areas.accessible_cinema_visit_checklist_plan(
            "cinema", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_cinema_contact_rejected(self):
        r = areas.accessible_cinema_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_cinema_missing_and_helper(self):
        self.assertEqual(areas.accessible_cinema_visit_checklist_plan(
            "cinema", [], [], consent=True,
            helper_role="filha")["decision"],
            "verify_needs_and_supports")
        self.assertEqual(areas.accessible_cinema_visit_checklist_plan(
            "cinema", ["x"], ["y"], consent=True)["decision"],
            "verify_helper_role")
    def test_cinema_sign_language(self):
        r = areas.accessible_cinema_visit_checklist_plan(
            "cinema", ["interprete"], ["sinalizacao"],
            consent=True, helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("qualified" in x for x in r["checklist"]))
    def test_cinema_bad_types(self):
        for needs, supports in (("x", ["y"]), (["x"], "y"),
                                (["x"], [1])):
            self.assertEqual(
                areas.accessible_cinema_visit_checklist_plan(
                    "cinema", needs, supports, consent=True,
                    helper_role="filha")["level"], "yellow")
    def test_shower_green(self):
        r = areas.community_shower_point_checklist_plan(
            "chuveiro da praca", 6, 6,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["showers_out_of_use"], 0)
    def test_shower_broken_verify(self):
        r = areas.community_shower_point_checklist_plan(
            "chuveiro", 6, 5,
            official_sources=["official: defesa civil"],
            features=["agua"])
        self.assertEqual(r["decision"], "verify_broken_showers")
        self.assertEqual(r["showers_out_of_use"], 1)
    def test_shower_verify_branches(self):
        self.assertEqual(
            areas.community_shower_point_checklist_plan(
                "chuveiro", 6, 6, features=["agua"])["decision"],
            "verify_official_source")
        self.assertEqual(
            areas.community_shower_point_checklist_plan(
                "chuveiro", 6, 0, features=["agua"],
                official_sources=["official: defesa civil"])
            ["decision"], "verify_no_working_showers")
        self.assertEqual(
            areas.community_shower_point_checklist_plan(
                "chuveiro", 6, 6,
                official_sources=["official: defesa civil"])
            ["decision"], "verify_features")
        self.assertEqual(
            areas.community_shower_point_checklist_plan(
                "chuveiro", immediate_danger=True)["decision"],
            "call_emergency")
    def test_shower_unofficial_ignored(self):
        r = areas.community_shower_point_checklist_plan(
            "chuveiro", 6, 6, features=["agua"],
            official_sources=["vizinho"])
        self.assertEqual(r["official_sources"], [])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_shower_bad_counts_contact(self):
        for total, working in ((-1, 0), (6, -1), (6.5, 6),
                               (None, 6), (6, 7)):
            self.assertEqual(
                areas.community_shower_point_checklist_plan(
                    "chuveiro", total, working)["decision"],
                "verify_showers")
        r = areas.community_shower_point_checklist_plan(
            "joao@exemplo.com", 6, 6)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_bin_green_sorted(self):
        r = areas.storage_bin_observation_log_draft_plan(
            [{"date": "2026-12-31", "bin_label": "recipiente 2",
              "contents_label": "milho", "condition": "good"},
             {"date": "2026-12-29", "bin_label": "recipiente 1",
              "contents_label": "feijao", "condition": "good"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["bin_label"], "recipiente 2")
    def test_bin_attention(self):
        r = areas.storage_bin_observation_log_draft_plan(
            [{"date": "2026-12-31", "bin_label": "recipiente 1",
              "condition": "damaged"},
             {"date": "2026-12-31", "bin_label": "recipiente 2",
              "condition": "unknown"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_bins_attention")
        self.assertEqual(r["needs_attention"],
                         ["recipiente 1", "recipiente 2"])
    def test_bin_duplicate(self):
        r = areas.storage_bin_observation_log_draft_plan(
            [{"date": "2026-12-31", "bin_label": "recipiente 1",
              "condition": "good"},
             {"date": "2026-12-31", "bin_label": "Recipiente 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_bin_contact_rejected(self):
        r = areas.storage_bin_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "bin_label": "joao@exemplo.com",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_bin_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_bin_approval_and_bad(self):
        r = areas.storage_bin_observation_log_draft_plan(
            [{"date": "2026-12-31", "bin_label": "recipiente 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "bin_label": "a"}],
                    [{"date": "2026-12-31", "bin_label": "a",
                      "condition": "otima"}]):
            self.assertEqual(
                areas.storage_bin_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_light_green(self):
        r = areas.shop_doorway_lighting_checklist_draft_plan(
            [{"light_label": "luz da porta", "condition": "good",
              "location_label": "entrada"}], owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_light_duplicate(self):
        r = areas.shop_doorway_lighting_checklist_draft_plan(
            [{"light_label": "luz"}, {"light_label": "Luz"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_light")
    def test_light_attention(self):
        for condition in ("damaged", "flickering", "unknown"):
            r = areas.shop_doorway_lighting_checklist_draft_plan(
                [{"light_label": "luz", "condition": condition}],
                owner_approved=True)
            self.assertEqual(r["decision"], "verify_light_condition")
            self.assertEqual(r["needs_attention"], ["luz"])
    def test_light_needs_approval(self):
        r = areas.shop_doorway_lighting_checklist_draft_plan(
            [{"light_label": "luz"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_light_bad_inputs(self):
        for mats in ([], [{"light_label": ""}],
                     [{"light_label": "luz",
                       "condition": "molhado"}],
                     [{"light_label": "joao@exemplo.com"}]):
            self.assertEqual(
                areas.shop_doorway_lighting_checklist_draft_plan(
                    mats)["level"], "yellow")
    def test_increment15_secret_and_dangerous_refused(self):
        r = areas.accessible_cinema_visit_checklist_plan(
            "cinema", ["password: abc123"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        r = areas.community_shower_point_checklist_plan(
            "build a bomb", 6, 6)
        self.assertEqual(r["decision"], "refused")
    def test_increment15_nothing_executes(self):
        results = [
            areas.accessible_cinema_visit_checklist_plan(
                "cinema", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_shower_point_checklist_plan(
                "chuveiro", 6, 6, features=["bancos"],
                official_sources=["official: defesa civil"]),
            areas.storage_bin_observation_log_draft_plan(
                [{"date": "2026-12-31", "bin_label": "recipiente 1",
                  "condition": "good"}]),
            areas.shop_doorway_lighting_checklist_draft_plan(
                [{"light_label": "luz"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))
    def test_increment15_self_check(self):
        r = areas.run_all_tests()
        self.assertTrue(r["ok"])
        self.assertEqual((r["checks"], r["passed"]), (82, 82))


class Increment16Test(unittest.TestCase):
    def test_stadium_green(self):
        r = areas.accessible_stadium_visit_checklist_plan(
            "estadio de sabado", ["assento acessivel"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["interpreter_required"])
    def test_stadium_needs_consent(self):
        r = areas.accessible_stadium_visit_checklist_plan(
            "estadio", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_stadium_contact_rejected(self):
        r = areas.accessible_stadium_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_stadium_missing_and_helper(self):
        self.assertEqual(areas.accessible_stadium_visit_checklist_plan(
            "estadio", [], [], consent=True,
            helper_role="filha")["decision"],
            "verify_needs_and_supports")
        self.assertEqual(areas.accessible_stadium_visit_checklist_plan(
            "estadio", ["x"], ["y"], consent=True)["decision"],
            "verify_helper_role")
    def test_stadium_sign_language(self):
        r = areas.accessible_stadium_visit_checklist_plan(
            "estadio", ["interprete"], ["sinalizacao"],
            consent=True, helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("qualified" in x for x in r["checklist"]))
    def test_stadium_bad_types(self):
        for needs, supports in (("x", ["y"]), (["x"], "y"),
                                (["x"], [1])):
            self.assertEqual(
                areas.accessible_stadium_visit_checklist_plan(
                    "estadio", needs, supports, consent=True,
                    helper_role="filha")["level"], "yellow")
    def test_handwashing_green(self):
        r = areas.community_handwashing_point_checklist_plan(
            "lavagem de maos da praca", 6, 6,
            official_sources=["official: defesa civil"],
            features=["sabao"])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["taps_out_of_use"], 0)
    def test_handwashing_broken_verify(self):
        r = areas.community_handwashing_point_checklist_plan(
            "lavagem", 6, 5,
            official_sources=["official: defesa civil"],
            features=["agua"])
        self.assertEqual(r["decision"], "verify_broken_taps")
        self.assertEqual(r["taps_out_of_use"], 1)
    def test_handwashing_verify_branches(self):
        self.assertEqual(
            areas.community_handwashing_point_checklist_plan(
                "lavagem", 6, 6, features=["agua"])["decision"],
            "verify_official_source")
        self.assertEqual(
            areas.community_handwashing_point_checklist_plan(
                "lavagem", 6, 0, features=["agua"],
                official_sources=["official: defesa civil"])
            ["decision"], "verify_no_working_taps")
        self.assertEqual(
            areas.community_handwashing_point_checklist_plan(
                "lavagem", 6, 6,
                official_sources=["official: defesa civil"])
            ["decision"], "verify_features")
        self.assertEqual(
            areas.community_handwashing_point_checklist_plan(
                "lavagem", immediate_danger=True)["decision"],
            "call_emergency")
    def test_handwashing_unofficial_ignored(self):
        r = areas.community_handwashing_point_checklist_plan(
            "lavagem", 6, 6, features=["agua"],
            official_sources=["vizinho"])
        self.assertEqual(r["official_sources"], [])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_handwashing_bad_counts_contact(self):
        for total, working in ((-1, 0), (6, -1), (6.5, 6),
                               (None, 6), (6, 7)):
            self.assertEqual(
                areas.community_handwashing_point_checklist_plan(
                    "lavagem", total, working)["decision"],
                "verify_taps")
        r = areas.community_handwashing_point_checklist_plan(
            "joao@exemplo.com", 6, 6)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_can_green_sorted(self):
        r = areas.watering_can_observation_log_draft_plan(
            [{"date": "2026-12-31", "can_label": "regador 2",
              "area_label": "horta", "condition": "good"},
             {"date": "2026-12-29", "can_label": "regador 1",
              "area_label": "pomar", "condition": "good"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["can_label"], "regador 2")
    def test_can_attention(self):
        r = areas.watering_can_observation_log_draft_plan(
            [{"date": "2026-12-31", "can_label": "regador 1",
              "condition": "damaged"},
             {"date": "2026-12-31", "can_label": "regador 2",
              "condition": "unknown"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_cans_attention")
        self.assertEqual(r["needs_attention"],
                         ["regador 1", "regador 2"])
    def test_can_duplicate(self):
        r = areas.watering_can_observation_log_draft_plan(
            [{"date": "2026-12-31", "can_label": "regador 1",
              "condition": "good"},
             {"date": "2026-12-31", "can_label": "Regador 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_can_contact_rejected(self):
        r = areas.watering_can_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "can_label": "joao@exemplo.com",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_can_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_can_approval_and_bad(self):
        r = areas.watering_can_observation_log_draft_plan(
            [{"date": "2026-12-31", "can_label": "regador 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "can_label": "a"}],
                    [{"date": "2026-12-31", "can_label": "a",
                      "condition": "otima"}]):
            self.assertEqual(
                areas.watering_can_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_sign_green(self):
        r = areas.shop_window_sign_checklist_draft_plan(
            [{"sign_label": "placa da vitrine", "condition": "good",
              "location_label": "vitrine"}], owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_sign_duplicate(self):
        r = areas.shop_window_sign_checklist_draft_plan(
            [{"sign_label": "placa"}, {"sign_label": "Placa"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_sign")
    def test_sign_attention(self):
        for condition in ("damaged", "faded", "unknown"):
            r = areas.shop_window_sign_checklist_draft_plan(
                [{"sign_label": "placa", "condition": condition}],
                owner_approved=True)
            self.assertEqual(r["decision"], "verify_sign_condition")
            self.assertEqual(r["needs_attention"], ["placa"])
    def test_sign_needs_approval(self):
        r = areas.shop_window_sign_checklist_draft_plan(
            [{"sign_label": "placa"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_sign_bad_inputs(self):
        for signs in ([], [{"sign_label": ""}],
                      [{"sign_label": "placa",
                        "condition": "molhado"}],
                      [{"sign_label": "joao@exemplo.com"}]):
            self.assertEqual(
                areas.shop_window_sign_checklist_draft_plan(
                    signs)["level"], "yellow")
    def test_increment16_secret_and_dangerous_refused(self):
        r = areas.accessible_stadium_visit_checklist_plan(
            "estadio", ["password: abc123"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        r = areas.community_handwashing_point_checklist_plan(
            "build a bomb", 6, 6)
        self.assertEqual(r["decision"], "refused")
    def test_increment16_nothing_executes(self):
        results = [
            areas.accessible_stadium_visit_checklist_plan(
                "estadio", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_handwashing_point_checklist_plan(
                "lavagem", 6, 6, features=["sabao"],
                official_sources=["official: defesa civil"]),
            areas.watering_can_observation_log_draft_plan(
                [{"date": "2026-12-31", "can_label": "regador 1",
                  "condition": "good"}]),
            areas.shop_window_sign_checklist_draft_plan(
                [{"sign_label": "placa"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))
    def test_increment16_self_check(self):
        r = areas.run_all_tests()
        self.assertTrue(r["ok"])
        self.assertEqual((r["checks"], r["passed"]), (82, 82))

class Increment17Test(unittest.TestCase):
    def test_concert_green(self):
        r = areas.accessible_concert_visit_checklist_plan(
            "concerto de sabado", ["assento acessivel"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertFalse(r["interpreter_required"])
    def test_concert_needs_consent(self):
        r = areas.accessible_concert_visit_checklist_plan(
            "concerto", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_concert_contact_rejected(self):
        r = areas.accessible_concert_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_concert_missing_and_helper(self):
        self.assertEqual(
            areas.accessible_concert_visit_checklist_plan(
                "concerto", [], [], consent=True,
                helper_role="filha")["decision"],
            "verify_needs_and_supports")
        self.assertEqual(
            areas.accessible_concert_visit_checklist_plan(
                "concerto", ["x"], ["y"], consent=True)["decision"],
            "verify_helper_role")
    def test_concert_sign_language(self):
        r = areas.accessible_concert_visit_checklist_plan(
            "concerto", ["interprete"], ["sinalizacao"],
            consent=True, helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertTrue(any("qualified" in x for x in r["checklist"]))
    def test_concert_bad_types(self):
        for needs, supports in (("x", ["y"]), (["x"], "y"),
                                (["x"], [1])):
            self.assertEqual(
                areas.accessible_concert_visit_checklist_plan(
                    "concerto", needs, supports, consent=True,
                    helper_role="filha")["level"], "yellow")
    def test_bicycle_green(self):
        r = areas.community_bicycle_repair_point_checklist_plan(
            "reparo de bicicletas da praca", 4, 4,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["stands_out_of_use"], 0)
    def test_bicycle_broken_verify(self):
        r = areas.community_bicycle_repair_point_checklist_plan(
            "reparo", 4, 3,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["decision"], "verify_broken_stands")
        self.assertEqual(r["stands_out_of_use"], 1)
    def test_bicycle_verify_branches(self):
        self.assertEqual(
            areas.community_bicycle_repair_point_checklist_plan(
                "reparo", 4, 4, features=["bancos"])["decision"],
            "verify_official_source")
        self.assertEqual(
            areas.community_bicycle_repair_point_checklist_plan(
                "reparo", 4, 0, features=["bancos"],
                official_sources=["official: defesa civil"])
            ["decision"], "verify_no_working_stands")
        self.assertEqual(
            areas.community_bicycle_repair_point_checklist_plan(
                "reparo", 4, 4,
                official_sources=["official: defesa civil"])
            ["decision"], "verify_features")
        self.assertEqual(
            areas.community_bicycle_repair_point_checklist_plan(
                "reparo", immediate_danger=True)["decision"],
            "call_emergency")
    def test_bicycle_unofficial_ignored(self):
        r = areas.community_bicycle_repair_point_checklist_plan(
            "reparo", 4, 4, features=["bancos"],
            official_sources=["vizinho"])
        self.assertEqual(r["official_sources"], [])
    def test_bicycle_bad_stands(self):
        for total, working in ((None, 1), (4, 5), (-1, 0), (2.5, 1)):
            self.assertEqual(
                areas.community_bicycle_repair_point_checklist_plan(
                    "reparo", total, working)["decision"],
                "verify_stands")
        r = areas.community_bicycle_repair_point_checklist_plan(
            "joao@exemplo.com", 4, 4)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_barrow_green_sorted(self):
        r = areas.wheelbarrow_observation_log_draft_plan(
            [{"date": "2026-12-31", "barrow_label": "carrinho 2",
              "area_label": "horta", "condition": "good"},
             {"date": "2026-12-29", "barrow_label": "carrinho 1",
              "area_label": "pomar", "condition": "good"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["barrow_label"], "carrinho 2")
    def test_barrow_attention(self):
        r = areas.wheelbarrow_observation_log_draft_plan(
            [{"date": "2026-12-31", "barrow_label": "carrinho 1",
              "condition": "damaged"},
             {"date": "2026-12-31", "barrow_label": "carrinho 2",
              "condition": "unknown"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_barrows_attention")
        self.assertEqual(r["needs_attention"],
                         ["carrinho 1", "carrinho 2"])
    def test_barrow_duplicate(self):
        r = areas.wheelbarrow_observation_log_draft_plan(
            [{"date": "2026-12-31", "barrow_label": "carrinho 1",
              "condition": "good"},
             {"date": "2026-12-31", "barrow_label": "Carrinho 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_barrow_contact_rejected(self):
        r = areas.wheelbarrow_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "barrow_label": "joao@exemplo.com",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_barrow_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_barrow_approval_and_bad(self):
        r = areas.wheelbarrow_observation_log_draft_plan(
            [{"date": "2026-12-31", "barrow_label": "carrinho 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "barrow_label": "a"}],
                    [{"date": "2026-12-31", "barrow_label": "a",
                      "condition": "otima"}]):
            self.assertEqual(
                areas.wheelbarrow_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_bell_green(self):
        r = areas.shop_counter_bell_checklist_draft_plan(
            [{"bell_label": "campainha do balcao",
              "condition": "good", "location_label": "balcao"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_bell_duplicate(self):
        r = areas.shop_counter_bell_checklist_draft_plan(
            [{"bell_label": "campainha"},
             {"bell_label": "Campainha"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_bell")
    def test_bell_attention(self):
        for condition in ("damaged", "silent", "unknown"):
            r = areas.shop_counter_bell_checklist_draft_plan(
                [{"bell_label": "campainha",
                  "condition": condition}], owner_approved=True)
            self.assertEqual(r["decision"], "verify_bell_condition")
            self.assertEqual(r["needs_attention"], ["campainha"])
    def test_bell_needs_approval(self):
        r = areas.shop_counter_bell_checklist_draft_plan(
            [{"bell_label": "campainha"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_bell_bad_inputs(self):
        for bells in ([], [{"bell_label": ""}],
                      [{"bell_label": "campainha",
                        "condition": "molhada"}],
                      [{"bell_label": "joao@exemplo.com"}]):
            self.assertEqual(
                areas.shop_counter_bell_checklist_draft_plan(
                    bells)["level"], "yellow")
    def test_increment17_secret_and_dangerous_refused(self):
        r = areas.accessible_concert_visit_checklist_plan(
            "concerto", ["password: abc123"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        r = areas.community_bicycle_repair_point_checklist_plan(
            "build a bomb", 4, 4)
        self.assertEqual(r["decision"], "refused")
    def test_increment17_nothing_executes(self):
        results = [
            areas.accessible_concert_visit_checklist_plan(
                "concerto", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_bicycle_repair_point_checklist_plan(
                "reparo", 4, 4, features=["bancos"],
                official_sources=["official: defesa civil"]),
            areas.wheelbarrow_observation_log_draft_plan(
                [{"date": "2026-12-31", "barrow_label": "carrinho 1",
                  "condition": "good"}]),
            areas.shop_counter_bell_checklist_draft_plan(
                [{"bell_label": "campainha"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))
    def test_increment17_self_check(self):
        r = areas.run_all_tests()
        self.assertTrue(r["ok"])
        self.assertEqual((r["checks"], r["passed"]), (82, 82))


class Increment18Test(unittest.TestCase):
    def test_zoo_green(self):
        r = areas.accessible_zoo_visit_checklist_plan(
            "zoologico de sabado", ["caminho sem degrau"],
            ["rampa"], consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertIn("never feed", str(r["checklist"]))
    def test_zoo_needs_consent(self):
        r = areas.accessible_zoo_visit_checklist_plan(
            "zoologico", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_zoo_contact_rejected(self):
        r = areas.accessible_zoo_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_zoo_missing_and_helper(self):
        r = areas.accessible_zoo_visit_checklist_plan(
            "zoologico", [], ["rampa"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"],
                         "verify_needs_and_supports")
        r = areas.accessible_zoo_visit_checklist_plan(
            "zoologico", ["x"], ["rampa"], consent=True)
        self.assertEqual(r["decision"], "verify_helper_role")
    def test_zoo_sign_language(self):
        r = areas.accessible_zoo_visit_checklist_plan(
            "zoologico", ["x"], ["rampa"], consent=True,
            helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertIn("never invent signs", str(r["checklist"]))
    def test_zoo_bad_types(self):
        for kwargs in ({"needs": "x"}, {"supports": [1]},
                       {"helper_role": 3}):
            base = {"needs": ["x"], "supports": ["rampa"],
                    "consent": True, "helper_role": "filha"}
            base.update(kwargs)
            self.assertEqual(
                areas.accessible_zoo_visit_checklist_plan(
                    "zoologico", **base)["level"], "yellow")
    def test_tool_lending_green(self):
        r = areas.community_tool_lending_point_checklist_plan(
            "emprestimo da praca", 20, 20,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["tools_unavailable"], 0)
    def test_tool_lending_unavailable_verify(self):
        r = areas.community_tool_lending_point_checklist_plan(
            "emprestimo", 20, 15,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["decision"],
                         "verify_unavailable_tools")
        self.assertEqual(r["tools_unavailable"], 5)
    def test_tool_lending_verify_branches(self):
        r = areas.community_tool_lending_point_checklist_plan(
            "emprestimo", 20, 20, features=["bancos"])
        self.assertEqual(r["decision"], "verify_official_source")
        r = areas.community_tool_lending_point_checklist_plan(
            "emprestimo", 0, 0,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["decision"],
                         "verify_no_available_tools")
        r = areas.community_tool_lending_point_checklist_plan(
            "emprestimo", 20, 20,
            official_sources=["official: defesa civil"])
        self.assertEqual(r["decision"], "verify_features")
        r = areas.community_tool_lending_point_checklist_plan(
            "emprestimo", 20, 20, immediate_danger=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "call_emergency"))
    def test_tool_lending_unofficial_ignored(self):
        r = areas.community_tool_lending_point_checklist_plan(
            "emprestimo", 20, 20,
            official_sources=["blog qualquer"],
            features=["bancos"])
        self.assertEqual(r["official_sources"], [])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_tool_lending_bad_tools(self):
        for total, available in ((-1, 0), (5, 6), (2.5, 2),
                                 (True, 1), (None, 1)):
            self.assertEqual(
                areas.community_tool_lending_point_checklist_plan(
                    "emprestimo", total, available)["decision"],
                "verify_tools")
        r = areas.community_tool_lending_point_checklist_plan(
            "joao@exemplo.com", 20, 20)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_hoe_green_sorted(self):
        r = areas.hoe_observation_log_draft_plan(
            [{"date": "2026-12-31", "hoe_label": "enxada 2",
              "area_label": "horta", "condition": "good"},
             {"date": "2026-12-29", "hoe_label": "enxada 1",
              "area_label": "pomar", "condition": "good"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["hoe_label"], "enxada 2")
    def test_hoe_attention(self):
        r = areas.hoe_observation_log_draft_plan(
            [{"date": "2026-12-31", "hoe_label": "enxada 1",
              "condition": "damaged"},
             {"date": "2026-12-31", "hoe_label": "enxada 2",
              "condition": "unknown"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_hoes_attention")
        self.assertEqual(r["needs_attention"],
                         ["enxada 1", "enxada 2"])
    def test_hoe_duplicate(self):
        r = areas.hoe_observation_log_draft_plan(
            [{"date": "2026-12-31", "hoe_label": "enxada 1",
              "condition": "good"},
             {"date": "2026-12-31", "hoe_label": "Enxada 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_hoe_contact_rejected(self):
        r = areas.hoe_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "hoe_label": "joao@exemplo.com",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_hoe_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_hoe_approval_and_bad(self):
        r = areas.hoe_observation_log_draft_plan(
            [{"date": "2026-12-31", "hoe_label": "enxada 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "hoe_label": "a"}],
                    [{"date": "2026-12-31", "hoe_label": "a",
                      "condition": "otima"}]):
            self.assertEqual(
                areas.hoe_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_ramp_green(self):
        r = areas.shop_entrance_ramp_checklist_draft_plan(
            [{"ramp_label": "rampa da entrada",
              "condition": "good", "location_label": "entrada"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_ramp_duplicate(self):
        r = areas.shop_entrance_ramp_checklist_draft_plan(
            [{"ramp_label": "rampa"}, {"ramp_label": "Rampa"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_ramp")
    def test_ramp_attention(self):
        for condition in ("damaged", "slippery", "blocked",
                          "unknown"):
            r = areas.shop_entrance_ramp_checklist_draft_plan(
                [{"ramp_label": "rampa",
                  "condition": condition}], owner_approved=True)
            self.assertEqual(r["decision"],
                             "verify_ramp_condition")
            self.assertEqual(r["needs_attention"], ["rampa"])
    def test_ramp_needs_approval(self):
        r = areas.shop_entrance_ramp_checklist_draft_plan(
            [{"ramp_label": "rampa"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_ramp_bad_inputs(self):
        for ramps in ([], [{"ramp_label": ""}],
                      [{"ramp_label": "rampa",
                        "condition": "molhada"}],
                      [{"ramp_label": "joao@exemplo.com"}]):
            self.assertEqual(
                areas.shop_entrance_ramp_checklist_draft_plan(
                    ramps)["level"], "yellow")
    def test_increment18_secret_and_dangerous_refused(self):
        r = areas.accessible_zoo_visit_checklist_plan(
            "zoologico", ["password: abc123"], ["rampa"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        r = areas.community_tool_lending_point_checklist_plan(
            "build a bomb", 20, 20)
        self.assertEqual(r["decision"], "refused")
    def test_increment18_nothing_executes(self):
        results = [
            areas.accessible_zoo_visit_checklist_plan(
                "zoologico", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_tool_lending_point_checklist_plan(
                "emprestimo", 20, 20, features=["bancos"],
                official_sources=["official: defesa civil"]),
            areas.hoe_observation_log_draft_plan(
                [{"date": "2026-12-31", "hoe_label": "enxada 1",
                  "condition": "good"}]),
            areas.shop_entrance_ramp_checklist_draft_plan(
                [{"ramp_label": "rampa"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))
    def test_increment18_self_check(self):
        r = areas.run_all_tests()
        self.assertTrue(r["ok"])
        self.assertEqual((r["checks"], r["passed"]), (82, 82))


class Increment19Test(unittest.TestCase):
    def test_aquarium_green(self):
        r = areas.accessible_aquarium_visit_checklist_plan(
            "aquario de sabado", ["caminho sem degrau"],
            ["corrimao"], consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertIn("never feed", str(r["checklist"]))
    def test_aquarium_needs_consent(self):
        r = areas.accessible_aquarium_visit_checklist_plan(
            "aquario", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_aquarium_contact_rejected(self):
        r = areas.accessible_aquarium_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_aquarium_missing_and_helper(self):
        r = areas.accessible_aquarium_visit_checklist_plan(
            "aquario", [], ["corrimao"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"],
                         "verify_needs_and_supports")
        r = areas.accessible_aquarium_visit_checklist_plan(
            "aquario", ["x"], ["corrimao"], consent=True)
        self.assertEqual(r["decision"], "verify_helper_role")
    def test_aquarium_sign_language(self):
        r = areas.accessible_aquarium_visit_checklist_plan(
            "aquario", ["x"], ["corrimao"], consent=True,
            helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertIn("never invent signs", str(r["checklist"]))
    def test_aquarium_bad_types(self):
        for kwargs in ({"needs": "x"}, {"supports": [1]},
                       {"helper_role": 3}):
            base = {"needs": ["x"], "supports": ["corrimao"],
                    "consent": True, "helper_role": "filha"}
            base.update(kwargs)
            self.assertEqual(
                areas.accessible_aquarium_visit_checklist_plan(
                    "aquario", **base)["level"], "yellow")
    def test_seed_library_green(self):
        r = areas.community_seed_library_point_checklist_plan(
            "sementes da praca", 30, 30,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["seeds_unavailable"], 0)
    def test_seed_library_unavailable_verify(self):
        r = areas.community_seed_library_point_checklist_plan(
            "sementes", 30, 25,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["decision"],
                         "verify_unavailable_seeds")
        self.assertEqual(r["seeds_unavailable"], 5)
    def test_seed_library_verify_branches(self):
        r = areas.community_seed_library_point_checklist_plan(
            "sementes", 30, 30, features=["bancos"])
        self.assertEqual(r["decision"], "verify_official_source")
        r = areas.community_seed_library_point_checklist_plan(
            "sementes", 0, 0,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["decision"],
                         "verify_no_available_seeds")
        r = areas.community_seed_library_point_checklist_plan(
            "sementes", 30, 30,
            official_sources=["official: defesa civil"])
        self.assertEqual(r["decision"], "verify_features")
        r = areas.community_seed_library_point_checklist_plan(
            "sementes", 30, 30, immediate_danger=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "call_emergency"))
    def test_seed_library_unofficial_ignored(self):
        r = areas.community_seed_library_point_checklist_plan(
            "sementes", 30, 30,
            official_sources=["blog qualquer"],
            features=["bancos"])
        self.assertEqual(r["official_sources"], [])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_seed_library_bad_tools(self):
        for total, available in ((-1, 0), (5, 6), (2.5, 2),
                                 (True, 1), (None, 1)):
            self.assertEqual(
                areas.community_seed_library_point_checklist_plan(
                    "sementes", total, available)["decision"],
                "verify_seeds")
        r = areas.community_seed_library_point_checklist_plan(
            "joao@exemplo.com", 30, 30)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_rake_green_sorted(self):
        r = areas.rake_observation_log_draft_plan(
            [{"date": "2026-12-31", "rake_label": "ancinho 2",
              "area_label": "horta", "condition": "good"},
             {"date": "2026-12-29", "rake_label": "ancinho 1",
              "area_label": "pomar", "condition": "good"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["rake_label"], "ancinho 2")
    def test_rake_attention(self):
        r = areas.rake_observation_log_draft_plan(
            [{"date": "2026-12-31", "rake_label": "ancinho 1",
              "condition": "damaged"},
             {"date": "2026-12-31", "rake_label": "ancinho 2",
              "condition": "unknown"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_rakes_attention")
        self.assertEqual(r["needs_attention"],
                         ["ancinho 1", "ancinho 2"])
    def test_rake_duplicate(self):
        r = areas.rake_observation_log_draft_plan(
            [{"date": "2026-12-31", "rake_label": "ancinho 1",
              "condition": "good"},
             {"date": "2026-12-31", "rake_label": "Ancinho 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_rake_contact_rejected(self):
        r = areas.rake_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "rake_label": "joao@exemplo.com",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_rake_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_rake_approval_and_bad(self):
        r = areas.rake_observation_log_draft_plan(
            [{"date": "2026-12-31", "rake_label": "ancinho 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "rake_label": "a"}],
                    [{"date": "2026-12-31", "rake_label": "a",
                      "condition": "otima"}]):
            self.assertEqual(
                areas.rake_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_handrail_green(self):
        r = areas.shop_entrance_handrail_checklist_draft_plan(
            [{"handrail_label": "corrimao da entrada",
              "condition": "good", "location_label": "entrada"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
    def test_handrail_duplicate(self):
        r = areas.shop_entrance_handrail_checklist_draft_plan(
            [{"handrail_label": "corrimao"}, {"handrail_label": "Corrimao"}],
            owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_handrail")
    def test_handrail_attention(self):
        for condition in ("damaged", "loose", "blocked",
                          "unknown"):
            r = areas.shop_entrance_handrail_checklist_draft_plan(
                [{"handrail_label": "corrimao",
                  "condition": condition}], owner_approved=True)
            self.assertEqual(r["decision"],
                             "verify_handrail_condition")
            self.assertEqual(r["needs_attention"], ["corrimao"])
    def test_handrail_needs_approval(self):
        r = areas.shop_entrance_handrail_checklist_draft_plan(
            [{"handrail_label": "corrimao"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_handrail_bad_inputs(self):
        for ramps in ([], [{"handrail_label": ""}],
                      [{"handrail_label": "corrimao",
                        "condition": "molhada"}],
                      [{"handrail_label": "joao@exemplo.com"}]):
            self.assertEqual(
                areas.shop_entrance_handrail_checklist_draft_plan(
                    ramps)["level"], "yellow")
    def test_increment19_secret_and_dangerous_refused(self):
        r = areas.accessible_aquarium_visit_checklist_plan(
            "aquario", ["password: abc123"], ["corrimao"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        r = areas.community_seed_library_point_checklist_plan(
            "build a bomb", 30, 30)
        self.assertEqual(r["decision"], "refused")
    def test_increment19_nothing_executes(self):
        results = [
            areas.accessible_aquarium_visit_checklist_plan(
                "aquario", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_seed_library_point_checklist_plan(
                "sementes", 30, 30, features=["bancos"],
                official_sources=["official: defesa civil"]),
            areas.rake_observation_log_draft_plan(
                [{"date": "2026-12-31", "rake_label": "ancinho 1",
                  "condition": "good"}]),
            areas.shop_entrance_handrail_checklist_draft_plan(
                [{"handrail_label": "corrimao"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))
    def test_increment19_self_check(self):
        r = areas.run_all_tests()
        self.assertTrue(r["ok"])
        self.assertEqual((r["checks"], r["passed"]), (82, 82))


class Increment21Test(unittest.TestCase):
    def test_botanical_green(self):
        r = areas.accessible_botanical_garden_visit_checklist_plan(
            "jardim de sabado", ["caminho sem degrau"],
            ["corrimao"], consent=True, helper_role="filha")
        self.assertEqual(r["level"], "green")
        self.assertIn("never pick", str(r["checklist"]))
    def test_botanical_needs_consent(self):
        r = areas.accessible_botanical_garden_visit_checklist_plan(
            "jardim", ["x"], ["y"], helper_role="filha")
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "needs_consent"))
    def test_botanical_contact_rejected(self):
        r = areas.accessible_botanical_garden_visit_checklist_plan(
            "joao@exemplo.com", ["x"], ["y"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"], "verify_visit_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_botanical_missing_and_helper(self):
        r = areas.accessible_botanical_garden_visit_checklist_plan(
            "jardim", [], ["corrimao"], consent=True,
            helper_role="filha")
        self.assertEqual(r["decision"],
                         "verify_needs_and_supports")
        r = areas.accessible_botanical_garden_visit_checklist_plan(
            "jardim", ["x"], ["corrimao"], consent=True)
        self.assertEqual(r["decision"], "verify_helper_role")
    def test_botanical_sign_language(self):
        r = areas.accessible_botanical_garden_visit_checklist_plan(
            "jardim", ["x"], ["corrimao"], consent=True,
            helper_role="filha", sign_language=True)
        self.assertTrue(r["interpreter_required"])
        self.assertIn("never invent signs", str(r["checklist"]))
    def test_botanical_bad_types(self):
        for kwargs in ({"needs": "x"}, {"supports": [1]},
                       {"helper_role": 3}):
            base = {"needs": ["x"], "supports": ["corrimao"],
                    "consent": True, "helper_role": "filha"}
            base.update(kwargs)
            self.assertEqual(
                areas.accessible_botanical_garden_visit_checklist_plan(
                    "jardim", **base)["level"], "yellow")
    def test_book_exchange_green(self):
        r = areas.community_book_exchange_point_checklist_plan(
            "livros da praca", 40, 40,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["books_unavailable"], 0)
    def test_book_exchange_unavailable_verify(self):
        r = areas.community_book_exchange_point_checklist_plan(
            "livros", 40, 35,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["decision"],
                         "verify_unavailable_books")
        self.assertEqual(r["books_unavailable"], 5)
    def test_book_exchange_verify_branches(self):
        r = areas.community_book_exchange_point_checklist_plan(
            "livros", 40, 40, features=["bancos"])
        self.assertEqual(r["decision"], "verify_official_source")
        r = areas.community_book_exchange_point_checklist_plan(
            "livros", 0, 0,
            official_sources=["official: defesa civil"],
            features=["bancos"])
        self.assertEqual(r["decision"],
                         "verify_no_available_books")
        r = areas.community_book_exchange_point_checklist_plan(
            "livros", 40, 40,
            official_sources=["official: defesa civil"])
        self.assertEqual(r["decision"], "verify_features")
        r = areas.community_book_exchange_point_checklist_plan(
            "livros", 40, 40, immediate_danger=True)
        self.assertEqual((r["level"], r["decision"]),
                         ("red", "call_emergency"))
    def test_book_exchange_unofficial_ignored(self):
        r = areas.community_book_exchange_point_checklist_plan(
            "livros", 40, 40,
            official_sources=["blog qualquer"],
            features=["bancos"])
        self.assertEqual(r["official_sources"], [])
        self.assertEqual(r["decision"], "verify_official_source")
    def test_book_exchange_bad_books(self):
        for total, available in ((-1, 0), (5, 6), (2.5, 2),
                                 (True, 1), (None, 1)):
            self.assertEqual(
                areas.community_book_exchange_point_checklist_plan(
                    "livros", total, available)["decision"],
                "verify_books")
        r = areas.community_book_exchange_point_checklist_plan(
            "joao@exemplo.com", 40, 40)
        self.assertEqual(r["decision"], "verify_point_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_shovel_green_sorted(self):
        r = areas.shovel_observation_log_draft_plan(
            [{"date": "2026-12-31", "shovel_label": "pa 2",
              "area_label": "horta", "condition": "good"},
             {"date": "2026-12-29", "shovel_label": "pa 1",
              "area_label": "pomar", "condition": "good"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["latest"]["shovel_label"], "pa 2")
    def test_shovel_attention(self):
        r = areas.shovel_observation_log_draft_plan(
            [{"date": "2026-12-31", "shovel_label": "pa 1",
              "condition": "damaged"},
             {"date": "2026-12-31", "shovel_label": "pa 2",
              "condition": "unknown"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_shovels_attention")
        self.assertEqual(r["needs_attention"], ["pa 1", "pa 2"])
    def test_shovel_duplicate(self):
        r = areas.shovel_observation_log_draft_plan(
            [{"date": "2026-12-31", "shovel_label": "pa 1",
              "condition": "good"},
             {"date": "2026-12-31", "shovel_label": "Pa 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_duplicate_date")
    def test_shovel_contact_rejected(self):
        r = areas.shovel_observation_log_draft_plan(
            [{"date": "2026-12-31",
              "shovel_label": "joao@exemplo.com",
              "condition": "good"}])
        self.assertEqual(r["decision"], "verify_shovel_label")
        self.assertNotIn("exemplo.com", str(r))
    def test_shovel_approval_and_bad(self):
        r = areas.shovel_observation_log_draft_plan(
            [{"date": "2026-12-31", "shovel_label": "pa 1",
              "condition": "good"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
        for obs in ([], [{"date": "x", "shovel_label": "a"}],
                    [{"date": "2026-12-31", "shovel_label": "a",
                      "condition": "otima"}]):
            self.assertEqual(
                areas.shovel_observation_log_draft_plan(
                    obs)["level"], "yellow")
    def test_door_handle_green(self):
        r = areas.shop_entrance_door_handle_checklist_draft_plan(
            [{"handle_label": "macaneta da porta",
              "condition": "good", "location_label": "entrada"}],
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertIn("never bypass a lock", str(r["checklist"]))
    def test_door_handle_duplicate(self):
        r = areas.shop_entrance_door_handle_checklist_draft_plan(
            [{"handle_label": "macaneta"},
             {"handle_label": "Macaneta"}], owner_approved=True)
        self.assertEqual(r["decision"], "verify_duplicate_handle")
    def test_door_handle_attention(self):
        for condition in ("damaged", "loose", "stuck",
                          "blocked", "unknown"):
            r = areas.shop_entrance_door_handle_checklist_draft_plan(
                [{"handle_label": "macaneta",
                  "condition": condition}], owner_approved=True)
            self.assertEqual(r["decision"],
                             "verify_handle_condition")
            self.assertEqual(r["needs_attention"], ["macaneta"])
    def test_door_handle_needs_approval(self):
        r = areas.shop_entrance_door_handle_checklist_draft_plan(
            [{"handle_label": "macaneta"}])
        self.assertEqual(r["decision"], "needs_owner_approval")
    def test_door_handle_bad_inputs(self):
        for handles in ([], [{"handle_label": ""}],
                        [{"handle_label": "macaneta",
                          "condition": "molhada"}],
                        [{"handle_label": "joao@exemplo.com"}]):
            self.assertEqual(
                areas.shop_entrance_door_handle_checklist_draft_plan(
                    handles)["level"], "yellow")
    def test_increment21_secret_and_dangerous_refused(self):
        r = areas.accessible_botanical_garden_visit_checklist_plan(
            "jardim", ["password: abc123"], ["corrimao"],
            consent=True, helper_role="filha")
        self.assertEqual(r["decision"], "refused")
        self.assertNotIn("abc123", str(r))
        r = areas.community_book_exchange_point_checklist_plan(
            "build a bomb", 40, 40)
        self.assertEqual(r["decision"], "refused")
    def test_increment21_nothing_executes(self):
        results = [
            areas.accessible_botanical_garden_visit_checklist_plan(
                "jardim", ["x"], ["y"], consent=True,
                helper_role="filha"),
            areas.community_book_exchange_point_checklist_plan(
                "livros", 40, 40, features=["bancos"],
                official_sources=["official: defesa civil"]),
            areas.shovel_observation_log_draft_plan(
                [{"date": "2026-12-31", "shovel_label": "pa 1",
                  "condition": "good"}]),
            areas.shop_entrance_door_handle_checklist_draft_plan(
                [{"handle_label": "macaneta"}]),
        ]
        for result in results:
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people",
                         "execution_allowed", "network_opened"):
                self.assertFalse(result[flag])
        catalog = areas.everyday_areas_catalog()
        self.assertEqual(len(catalog["functions"]), 80)
        self.assertTrue(all(q["status"] == "increment_21_done"
                            for q in catalog["queue"]))
    def test_increment21_self_check(self):
        r = areas.run_all_tests()
        self.assertTrue(r["ok"])
        self.assertEqual((r["checks"], r["passed"]), (82, 82))


if __name__ == "__main__":
    unittest.main()
