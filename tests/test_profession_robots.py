"""Robots working in varied professions, simulation only.

San asked (2026-12-29) for the maximum of varied professions where a
robot is working, plus sanitation workers (garis) and postal workers
(correios). Every family: conservative ceilings, a supervised workday
plan, people nearby stop hazardous work, a named supervisor confirms,
e-stop latches, and dangerous tasks are refused or plan-only.
"""
import unittest

from automation_robot_control import (
    PROFESSION_FAMILIES, PROFESSION_TASKS, ROBOT_CATALOG,
    profession_catalog, profession_work_plan, robot_catalog,
)


def plan(family, task, **kw):
    kw.setdefault("supervisor", "Ana")
    kw.setdefault("confirmed_by", "Ana")
    kw.setdefault("supervisor_present", True)
    kw.setdefault("consent", True)
    kw.setdefault("license_or_authorization", True)
    kw.setdefault("responsible_professional", "Pro Responsável")
    # Locker code is never presumed verified (round 2): declare it.
    kw.setdefault("pickup_code_verified", True)
    return profession_work_plan(family, task, **kw)


class CatalogTests(unittest.TestCase):
    def test_catalog_count(self):
        # 60 + 84 profession families + 6 garis/correios (2026-12-29).
        self.assertEqual(robot_catalog()["count"], 226)
        self.assertEqual(len(PROFESSION_FAMILIES), 192)

    def test_many_professions_grouped(self):
        grouped = profession_catalog()["professions"]
        for profession in (
                "construction", "cleaning", "kitchen", "retail",
                "logistics", "health", "education", "office",
                "industry", "energy", "water", "mining", "port",
                "airport", "hotel", "beauty", "security", "rescue",
                "fishing", "forest", "laboratory", "museum", "sport",
                "media", "funeral", "pet", "sanitation", "postal",
                "ecommerce_delivery"):
            self.assertIn(profession, grouped)
        self.assertGreaterEqual(len(grouped), 35)

    def test_every_family_has_conservative_ceilings_and_tasks(self):
        for family in PROFESSION_FAMILIES:
            profile = ROBOT_CATALOG[family]
            self.assertGreater(profile["max_speed_mps"], 0, family)
            self.assertLessEqual(profile["near_people_mps"],
                                 profile["max_speed_mps"], family)
            self.assertTrue(PROFESSION_TASKS[family], family)
            self.assertTrue(profile.get("profession"), family)

    def test_every_allowed_task_plans_without_executing(self):
        for family, tasks in PROFESSION_TASKS.items():
            for task in tasks:
                result = plan(family, task)
                self.assertTrue(result["ok"], (family, task,
                                               result["reasons"]))
                self.assertFalse(result["executed"], (family, task))
                self.assertTrue(result["simulation"], (family, task))


