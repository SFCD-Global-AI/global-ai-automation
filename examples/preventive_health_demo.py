"""Demo: Preventive health testable categories (plan/simulation only)."""
import json
import automation_preventive_health as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.preventive_health_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
