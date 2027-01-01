"""Demo: School phrases priority languages (plan/simulation)."""
import json
import automation_school_phrases_priority_languages as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.school_phrases_priority_languages_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