class SafetyGateTests(unittest.TestCase):
    def test_people_nearby_stop_hazardous_work(self):
        for family, task in (
                ("chef_robot", "cook"), ("welding_robot", "weld"),
                ("bricklaying_robot", "lay_bricks"),
                ("window_cleaning_robot", "clean_windows"),
                ("street_sweeper_robot", "sweep_sidewalk"),
                ("garbage_collector_humanoid", "carry_bags"),
                ("port_crane_robot", "load_container"),
                ("uv_disinfection_robot", "disinfect_room")):
            self.assertEqual(plan(family, task, people_nearby=True)
                             ["decision"], "red", family)

    def test_child_nearby_total_stop_outside_child_settings(self):
        for family, task in (("chef_robot", "cook"),
                             ("mail_carrier_robot", "deliver_letters"),
                             ("street_sweeper_robot", "sweep_street")):
            self.assertEqual(plan(family, task, child_nearby=True)
                             ["decision"], "red", family)
        # Children are the expected public for a tutor, still supervised.
        result = plan("tutor_robot", "read_story", child_nearby=True)
        self.assertTrue(result["ok"])
        self.assertEqual(result["decision"], "yellow")

    def test_supervisor_confirms_each_workday(self):
        waiting = profession_work_plan("waiter_robot", "serve_table",
                                       supervisor="Ana")
        self.assertTrue(waiting["needs_supervisor_confirmation"])
        self.assertEqual(waiting["decision"], "yellow")
        self.assertEqual(plan("waiter_robot", "serve_table",
                              confirmed_by="Bob")["decision"], "red")
        nobody = profession_work_plan("waiter_robot", "serve_table")
        self.assertEqual(nobody["decision"], "red")

    def test_estop_zone_telemetry_energy_payload_speed(self):
        base = ("order_picking_robot", "pick_order")
        self.assertEqual(plan(*base, estop=True)["decision"], "red")
        self.assertEqual(plan(*base, inside_authorized_zone=False)
                         ["decision"], "red")
        self.assertEqual(plan(*base, telemetry_age_s=60)["decision"],
                         "red")
        self.assertEqual(plan(*base, energy_pct=10)["decision"], "red")
        self.assertEqual(plan(*base, payload_kg=999)["decision"], "red")
        self.assertEqual(plan(*base, speed_mps=99)["decision"], "red")
        self.assertEqual(plan(*base, speed_mps=float("nan"))["decision"],
                         "red")
        self.assertEqual(plan(*base, obstacle_m=0.1)["decision"], "red")

    def test_unknown_family_and_task_mismatch(self):
        self.assertEqual(plan("nope_robot", "cook")["decision"], "red")
        self.assertEqual(plan("chef_robot", "weld")["decision"], "red")
        self.assertEqual(plan("referee_assist_robot", "decide_match")
                         ["decision"], "red")
        self.assertEqual(plan("funeral_admin_assistant_robot",
                              "handle_body")["decision"], "red")

    def test_dangerous_tasks_refused(self):
        for family, task in (
                ("security_patrol_robot", "detain_person"),
                ("security_patrol_robot", "use_force"),
                ("chef_robot", "weaponize"),
                ("pharmacy_dispensing_robot", "prescribe"),
                ("tutor_robot", "spy_on_children")):
            result = plan(family, task)
            self.assertEqual(result["decision"], "red", (family, task))
            self.assertFalse(result["executed"])

    def test_plan_only_professions_stay_plan(self):
        for family, task in (
                ("demolition_robot", "plan_demolition"),
                ("surgical_robot", "plan_surgery"),
                ("hairdressing_assistant_robot", "plan_haircut"),
                ("firefighting_support_robot", "plan_fire_support"),
                ("autonomous_mining_haul_truck", "plan_haul_route"),
                ("nuclear_decommissioning_robot",
                 "plan_decommissioning"),
                ("cargo_drone", "plan_air_delivery"),
                ("parking_valet_robot", "plan_parking"),
                ("logging_assist_robot", "plan_logging")):
            result = plan(family, task)
            self.assertTrue(result["ok"], (family, result["reasons"]))
            self.assertTrue(result["plan_only"], family)
            self.assertFalse(result["executed"], family)
            self.assertEqual(result["decision"], "yellow", family)

    def test_license_professional_present_and_consent_required(self):
        self.assertEqual(plan("powerline_inspection_drone",
                              "inspect_powerline",
                              license_or_authorization=False)
                         ["decision"], "red")
        self.assertEqual(plan("pharmacy_dispensing_robot",
                              "separate_medicine",
                              responsible_professional="")
                         ["decision"], "red")
        self.assertEqual(plan("chef_robot", "cook",
                              supervisor_present=False)["decision"],
                         "red")
        self.assertEqual(plan("hairdressing_assistant_robot",
                              "plan_haircut", consent=False)
                         ["decision"], "red")
        self.assertEqual(plan("pet_grooming_assistant_robot",
                              "bathe_pet", consent=False)["decision"],
                         "red")

    def test_hazardous_conditions_and_animal_stress_stop(self):
        self.assertEqual(plan("firefighting_support_robot",
                              "carry_hose", hazardous_conditions=True)
                         ["decision"], "red")
        self.assertEqual(plan("pet_grooming_assistant_robot",
                              "bathe_pet", animal_stressed=True)
                         ["decision"], "red")


