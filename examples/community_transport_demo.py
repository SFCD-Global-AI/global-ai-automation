"""Demo: Community transport testable categories (plan/simulation only)."""
import json
import automation_community_transport as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.community_transport_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
