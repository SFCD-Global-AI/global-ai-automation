"""Demo: Rural transport (plan/simulation)."""
import json
import automation_rural_transport as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.rural_transport_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
