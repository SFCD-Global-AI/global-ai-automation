"""Demo: Emergency phrases by country (plan/simulation)."""
import json
import automation_emergency_phrases_country as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.emergency_phrases_country_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
