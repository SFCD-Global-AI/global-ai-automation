"""Demo: Data minimization audit (plan/simulation)."""
import json
import automation_data_minimization_audit as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.data_minimization_audit_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
