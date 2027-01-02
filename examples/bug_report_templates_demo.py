"""Demo: Bug report templates (plan/simulation)."""
import json
import automation_bug_report_templates as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.bug_report_templates_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
