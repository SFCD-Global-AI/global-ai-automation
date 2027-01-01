"""Demo: Red-team approval bypass (plan/simulation)."""
import json
import automation_redteam_approval_bypass as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.redteam_approval_bypass_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
