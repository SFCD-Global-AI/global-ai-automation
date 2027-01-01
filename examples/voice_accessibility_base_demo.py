"""Demo: Voice accessibility base (plan/simulation)."""
import json
import automation_voice_accessibility_base as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.voice_accessibility_base_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
