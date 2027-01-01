"""Demo: Microcredit education (no lending) (plan/simulation)."""
import json
import automation_microcredit_education as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.microcredit_education_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
