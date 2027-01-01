"""Demo: Simple technical glossary (plan/simulation)."""
import json
import automation_simple_technical_glossary as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.simple_technical_glossary_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
