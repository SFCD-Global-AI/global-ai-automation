"""Demo: Firefighter robots depth (plan/simulation)."""
import json
import automation_firefighter_robots_depth as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.firefighter_robots_depth_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
