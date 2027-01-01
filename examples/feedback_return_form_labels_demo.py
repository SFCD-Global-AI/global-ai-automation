"""Demo: Feedback return form labels (plan/simulation)."""
import json
import automation_feedback_return_form_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.feedback_return_form_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
