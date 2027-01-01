"""Demo: Civic services navigation (plan/simulation)."""
import json
import automation_civic_services_navigation as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.civic_services_navigation_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
