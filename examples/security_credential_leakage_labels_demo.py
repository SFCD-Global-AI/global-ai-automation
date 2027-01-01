"""Demo: Security secret leakage labels (plan/simulation)."""
import json
import automation_security_credential_leakage_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.security_credential_leakage_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
