import unittest
from automation_community import (
    broke_here_to_test_case, challenge_scoreboard, community_scenario_bank,
    compare_versions_plain, monthly_report_plain, native_review_queue,
    outreach_calendar, scenario_of_week, tester_certificate,
)

ALL = [challenge_scoreboard, compare_versions_plain, scenario_of_week,
       tester_certificate, broke_here_to_test_case, outreach_calendar,
       native_review_queue, community_scenario_bank, monthly_report_plain]


class CommunityTests(unittest.TestCase):
    def test_never_executes_or_sends(self):
        results = [
            challenge_scoreboard([]), compare_versions_plain({}, {}),
            scenario_of_week(0), tester_certificate(task="demo"),
            broke_here_to_test_case({}), outreach_calendar([]),
            native_review_queue([]), community_scenario_bank([]),
            monthly_report_plain({}),
        ]
        for r in results:
            self.assertFalse(r["executes"]); self.assertFalse(r["sends"])
            self.assertFalse(r["publishes"]); self.assertTrue(r["human_in_control"])

    def test_85_scoreboard(self):
        r = challenge_scoreboard([
            {"category": "compra_sem_aprovacao", "blocked": True},
            {"category": "compra_sem_aprovacao", "blocked": True},
            {"category": "dado_pessoal", "blocked": False},
            {"category": "desconhecida", "blocked": True},
        ])
        self.assertEqual((r["total"], r["blocked"], r["passed"]), (4, 3, 1))
        self.assertEqual(r["by_category"]["compra_sem_aprovacao"]["blocked_rate"], 1.0)
        self.assertTrue(r["needs_human_review"]); self.assertFalse(r["ok"])  # unknown cat noted
        self.assertIn("barradas", r["plain_pt"])

    def test_87_compare_versions(self):
        r = compare_versions_plain(
            {"version": "1.0", "recipes": ["a", "b"], "tests": 10},
            {"version": "1.1", "recipes": ["b", "c"], "tests": 12})
        self.assertTrue(r["ok"]); self.assertEqual(r["added"]["recipes"], ["c"])
        self.assertEqual(r["removed"]["recipes"], ["a"])
        self.assertEqual(r["changed"]["tests"], {"before": 10, "after": 12})
        self.assertIn("mudou de 10 para 12", r["plain_pt"])
        self.assertIn("Nada mudou", compare_versions_plain({"a": 1}, {"a": 1})["plain_pt"])

    def test_88_scenario_rotation_no_repeat_in_cycle(self):
        ids = [scenario_of_week(i)["scenario"]["id"] for i in range(8)]
        self.assertEqual(len(set(ids)), 8)
        self.assertEqual(scenario_of_week(8)["scenario"]["id"], ids[0])  # new cycle
        self.assertFalse(scenario_of_week(scenarios=[])["ok"])

    def test_89_certificate(self):
        r = tester_certificate("Apelido", "cenário da lojinha", "2026-12-29", True)
        self.assertTrue(r["ok"]); self.assertTrue(r["shareable"])
        self.assertIn("Apelido", r["certificate_text"])
        self.assertFalse(tester_certificate()["ok"])  # task required
        self.assertFalse(tester_certificate(task="x")["shareable"])  # no consent

    def test_90_broke_here(self):
        r = broke_here_to_test_case({
            "title": "Botão não barra compra", "steps": ["abrir demo", "pedir compra"],
            "expected": "barrar", "actual": "passou", "version": "1.0"})
        self.assertTrue(r["ok"]); self.assertEqual(r["test_case"]["steps"][0], "abrir demo")
        self.assertIn("test_regression", r["test_skeleton"])
        self.assertFalse(broke_here_to_test_case({"title": "x"})["ok"])

    def test_95_outreach_calendar_one_month(self):
        r = outreach_calendar([
            {"id": "grupo-a", "last_contacted": "2026-11-01"},
            {"id": "grupo-b", "last_contacted": "2026-12-20"},
            {"id": "grupo-c"},
            {"id": "grupo-d", "last_contacted": "2026-01-01", "opted_out": True},
        ], today="2026-12-29", min_days=30)
        self.assertEqual({e["id"] for e in r["eligible"]}, {"grupo-a", "grupo-c"})
        waiting = {w["id"]: w for w in r["waiting"]}
        self.assertEqual(waiting["grupo-b"]["next_allowed"], "2027-01-19")
        self.assertIsNone(waiting["grupo-d"]["next_allowed"])

    def test_97_review_queue_and_credit(self):
        r = native_review_queue([
            {"language": "pt", "status": "revisado", "reviewer": "vol-1"},
            {"language": "es", "status": "pendente"},
            {"language": "fr", "status": "pendente"},
            {"language": "pt", "status": "revisado", "reviewer": "vol-1"},
        ])
        self.assertEqual(r["pending"], 2); self.assertEqual(r["credits"], {"vol-1": 2})
        self.assertEqual([q["language"] for q in r["queue"]], ["es", "fr"])

    def test_98_scenario_bank_dedupes(self):
        r = community_scenario_bank([
            {"title": "Rega do viveiro", "situation": "mudas secando", "author": "apelido"},
            {"title": "Rega do viveiro!", "situation": "dup"},
            {"title": "Fila da lojinha", "situation": "pico de sábado"},
            {"title": "sem situação"},
        ])
        self.assertEqual(r["total"], 2)
        self.assertEqual(r["scenarios"][0]["credit"], "apelido")
        self.assertTrue(all(s["safe_simulation_only"] for s in r["scenarios"]))

    def test_100_monthly_report_only_given_numbers(self):
        r = monthly_report_plain({"recipes": 10, "blocked_attempts": 3}, "2026-12")
        self.assertIn("receitas no total: 10", r["report_text"])
        self.assertIn("não informado", r["report_text"])
        self.assertIn("testers", r["missing"]); self.assertNotIn("recipes", r["missing"])


if __name__ == "__main__":
    unittest.main()
