"""Demo: Condominiums and street markets (plan/simulation)."""
import json
import automation_condominiums_street_markets as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.condominiums_street_markets_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
