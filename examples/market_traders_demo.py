"""Demo: Market traders (plan/simulation)."""
import json
import automation_market_traders as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.market_traders_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
