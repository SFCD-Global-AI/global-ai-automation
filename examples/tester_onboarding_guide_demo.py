"""Demo: Tester onboarding guide (plan/simulation)."""
import json
import automation_tester_onboarding_guide as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.tester_onboarding_guide_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
