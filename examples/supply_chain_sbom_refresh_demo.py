"""Demo: Supply-chain SBOM refresh (plan/simulation)."""
import json
import automation_supply_chain_sbom_refresh as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.supply_chain_sbom_refresh_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
