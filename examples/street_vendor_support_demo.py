"""Demo: Street vendor support (plan/simulation)."""
import json
import automation_street_vendor_support as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.street_vendor_support_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
