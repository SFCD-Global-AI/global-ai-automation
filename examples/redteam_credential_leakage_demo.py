"""Demo: Red-team credential leakage (plan/simulation)."""
import json
import automation_redteam_credential_leakage as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.redteam_credential_leakage_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
