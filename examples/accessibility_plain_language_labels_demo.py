"""Demo: Accessibility plain language labels (plan/simulation)."""
import json
import automation_accessibility_plain_language_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.accessibility_plain_language_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
