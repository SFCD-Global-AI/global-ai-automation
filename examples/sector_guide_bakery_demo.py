"""Demo: Sector guide: bakery (plan/simulation)."""
import json
import automation_sector_guide_bakery as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.sector_guide_bakery_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
