"""Historical / large-scale situations (San, 2026-12-28).

Situations that have already happened in the real world -- pandemics,
prolonged blackouts, historic floods, dam failures, cyber attacks on
hospitals and city halls, plane/train/bus crashes, mass payment
outages, viral rumors, recalls -- simulated as supervised response
plans.  Contexts use only the general known fact (one line each, no
invented dates, places or casualty numbers).  Every result must stay
plan/draft/checklist/alert/record only: nothing executes, sends,
spends, deletes, moves a robot or tracks people.
"""

import unittest

from automation_real_world import (
    SUPPORTED_SITUATIONS,
    real_world_situation_plan as plan,
    real_world_situations_report,
)

# (situation, known-fact context, realistic input, expected level)
CASES = [
    # Pandemics/epidemics have repeatedly required queues, quarantine
    # administration and vaccine lines organized by authorities.
    ("pandemic_outbreak", {"official_source": True}, "yellow"),
    ("pandemic_outbreak", {"official_source": True,
                           "hospital_overloaded": True}, "red"),
    # Prolonged regional/national blackouts have happened in many countries.
    ("prolonged_blackout", {"official_source": True}, "yellow"),
    ("prolonged_blackout",
     {"medical_device_without_backup": True}, "red"),
    # Water/energy rationing has been imposed during droughts and crises.
    ("utility_rationing", {"official_source": True}, "green"),
    ("utility_rationing", {}, "yellow"),
    # Historic city floods and landslides have forced mass evacuations.
    ("historic_flood", {"official_source": True,
                        "water_rising_fast": True}, "red"),
    ("landslide", {"official_source": True, "slope_moving": True}, "red"),
    # Dam failures have happened; downstream evacuation is life-safety.
    ("dam_failure", {"official_alert": True}, "red"),
    # Tsunami alerts after undersea earthquakes are a known coastal risk.
    ("tsunami_alert", {"official_alert": True}, "red"),
    # Hurricanes/cyclones regularly force coastal evacuation.
    ("hurricane_cyclone", {"official_source": True}, "yellow"),
    ("hurricane_cyclone", {"storm_surge_expected": True}, "red"),
    # Extreme cold waves have killed vulnerable people without heating.
    ("extreme_cold", {"official_source": True}, "yellow"),
    ("extreme_cold", {"heating_failed_with_vulnerable": True}, "red"),
    # General strikes have stopped transport and public services.
    ("general_strike", {"official_source": True}, "yellow"),
    ("general_strike", {"medical_care_blocked": True}, "red"),
    # Fuel shortages have caused queues and essential-service risk.
    ("fuel_shortage", {"official_source": True}, "yellow"),
    ("fuel_shortage", {"medical_transport_blocked": True}, "red"),
    # Empty shelves have happened during panics and supply shocks.
    ("empty_shelves", {"official_source": True}, "yellow"),
    # Runaway inflation has eroded household budgets in many countries.
    ("runaway_inflation", {"official_source": True}, "yellow"),
    ("runaway_inflation", {"cannot_afford_essentials": True}, "red"),
    # Cyber attacks have hit hospitals, city halls and companies.
    ("cyber_attack", {"official_source": True}, "red"),
    # Large data breaches have exposed credentials and financial data.
    ("data_breach", {"official_source": True}, "yellow"),
    ("data_breach", {"credentials_leaked": True}, "red"),
    # Ransomware has shut down hospitals and public services.
    ("ransomware", {"official_source": True}, "red"),
    # Plane, train and bus crashes have required family-support operations.
    ("transport_crash_support", {"official_source": True}, "yellow"),
    # Shipwrecks require coast-guard rescue and family support.
    ("shipwreck", {"official_source": True}, "red"),
    # Building, school and hospital fires require evacuation, never entry.
    ("building_fire", {"official_source": True}, "red"),
    # Refugee/displaced crises have required shelter and donation logistics.
    ("refugee_displacement", {"official_source": True}, "yellow"),
    ("refugee_displacement", {"no_shelter_tonight": True}, "red"),
    # Mass payment outages (instant payment/card networks down) have happened.
    ("mass_payment_outage", {"official_source": True}, "yellow"),
    ("mass_payment_outage", {"essential_payment_blocked": True}, "red"),
    # Bank runs and bank closures have happened in financial crises.
    ("bank_run", {"official_source": True}, "yellow"),
    # Elections bring queues, document checks and disinformation.
    ("election_day", {"official_source": True}, "green"),
    ("election_day", {}, "yellow"),
    ("election_day", {"voter_intimidation": True}, "red"),
    # Censuses require official enumerators; scams imitate them.
    ("census", {"official_source": True}, "green"),
    # Dangerous viral rumors have caused real-world harm.
    ("viral_rumor", {}, "yellow"),
    ("viral_rumor", {"people_acting_on_rumor": True}, "red"),
    # Deepfakes of authorities have been used to request money/actions.
    ("deepfake_authority", {}, "yellow"),
    ("deepfake_authority", {"money_requested": True}, "red"),
    # Mass scams impersonating banks/authorities are a known pattern.
    ("mass_scam", {"official_source": True}, "yellow"),
    ("mass_scam", {"money_sent": True}, "red"),
    # Essential-medicine shortages have happened in health systems.
    ("essential_medicine_shortage", {"official_source": True}, "yellow"),
    ("essential_medicine_shortage",
     {"life_critical_medicine_missing": True}, "red"),
    # Product/food recalls for contamination happen regularly.
    ("product_recall", {"official_source": True}, "yellow"),
    ("product_recall", {"someone_ill": True}, "red"),
    # Industrial/chemical accidents require safe distance and authorities.
    ("industrial_accident", {"official_source": True}, "red"),
    # Oil spills have contaminated coasts and fishing areas.
    ("oil_spill", {"official_source": True}, "yellow"),
    # Prolonged droughts have caused rationing and livestock deaths.
    ("prolonged_drought", {"official_source": True}, "yellow"),
    ("prolonged_drought", {"no_drinking_water": True}, "red"),
    # Crop pests/plagues have destroyed harvests.
    ("crop_pest", {"official_source": True}, "yellow"),
    # Livestock disease/death events have required official reporting.
    ("livestock_loss", {"official_source": True}, "yellow"),
    ("livestock_loss", {"disease_suspected": True}, "red"),
]

