"""Demo: Security permission audit labels (plan/simulation)."""
import json
import automation_security_permission_audit_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.security_permission_audit_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
