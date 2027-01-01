"""Demo: Dialect notes collection (plan/simulation)."""
import json
import automation_dialect_notes_collection as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.dialect_notes_collection_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
