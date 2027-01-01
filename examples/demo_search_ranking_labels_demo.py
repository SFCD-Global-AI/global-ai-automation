"""Demo: Demo search ranking labels (plan/simulation)."""
import json
import automation_demo_search_ranking_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.demo_search_ranking_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
