"""Demo: Visual builder examples (plan/simulation)."""
import json
import automation_visual_builder_examples as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.visual_builder_examples_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
