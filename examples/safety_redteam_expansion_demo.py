"""Demo: Safety red-team expansion (plan/simulation only)."""
import json
import automation_safety_redteam_expansion as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.safety_redteam_expansion_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
