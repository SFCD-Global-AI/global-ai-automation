"""Demo: Real-test return and feedback form pack (plan/simulation)."""
import json
import automation_feedback_return_pack as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.feedback_return_pack_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
