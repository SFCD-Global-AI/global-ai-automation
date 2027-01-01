"""Demo: Sports clubs (plan/simulation)."""
import json
import automation_sports_clubs as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.sports_clubs_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
