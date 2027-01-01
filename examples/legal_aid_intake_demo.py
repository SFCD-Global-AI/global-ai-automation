"""Demo: Legal aid intake labels (plan/simulation)."""
import json
import automation_legal_aid_intake as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.legal_aid_intake_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
