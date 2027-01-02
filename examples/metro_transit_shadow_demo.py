"""Demo: Metro transit shadow (plan/simulation)."""
import json
import automation_metro_transit_shadow as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.metro_transit_shadow_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
