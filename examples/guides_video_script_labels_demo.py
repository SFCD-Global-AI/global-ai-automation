"""Demo: Guides video script labels (plan/simulation)."""
import json
import automation_guides_video_script_labels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.guides_video_script_labels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
