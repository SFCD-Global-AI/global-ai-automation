"""Demo: Sector guide: hospital logistics (plan/simulation)."""
import json
import automation_sector_guide_hospital_logistics as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.sector_guide_hospital_logistics_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
