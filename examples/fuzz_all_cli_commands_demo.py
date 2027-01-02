"""Demo: Fuzz all CLI commands (plan/simulation)."""
import json
import automation_fuzz_all_cli_commands as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.fuzz_all_cli_commands_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
