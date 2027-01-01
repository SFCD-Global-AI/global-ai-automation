"""Demo: Mobile library support (plan/simulation)."""
import json
import automation_mobile_library_support as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.mobile_library_support_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
