"""Demo: Log privacy audit (plan/simulation)."""
import json
import automation_log_privacy_audit as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.log_privacy_audit_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
