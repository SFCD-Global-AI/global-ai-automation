"""Demo: Security consent audit labels (plan/simulation)."""
import json
import automation_security_consent_audit_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.security_consent_audit_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
