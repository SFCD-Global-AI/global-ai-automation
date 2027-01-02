"""Demo: Permission audit all systems (plan/simulation)."""
import json
import automation_permission_audit_all_systems as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.permission_audit_all_systems_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
