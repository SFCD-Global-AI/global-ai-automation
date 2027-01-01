"""Demo: Export plan as PDF/print draft (plan/simulation)."""
import json
import automation_plan_export_print as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.plan_export_print_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
