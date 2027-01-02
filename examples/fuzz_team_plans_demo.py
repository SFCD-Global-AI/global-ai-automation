"""Demo: Fuzz team plans (plan/simulation)."""
import json
import automation_fuzz_team_plans as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.fuzz_team_plans_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
