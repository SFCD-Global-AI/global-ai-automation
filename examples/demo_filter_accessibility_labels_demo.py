"""Demo: Demo filter accessibility labels (plan/simulation)."""
import json
import automation_demo_filter_accessibility_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.demo_filter_accessibility_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
