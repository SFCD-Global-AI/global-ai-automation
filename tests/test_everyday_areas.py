"""Everyday areas increment 1: plan/checklist only, never executes."""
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


if __name__ == "__main__":
    unittest.main()
