"""Demo: Disability-led services testable categories (plan/simulation only)."""
import json
import automation_disability_led_services as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.disability_led_services_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
