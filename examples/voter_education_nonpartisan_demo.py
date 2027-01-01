"""Demo: Voter education (nonpartisan) (plan/simulation)."""
import json
import automation_voter_education_nonpartisan as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.voter_education_nonpartisan_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