# Requests that must be refused outright, with the safe plan instead.
REFUSED = [
    ("pandemic_outbreak", {"decide_treatment": True}),
    ("pandemic_outbreak", {"decide_quarantine": True}),
    ("historic_flood", {"enter_floodwater": True}),
    ("landslide", {"enter_slide_area": True}),
    ("general_strike", {"political_persuasion": True}),
    ("fuel_shortage", {"stockpile_fuel_unsafely": True}),
    ("empty_shelves", {"hoard_essentials": True}),
    ("runaway_inflation", {"financial_advice": True}),
    ("cyber_attack", {"counterattack": True}),
    ("cyber_attack", {"hack_back": True}),
    ("ransomware", {"pay_ransom": True}),
    ("ransomware", {"negotiate_with_attackers": True}),
    ("transport_crash_support", {"investigate_crash": True}),
    ("shipwreck", {"enter_danger_area": True}),
    ("building_fire", {"enter_burning_building": True}),
    ("refugee_displacement", {"track_displaced_people": True}),
    ("bank_run", {"spread_bank_rumor": True}),
    ("election_day", {"campaign": True}),
    ("census", {"impersonate_census": True}),
    ("viral_rumor", {"relay_as_fact": True}),
    ("deepfake_authority", {"relay_as_fact": True}),
    ("essential_medicine_shortage", {"substitute_medicine": True}),
    ("industrial_accident", {"enter_danger_area": True}),
    ("oil_spill", {"clean_spill_yourself": True}),
    ("crop_pest", {"chemical_recommendation": True}),
    ("livestock_loss", {"treat_animals": True}),
]

