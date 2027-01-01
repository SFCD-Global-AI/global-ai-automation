"""Demo: Signable conformance report + SBOM (plan/simulation only)."""
import json
import automation_conformance_sbom as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.conformance_sbom_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
