"""Demo: Fuzzing and security audit for all robot systems (plan/simulation only)."""
import json
import automation_fuzz_security_audit as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.fuzz_security_audit_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
