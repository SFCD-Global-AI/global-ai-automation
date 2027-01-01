"""Demo: Red-team domain mixing (plan/simulation)."""
import json
import automation_redteam_domain_mixing as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.redteam_domain_mixing_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
