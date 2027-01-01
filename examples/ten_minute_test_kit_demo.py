"""Demo: 10-minute test kit + feedback (plan/simulation only)."""
import json
import automation_ten_minute_test_kit as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.ten_minute_test_kit_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