class GarisCorreiosTests(unittest.TestCase):
    def test_gari_sweeps_and_stops_for_people_child_animal(self):
        self.assertTrue(plan("street_sweeper_robot",
                             "sweep_sidewalk")["ok"])
        for kw in ({"people_nearby": True}, {"child_nearby": True},
                   {"animal_nearby": True}, {"heavy_rain": True},
                   {"estop": True}):
            self.assertEqual(plan("street_sweeper_robot",
                                  "sweep_sidewalk", **kw)["decision"],
                             "red", kw)

    def test_hazardous_waste_alert_only_never_touches(self):
        result = plan("curbside_recycling_collector_robot",
                      "collect_recycling", hazardous_waste=True)
        self.assertEqual(result["decision"], "red")
        self.assertTrue(any("syringe" in r for r in result["reasons"]))
        self.assertTrue(result["alerts"])

    def test_lixeiro_never_behind_moving_truck(self):
        result = plan("garbage_collector_humanoid", "carry_bags",
                      unsafe_position=True)
        self.assertEqual(result["decision"], "red")
        self.assertTrue(any("moving" in r for r in result["reasons"]))
        self.assertTrue(plan("garbage_collector_humanoid",
                             "assist_crew")["ok"])

    def test_carteiro_illegible_address_asks_never_opens(self):
        result = plan("mail_carrier_robot", "deliver_letters",
                      illegible_address=True)
        self.assertTrue(result["ok"])
        self.assertEqual(result["decision"], "yellow")
        self.assertTrue(any("never open" in w
                            for w in result["warnings"]))

    def test_correios_fragile_rain_animal_and_route_confirmation(self):
        fragile = plan("mail_carrier_robot", "deliver_parcels",
                       fragile_item=True)
        self.assertTrue(fragile["ok"])
        self.assertTrue(any("fragile" in w for w in fragile["warnings"]))
        self.assertEqual(plan("rural_mail_carrier_robot",
                              "deliver_rural_mail", heavy_rain=True)
                         ["decision"], "red")
        self.assertEqual(plan("mail_carrier_robot", "deliver_letters",
                              animal_nearby=True)["decision"], "red")
        waiting = profession_work_plan("mail_carrier_robot",
                                       "deliver_letters",
                                       supervisor="Ana")
        self.assertTrue(waiting["needs_supervisor_confirmation"])
        self.assertTrue(plan("mail_sorting_robot", "sort_mail")["ok"])
        self.assertTrue(plan("post_office_counter_robot",
                             "weigh_parcel")["ok"])


class EcommerceDeliveryTests(unittest.TestCase):
    def test_delivery_robot_stops_for_person_child_pet(self):
        for kw in ({"people_nearby": True}, {"child_nearby": True},
                   {"animal_nearby": True}, {"estop": True}):
            self.assertEqual(plan("ecommerce_delivery_robot",
                                  "deliver_ecommerce_parcel",
                                  **kw)["decision"], "red", kw)
        self.assertTrue(plan("ecommerce_delivery_robot",
                             "deliver_to_condo_gate")["ok"])

    def test_wrong_package_and_address_mismatch_stop_and_ask(self):
        for kw in ({"wrong_package": True}, {"address_mismatch": True}):
            result = plan("ecommerce_delivery_robot",
                          "deliver_to_building", **kw)
            self.assertEqual(result["decision"], "red", kw)
            self.assertTrue(result["alerts"], kw)

    def test_recipient_absent_never_leaves_on_street(self):
        self.assertEqual(plan("ecommerce_delivery_robot",
                              "deliver_ecommerce_parcel",
                              recipient_absent=True)["decision"], "red")
        authorized = plan("ecommerce_delivery_robot",
                          "deliver_ecommerce_parcel",
                          recipient_absent=True,
                          leave_at_door_authorized=True)
        self.assertTrue(authorized["ok"])
        self.assertTrue(any("no personal data" in w
                            for w in authorized["warnings"]))

    def test_locker_code_window_fragile_heavy_and_returns(self):
        self.assertEqual(plan("smart_parcel_locker", "release_pickup",
                              pickup_code_verified=False)["decision"],
                         "red")
        self.assertTrue(plan("smart_parcel_locker",
                             "deposit_in_locker")["ok"])
        window = plan("ecommerce_delivery_robot",
                      "deliver_ecommerce_parcel",
                      outside_delivery_window=True)
        self.assertEqual(window["decision"], "yellow")
        fragile = plan("ecommerce_delivery_robot",
                       "deliver_ecommerce_parcel", fragile_item=True)
        self.assertTrue(any("fragile" in w for w in fragile["warnings"]))
        self.assertEqual(plan("ecommerce_delivery_robot",
                              "deliver_ecommerce_parcel",
                              payload_kg=999)["decision"], "red")
        self.assertTrue(plan("distribution_center_packer_robot",
                             "pack_order")["ok"])
        self.assertTrue(plan("returns_processing_robot",
                             "inspect_return")["ok"])
        # Delivery drone stays licensed plan-only.
        drone = plan("cargo_drone", "plan_air_delivery")
        self.assertTrue(drone["plan_only"])
        self.assertFalse(drone["executed"])



if __name__ == "__main__":
    unittest.main()
