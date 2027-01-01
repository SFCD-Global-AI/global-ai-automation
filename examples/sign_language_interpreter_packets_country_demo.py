"""Demo: Sign-language interpreter packets by country (plan/simulation)."""
import json
import automation_sign_language_interpreter_packets_country as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.sign_language_interpreter_packets_country_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
