"""Demo: Translation feedback templates (plan/simulation)."""
import json
import automation_translation_feedback_templates as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.translation_feedback_templates_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
