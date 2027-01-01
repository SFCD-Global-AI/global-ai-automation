"""Demo: Plan-B fallback test (plan/simulation)."""
import json
import automation_plan_b_fallback as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.plan_b_fallback_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
