"""Demo: Native review quality checklist (plan/simulation)."""
import json
import automation_native_review_quality_checklist as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.native_review_quality_checklist_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
