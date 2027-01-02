"""Demo: Classroom teacher robots depth (plan/simulation)."""
import json
import automation_classroom_teacher_depth as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.classroom_teacher_depth_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
