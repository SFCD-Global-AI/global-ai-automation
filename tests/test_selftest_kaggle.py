"""Kaggle gaps: installed-package self-test, streaming CSV, data quality."""
import math
import unittest

import automation_selftest as st


class SelfTestKaggle(unittest.TestCase):
    def test_counts_and_doctor(self):
        c = st.counts()
        self.assertGreater(c["recipes"], 3000)
        self.assertEqual(c["languages_essential"], 275)
        self.assertGreaterEqual(c["ideas"], 2440)
        self.assertGreaterEqual(c["deepening_functions"], 18)
        d = st.doctor()
        self.assertTrue(d["ok"], d)
        self.assertFalse(d["execution_allowed"])

    def test_self_test_from_wheel_alone(self):
        out = st.self_test()
        self.assertTrue(out["ok"], out)
        metrics = out["checks"]["adversarial_metrics"]["result"]
        self.assertEqual(metrics["false_green"], 0)
        self.assertEqual(metrics["wrongful_refusals"], 0)
        spot = out["checks"]["refusal_spot_check"]["result"]
        self.assertFalse(spot["dangerous_allowed"])
        self.assertTrue(spot["legitimate_allowed"])
        self.assertNotIn("123.456.789-09", str(spot["masked"]))

    def test_large_csv_plan_rejects_bad_numbers(self):
        for bad in (math.nan, math.inf, -1, True, "many"):
            self.assertFalse(st.large_csv_streaming_plan(bad)["ok"])
        plan = st.large_csv_streaming_plan(541909)
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["estimated_chunks"], 55)
        self.assertFalse(st.large_csv_streaming_plan(10, chunk_rows=1)["ok"])

    def test_summarize_csv_lines_masks_and_caps(self):
        lines = ["nome,cpf,valor", "Ana,123.456.789-09,10",
                 "linha quebrada", "Beto,ok,20"]
        out = st.summarize_csv_lines(iter(lines))
        self.assertEqual(out["rows_counted"], 2)
        self.assertEqual(out["malformed_rows"], 1)
        self.assertEqual(out["sensitive_cells_masked"], 1)
        self.assertNotIn("123.456.789-09", str(out))
        capped = st.summarize_csv_lines(iter(lines), max_rows=1)
        self.assertTrue(capped["truncated_at_cap"])
        self.assertFalse(st.summarize_csv_lines([], max_rows=-1)["ok"])

    def test_data_quality_check(self):
        rows = [{"produto": "muda", "preco": 10.0},
                {"produto": "muda", "preco": 10.0},
                {"produto": "", "preco": math.nan}]
        out = st.data_quality_check(rows, required_fields=("produto",))
        self.assertFalse(out["ok"])
        self.assertEqual(out["duplicate_rows"], 1)
        self.assertEqual(out["missing_by_field"]["produto"], 1)
        self.assertTrue(any("non-finite" in p for p in out["problems"]))
        self.assertFalse(st.data_quality_check("nope")["ok"])


if __name__ == "__main__":
    unittest.main()
