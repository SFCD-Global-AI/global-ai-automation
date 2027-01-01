"""Demo: Nature clubs (plan/simulation)."""
import json
import automation_nature_clubs as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.nature_clubs_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
