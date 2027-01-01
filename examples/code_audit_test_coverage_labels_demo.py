"""Demo: Code audit test coverage labels (plan/simulation)."""
import json
import automation_code_audit_test_coverage_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.code_audit_test_coverage_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
