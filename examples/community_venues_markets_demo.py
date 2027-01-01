"""Demo: Community venues and municipal markets (plan/simulation)."""
import json
import automation_community_venues_markets as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.community_venues_markets_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
