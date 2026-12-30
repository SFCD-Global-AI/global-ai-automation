"""Manufacturer conformance kit demo: checklist + fault simulation.

Offline and shadow-only: nothing connects, sends or moves.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import automation_conformance_kit as kit

if __name__ == "__main__":
    profile = {
        "manufacturer": "Example Robotics", "model": "Helper-1",
        "supervisor_name": "Pilot Supervisor",
        "physical_estop": True, "shadow_only": True,
        "peaceful_use_attested": True,
        "certified_adapter_owns_motion": True,
        "people_sensor": True, "audit_log": True,
        "limits": {"max_linear_mps": 0.5},
        "telemetry_fields": ["age_seconds", "battery_percent",
                             "person_nearby", "estop_pressed"],
    }
    print(json.dumps({
        "checklist_report":
            kit.evaluate_submission(profile)["report"],
        "fault_simulation": kit.run_fault_simulation()["report"],
    }, ensure_ascii=False, indent=2))
