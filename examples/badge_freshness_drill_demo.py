"""Demo: Badge freshness drill (plan/simulation)."""
import json
import automation_badge_freshness_drill as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.badge_freshness_drill_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
