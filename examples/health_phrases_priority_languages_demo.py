"""Demo: Health phrases priority languages (plan/simulation)."""
import json
import automation_health_phrases_priority_languages as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.health_phrases_priority_languages_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
