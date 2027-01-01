"""Demo: Mountain communities (plan/simulation)."""
import json
import automation_mountain_communities as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.mountain_communities_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
