"""Demo: Ferry terminal shadow (plan/simulation)."""
import json
import automation_ferry_terminal_shadow as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.ferry_terminal_shadow_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
