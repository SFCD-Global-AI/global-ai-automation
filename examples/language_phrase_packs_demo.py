"""Demo: Language phrase packs and review packets (plan/simulation only)."""
import json
import automation_language_phrase_packs as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.language_phrase_packs_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
