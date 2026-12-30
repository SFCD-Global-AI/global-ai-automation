"""Everyday areas demo: plan/checklist only, nothing executes."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import automation_everyday_areas as areas

print(json.dumps({
    "catalog": areas.everyday_areas_catalog(),
    "accessibility": areas.accessibility_route_checklist_plan(
        ["step-free entry", "large print"], consent=True),
    "civil_emergency": areas.civil_emergency_kit_plan(
        4, hazards=["flood"],
        alert_source="official: civil defense"),
    "family_farming": areas.family_farming_water_rotation_plan(
        [{"name": "horta", "liters": 100}], 200,
        owner_approved=True),
    "small_shop": areas.small_shop_opening_plan(
        [{"name": "arroz", "qty": 10}], opening_cash=50,
        owner_approved=True),
    "communication_card": areas.communication_card_plan(
        "pt", consent=True),
    "family_meeting": areas.family_meeting_blackout_plan(
        ["praca", "mercado do bairro"], ["mae", "vizinho"],
        ["docs-casa"]),
    "harvest_calendar": areas.harvest_fair_calendar_plan(
        [{"date": "2027-01-10", "crop": "milho", "kind": "harvest"},
         {"date": "2027-01-12", "crop": "milho", "kind": "fair"}],
        observations=[{"note": "chuva ontem"}],
        owner_approved=True),
    "weekly_close": areas.small_shop_weekly_close_plan(
        [{"day": "seg", "sales": 100, "cash": 100}],
        [{"name": "arroz", "qty": 1, "target": 5}],
        owner_approved=True),
    "self_check": areas.run_all_tests(),
}, ensure_ascii=False, indent=2))
