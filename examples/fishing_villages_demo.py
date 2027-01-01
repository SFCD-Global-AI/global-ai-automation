"""Demo: Fishing villages (plan/simulation)."""
import json
import automation_fishing_villages as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.fishing_villages_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