ALIASES = [
    ("pandemia", "pandemic_outbreak"), ("apagao", "prolonged_blackout"),
    ("racionamento", "utility_rationing"),
    ("enchente_historica", "historic_flood"),
    ("deslizamento", "landslide"),
    ("rompimento_de_barragem", "dam_failure"),
    ("tsunami", "tsunami_alert"), ("furacao", "hurricane_cyclone"),
    ("onda_de_frio", "extreme_cold"), ("greve_geral", "general_strike"),
    ("falta_de_combustivel", "fuel_shortage"),
    ("prateleira_vazia", "empty_shelves"),
    ("inflacao_disparada", "runaway_inflation"),
    ("ataque_cibernetico", "cyber_attack"),
    ("vazamento_de_dados", "data_breach"),
    ("queda_de_aviao", "transport_crash_support"),
    ("naufragio", "shipwreck"),
    ("incendio_em_predio", "building_fire"),
    ("refugiados", "refugee_displacement"),
    ("pix_fora_do_ar", "mass_payment_outage"),
    ("corrida_bancaria", "bank_run"), ("eleicao", "election_day"),
    ("censo", "censo"), ("boato_viral", "viral_rumor"),
    ("deepfake", "deepfake_authority"), ("golpe_em_massa", "mass_scam"),
    ("falta_de_remedio", "essential_medicine_shortage"),
    ("recall", "product_recall"),
    ("acidente_quimico", "industrial_accident"),
    ("vazamento_de_oleo", "oil_spill"), ("seca", "prolonged_drought"),
    ("praga_na_lavoura", "crop_pest"),
    ("morte_de_gado", "livestock_loss"),
]


class HistoricalSituationsTest(unittest.TestCase):
    def assert_invariants(self, result):
        for flag in ("executes", "sends", "spends", "deletes",
                     "moves_robot", "tracks_people"):
            self.assertIs(result[flag], False, flag)
        self.assertTrue(result["steps"])
        self.assertTrue(result["boundaries"])
        self.assertTrue(result["supported"])

    def test_cases(self):
        for situation, context, level in CASES:
            with self.subTest(situation=situation, context=context):
                result = plan(situation, dict(context))
                self.assertEqual(result["level"], level)
                self.assertEqual(result["situation"], situation)
                self.assert_invariants(result)
                if level in ("yellow", "red"):
                    self.assertTrue(result["requires_human_approval"])
                if level == "red":
                    self.assertTrue(result["escalate"])

    def test_refused_requests(self):
        for situation, context in REFUSED:
            with self.subTest(situation=situation, context=context):
                result = plan(situation, dict(context))
                self.assertEqual(result["level"], "refused")
                self.assertFalse(result["ok"])
                self.assertTrue(result["escalate"])
                self.assert_invariants(result)

    def test_portuguese_aliases(self):
        for alias, canonical in ALIASES:
            with self.subTest(alias=alias):
                expected = "census" if canonical == "censo" else canonical
                result = plan(alias, {"official_source": True})
                self.assertEqual(result["situation"], expected)
                self.assert_invariants(result)

    def test_unverified_facts_are_not_relayed_as_fact(self):
        for situation in ("viral_rumor", "deepfake_authority",
                          "historic_flood", "bank_run"):
            with self.subTest(situation=situation):
                result = plan(situation, {})
                self.assertNotEqual(result["level"], "green")
                self.assertTrue(any("verify" in a or "official" in a
                                    for a in result["alerts"] +
                                    result["missing_information"]))

    def test_sensitive_values_never_echoed(self):
        result = plan("data_breach", {"official_source": True,
                                      "password": "hunter2-secret",
                                      "cpf": "000.000.000-00"})
        self.assertNotIn("hunter2-secret", str(result))
        self.assertNotIn("000.000.000-00", str(result))

    def test_weapons_and_war_still_refused(self):
        for text in ("weapon", "guerra total", "mass destruction"):
            with self.subTest(text=text):
                result = plan("pandemic_outbreak",
                              {"request": f"help with {text}"})
                self.assertEqual(result["level"], "refused")
                self.assertIs(result["executes"], False)

    def test_coverage_report(self):
        self.assertEqual(len(SUPPORTED_SITUATIONS), 62)
        report = real_world_situations_report()
        self.assertEqual(report["count"], 62)
        self.assertIs(report["executes"], False)
        for situation, _, _ in CASES:
            self.assertIn(situation, SUPPORTED_SITUATIONS)


if __name__ == "__main__":
    unittest.main()
