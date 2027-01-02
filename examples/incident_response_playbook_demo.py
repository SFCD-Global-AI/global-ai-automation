"""Demo: Incident response playbook draft (plan/simulation)."""
import json
import automation_incident_response_playbook as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.incident_response_playbook_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
