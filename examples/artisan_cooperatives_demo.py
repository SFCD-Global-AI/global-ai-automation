"""Demo: Artisan cooperatives (plan/simulation)."""
import json
import automation_artisan_cooperatives as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.artisan_cooperatives_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
