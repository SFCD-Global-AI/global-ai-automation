"""Demo: Demo PT/EN/ES parity (plan/simulation)."""
import json
import automation_demo_language_parity as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.demo_language_parity_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
