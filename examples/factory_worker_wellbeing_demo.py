"""Demo: Factory worker wellbeing (plan/simulation)."""
import json
import automation_factory_worker_wellbeing as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.factory_worker_wellbeing_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
