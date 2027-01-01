"""Demo: Urban river cleanup robots (simulation/shadow)."""
import json
import automation_urban_river_cleanup_robots as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.urban_river_cleanup_robots_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
