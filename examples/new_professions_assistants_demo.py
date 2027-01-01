"""Demo: New professions assistants (plan/simulation)."""
import json
import automation_new_professions_assistants as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.new_professions_assistants_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
