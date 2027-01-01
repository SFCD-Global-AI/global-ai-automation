"""Demo: Translation dispute process (plan/simulation)."""
import json
import automation_translation_dispute_process as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.translation_dispute_process_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
