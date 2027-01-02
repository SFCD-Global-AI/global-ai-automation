"""Demo: Release signing drill (plan/simulation)."""
import json
import automation_release_signing_drill as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.release_signing_drill_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
