"""Demo: Low-resource language packets (plan/simulation)."""
import json
import automation_low_resource_language_packets as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.low_resource_language_packets_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
