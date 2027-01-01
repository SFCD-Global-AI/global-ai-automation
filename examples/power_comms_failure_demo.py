"""Demo: Power and communication failure simulation (plan/simulation)."""
import json
import automation_power_comms_failure as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.power_comms_failure_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
