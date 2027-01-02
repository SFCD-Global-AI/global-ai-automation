"""Demo: Fuzz safety gates (plan/simulation)."""
import json
import automation_fuzz_safety_gates as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.fuzz_safety_gates_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
