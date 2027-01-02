"""Demo: Manufacturer emergency-stop guide (plan/simulation)."""
import json
import automation_manufacturer_emergency_stop_guide as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.manufacturer_emergency_stop_guide_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
