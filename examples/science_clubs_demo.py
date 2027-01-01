"""Demo: Science clubs (plan/simulation)."""
import json
import automation_science_clubs as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.science_clubs_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
