"""Demo: Salt marsh reserve depth (plan/simulation)."""
import json
import automation_salt_marsh_reserve_depth as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.salt_marsh_reserve_depth_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
