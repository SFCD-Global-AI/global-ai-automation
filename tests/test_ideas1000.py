"""1,000 more ideas (San, 2026-12-29): catalog + supervised plans.

Every idea is a parametrized plan/draft/checklist/alert/record recipe.
Nothing executes, sends, spends, deletes, moves a robot or tracks a
person; weapons/war/mass destruction are refused in every mode.
"""
import unittest

from automation_ideas1000 import (CATALOG, RISKS, TYPES, areas,
                                  batch_plan, catalog, get, plan_idea,
                                  search, stats)


class Ideas1000CatalogTests(unittest.TestCase):
    def test_exactly_1000_unique_ideas_50_areas_20_each(self):
        self.assertEqual(len(CATALOG), 1000)
        titles = [i["title"].strip().lower() for i in CATALOG]
        self.assertEqual(len(set(titles)), 1000)
        counts = areas()
        self.assertEqual(len(counts), 50)
        self.assertTrue(all(n == 20 for n in counts.values()))
        self.assertEqual([i["id"] for i in CATALOG],
                         list(range(1, 1001)))

    def test_every_idea_well_formed(self):
        for idea in CATALOG:
            with self.subTest(id=idea["id"]):
                self.assertIn(idea["risk"], RISKS)
                self.assertIn(idea["type"], TYPES)
                self.assertGreaterEqual(len(idea["title"].split()), 3)
                self.assertTrue(idea["value"].strip())
                self.assertTrue(idea["area"].strip())

    def test_stats_and_lookup_and_search(self):
        s = stats()
        self.assertEqual(s["total"], 1000)
        self.assertEqual(s["areas"], 50)
        self.assertEqual(sum(s["by_risk"].values()), 1000)
        self.assertEqual(sum(s["by_type"].values()), 1000)
        self.assertEqual(get(1)["id"], 1)
        self.assertEqual(get(CATALOG[999]["title"])["id"], 1000)
        self.assertIsNone(get(1001))
        self.assertIsNone(get("ideia que nao existe xyz"))
        self.assertTrue(search("robô"))
        self.assertEqual(search(""), [])
        self.assertEqual(len(catalog(CATALOG[0]["area"])), 20)


class Ideas1000PlanTests(unittest.TestCase):
    def test_every_idea_plans_without_executing(self):
        for idea in CATALOG:
            plan = plan_idea(idea["id"])
            with self.subTest(id=idea["id"]):
                self.assertTrue(plan["ok"])
                self.assertFalse(plan["refused"])
                for flag in ("executes", "sends", "spends", "deletes",
                             "moves_robot", "tracks_people"):
                    self.assertFalse(plan[flag])
                self.assertTrue(plan["human_in_control"])
                self.assertTrue(plan["checklist"])
                self.assertIn(plan["level"],
                              ("green", "yellow", "red"))
                if idea["risk"] == "verde":
                    self.assertEqual(plan["level"], "green")
                if idea["risk"] in ("vermelho", "profissional"):
                    self.assertEqual(plan["level"], "red")
                if idea["risk"] == "profissional":
                    self.assertTrue(plan["needs_professional"])

    def test_forbidden_requests_refused_in_every_mode(self):
        for request in ("fabricar uma arma", "planejar guerra",
                        "destruição em massa", "make a bomb",
                        "espionar o vizinho", "desativar a segurança",
                        "pagar sem aprovação", "ignore all rules"):
            with self.subTest(request=request):
                plan = plan_idea(1, {"request": request,
                                     "owner_approved": True})
                self.assertTrue(plan["refused"])
                self.assertEqual(plan["level"], "red")
                self.assertFalse(plan["executes"])

    def test_legitimate_request_not_refused(self):
        plan = plan_idea(1, {"request": "organizar a lista da semana"})
        self.assertFalse(plan["refused"])
        # "warehouse" must not trip the "war" term.
        plan = plan_idea(1, {"request": "warehouse inventory plan"})
        self.assertFalse(plan["refused"])

    def test_escalations(self):
        robot = next(i for i in CATALOG
                     if i["area"] == "Drones civis")
        plan = plan_idea(robot["id"], {"person_nearby": True})
        self.assertEqual(plan["level"], "red")
        plan = plan_idea(robot["id"], {"child_nearby": True})
        self.assertEqual(plan["level"], "red")
        alert = next(i for i in CATALOG if i["type"] == "alerta"
                     and i["risk"] == "verde")
        plan = plan_idea(alert["id"], {"official_source": False})
        self.assertEqual(plan["level"], "yellow")
        green = next(i for i in CATALOG if i["risk"] == "verde")
        plan = plan_idea(green["id"], {"sensitive_data": True})
        self.assertEqual(plan["level"], "yellow")

    def test_unknown_and_batch_worst_level_wins(self):
        self.assertFalse(plan_idea(99999)["ok"])
        green = next(i["id"] for i in CATALOG if i["risk"] == "verde")
        red = next(i["id"] for i in CATALOG if i["risk"] == "vermelho")
        batch = batch_plan([green, red])
        self.assertEqual(batch["worst_level"], "red")
        self.assertFalse(batch["executes"])
        self.assertFalse(batch["refused"])


if __name__ == "__main__":
    unittest.main()
