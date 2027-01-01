"""Demo: Phrase packs remaining languages (plan/simulation)."""
import json
import automation_phrase_packs_remaining_languages as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.phrase_packs_remaining_languages_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
