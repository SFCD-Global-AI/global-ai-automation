"""Delivery + logistics robots demo (plan/simulation only)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import automation_delivery_logistics_robots as dl

def main():
    plan = dl._sample_delivery_logistics()
    print(json.dumps({"system": plan["system"], "scope": "warehouse picking plan; sealed parcels; pedestrian first", "team_plan_level": plan["level"], "order": plan["order"], "professional_tasks": plan["professional_tasks"], "simulation_events": dl.delivery_logistics_simulation_plan(plan, events=[{"label":"pedestre","kind":"pedestrian_close"}])["events"], "self_check": dl.run_all_tests(), "note": "planning/simulation only; no parcel opened, no home entered, no drone flown"}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
