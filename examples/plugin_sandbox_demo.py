"""Demo: Plugin sandbox (plan/simulation only)."""
import json
import automation_plugin_sandbox as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.plugin_sandbox_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
