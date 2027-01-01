"""Demo: Release signing and badge freshness (plan/simulation only)."""
import json
import automation_release_signing_badges as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.release_signing_badges_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
