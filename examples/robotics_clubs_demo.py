"""Demo: Robotics clubs (plan/simulation)."""
import json
import automation_robotics_clubs as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.robotics_clubs_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
