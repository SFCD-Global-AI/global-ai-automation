"""Demo: Tool libraries testable categories (plan/simulation only)."""
import json
import automation_tool_libraries as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.tool_libraries_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
