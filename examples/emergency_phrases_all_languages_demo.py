"""Demo: Emergency phrases all languages (plan/simulation)."""
import json
import automation_emergency_phrases_all_languages as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.emergency_phrases_all_languages_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
