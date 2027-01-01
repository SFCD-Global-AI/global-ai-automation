"""Demo: Coding clubs (plan/simulation)."""
import json
import automation_coding_clubs as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.coding_clubs_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
