"""Demo: Code audit dependency labels (plan/simulation)."""
import json
import automation_code_audit_dependency_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.code_audit_dependency_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
