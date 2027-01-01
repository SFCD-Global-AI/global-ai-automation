"""Demo: Water and sanitation at home testable categories (plan/simulation only)."""
import json
import automation_water_sanitation_home as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.water_sanitation_home_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
