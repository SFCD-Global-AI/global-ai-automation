"""Demo: OPC UA / Modbus shadow adapters (plan/simulation only)."""
import json
import automation_industrial_shadow as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.industrial_shadow_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
