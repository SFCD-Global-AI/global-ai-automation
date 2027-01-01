"""Demo: Break tests fuzz labels (plan/simulation)."""
import json
import automation_break_tests_fuzz_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.break_tests_fuzz_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
