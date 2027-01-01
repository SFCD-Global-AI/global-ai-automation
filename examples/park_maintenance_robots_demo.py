"""Demo: Park maintenance robots (simulation/shadow)."""
import json
import automation_park_maintenance_robots as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.park_maintenance_robots_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
