"""Demo: Mining towns safety labels (plan/simulation)."""
import json
import automation_mining_towns_safety_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.mining_towns_safety_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
