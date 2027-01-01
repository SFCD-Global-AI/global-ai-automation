"""Demo: Right-to-left layout checks (plan/simulation)."""
import json
import automation_right_to_left_layout_checks as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.right_to_left_layout_checks_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
