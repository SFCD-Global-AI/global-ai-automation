"""Demo: Sector test guides and manufacturer connection guide (plan/simulation only)."""
import json
import automation_sector_manufacturer_guides as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.sector_manufacturer_guides_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
