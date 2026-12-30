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
    "self_check": areas.run_all_tests(),
}, ensure_ascii=False, indent=2))
