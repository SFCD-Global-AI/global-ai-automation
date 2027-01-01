"""Demo: Languages native review queue labels (plan/simulation)."""
import json
import automation_languages_native_review_queue_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.languages_native_review_queue_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
