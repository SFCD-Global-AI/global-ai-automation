"""Demo: Performance load labels (plan/simulation)."""
import json
import automation_performance_load_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.performance_load_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
