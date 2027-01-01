"""Demo: Bilingual signs (plan/simulation)."""
import json
import automation_bilingual_signs as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.bilingual_signs_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
