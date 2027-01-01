"""Demo: Full offline mode on phone (plan/simulation)."""
import json
import automation_offline_phone_base as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.offline_phone_base_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
