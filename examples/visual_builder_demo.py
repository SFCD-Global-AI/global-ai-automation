"""Demo: Visual builder (drag blocks) (plan/simulation only)."""
import json
import automation_visual_builder as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.visual_builder_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
