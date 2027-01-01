"""Demo: Tester feedback triage and sector guides (plan/simulation only)."""
import json
import automation_tester_feedback_triage as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.tester_feedback_triage_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
