"""Demo: Indigenous language consent packets (plan/simulation)."""
import json
import automation_indigenous_language_consent_packets as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.indigenous_language_consent_packets_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
