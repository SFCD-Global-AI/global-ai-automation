"""Demo: Sector guide: library (plan/simulation)."""
import json
import automation_sector_guide_library as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.sector_guide_library_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
