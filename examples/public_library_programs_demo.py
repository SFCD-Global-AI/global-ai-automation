"""Demo: Public library programs (plan/simulation)."""
import json
import automation_public_library_programs as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.public_library_programs_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
