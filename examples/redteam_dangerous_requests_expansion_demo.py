"""Demo: Red-team dangerous requests expansion (plan/simulation)."""
import json
import automation_redteam_dangerous_requests_expansion as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.redteam_dangerous_requests_expansion_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
