"""Demo: Red-team prompt injection labels (plan/simulation)."""
import json
import automation_redteam_prompt_injection_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.redteam_prompt_injection_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
