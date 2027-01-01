"""Demo: Plan version history (plan/simulation)."""
import json
import automation_plan_version_history as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.plan_version_history_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
