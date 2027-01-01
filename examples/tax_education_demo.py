"""Demo: Tax education (no filing) (plan/simulation)."""
import json
import automation_tax_education as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.tax_education_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
