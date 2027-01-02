"""Demo: Industrial boundary audit (plan/simulation)."""
import json
import automation_industrial_boundary_audit as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.industrial_boundary_audit_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
