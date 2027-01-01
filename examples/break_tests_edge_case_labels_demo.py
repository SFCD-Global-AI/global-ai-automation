"""Demo: Break tests edge-case labels (plan/simulation)."""
import json
import automation_break_tests_edge_case_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.break_tests_edge_case_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
