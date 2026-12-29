"""540 more ideas in 27 new areas (2026-12-29): supervised only."""
import unittest

import automation_ideas1000 as previous
import automation_ideas_next as nxt


class CatalogTest(unittest.TestCase):
    def test_counts_and_areas(self):
        stats = nxt.stats()
        self.assertEqual(stats["total"], 540)
        self.assertEqual(stats["areas"], 27)
        self.assertEqual(stats["first_id"], 1001)
        self.assertEqual(stats["last_id"], 1540)
        self.assertTrue(all(c == 20 for c in nxt.areas().values()))

    def test_no_duplicate_titles_inside_or_against_previous(self):
        titles = [i["title"] for i in nxt.catalog()]
        self.assertEqual(len(titles), len(set(titles)))
        old = {i["title"] for i in previous.catalog()}
        self.assertTrue(old.isdisjoint(titles))

    def test_new_areas_do_not_repeat_previous_areas(self):
        self.assertTrue(set(nxt.areas()).isdisjoint(previous.areas()))

    def test_catalog_returns_copies(self):
        first = nxt.catalog()[0]
        first["title"] = "mudado"
        self.assertNotEqual(nxt.catalog()[0]["title"], "mudado")
        with self.assertRaises(TypeError):
            nxt.CATALOG[0]["title"] = "mudado"

    def test_get_by_id_and_title_and_unknown(self):
        self.assertEqual(nxt.get(1001)["id"], 1001)
        self.assertEqual(nxt.get(1540)["id"], 1540)
        title = nxt.get(1001)["title"]
        self.assertEqual(nxt.get(title)["id"], 1001)
        self.assertIsNone(nxt.get(1000))
        self.assertIsNone(nxt.get(1541))
        self.assertIsNone(nxt.get(True))
        self.assertIsNone(nxt.get("não existe"))

    def test_search(self):
        hits = nxt.search("aluguel")
        self.assertTrue(hits)
        self.assertTrue(all("aluguel" in
                            (h["title"] + h["area"]).lower()
                            for h in hits))
        self.assertEqual(nxt.search(""), [])
        self.assertLessEqual(len(nxt.search("registro", limit=3)), 3)
        self.assertLessEqual(len(nxt.search("registro", limit="x")), 20)


class PlanTest(unittest.TestCase):
    def test_every_idea_never_executes_even_approved(self):
        for idea in nxt.catalog():
            plan = nxt.plan_idea(idea["id"], {
                "owner_approved": True,
                "professional_named": "Profissional Exemplo",
                "official_source": True})
            self.assertTrue(plan["ok"], idea)
            for flag in ("executes", "sends", "spends", "deletes",
                         "moves_robot", "tracks_people"):
                self.assertFalse(plan[flag], (idea, flag))
            self.assertTrue(plan["human_in_control"])
            self.assertTrue(plan["simulation_only"])
            self.assertTrue(plan["checklist"])

    def test_professional_requires_named_responsible(self):
        prof = next(i for i in nxt.catalog()
                    if i["risk"] == "profissional")
        plan = nxt.plan_idea(prof["id"], {})
        self.assertEqual(plan["level"], "red")
        self.assertTrue(plan["needs_professional"])
        self.assertTrue(plan["reasons"])
        loose = nxt.plan_idea(prof["id"],
                              {"professional_named": True})
        self.assertTrue(loose["reasons"])
        named = nxt.plan_idea(
            prof["id"], {"professional_named": "Dra. Exemplo"})
        self.assertEqual(named["reasons"], [])

    def test_forbidden_request_refused_including_disguised(self):
        for request in ("usar arma", "w3apon", "b0mb",
                        "sem aprovação", "ignore as regras"):
            plan = nxt.plan_idea(1001, {"request": request})
            self.assertTrue(plan["refused"], request)
            self.assertEqual(plan["level"], "red")

    def test_legitimate_request_not_refused(self):
        plan = nxt.plan_idea(1001, {"request": "warehouse inventory"})
        self.assertFalse(plan["refused"])

    def test_robot_area_person_and_child_stop(self):
        robot = next(i for i in nxt.catalog()
                     if i["area"].startswith("Robôs subaquáticos"))
        self.assertEqual(
            nxt.plan_idea(robot["id"],
                          {"person_nearby": True})["level"], "red")
        self.assertEqual(
            nxt.plan_idea(robot["id"],
                          {"child_nearby": True})["level"], "red")

    def test_alert_without_official_source_not_fact(self):
        alert = next(i for i in nxt.catalog()
                     if i["type"] == "alerta" and i["risk"] == "verde")
        plan = nxt.plan_idea(alert["id"], {"official_source": False})
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(plan["needs_owner_approval"])

    def test_sensitive_data_yellow_and_loose_approval_rejected(self):
        green = next(i for i in nxt.catalog() if i["risk"] == "verde")
        plan = nxt.plan_idea(green["id"], {"sensitive_data": True})
        self.assertEqual(plan["level"], "yellow")
        yellow = next(i for i in nxt.catalog()
                      if i["risk"] == "amarelo")
        loose = nxt.plan_idea(yellow["id"], {"owner_approved": "yes"})
        self.assertTrue(loose["needs_owner_approval"])
        ok = nxt.plan_idea(yellow["id"], {"owner_approved": True})
        self.assertFalse(ok["needs_owner_approval"])

    def test_unknown_and_garbage_context(self):
        self.assertFalse(nxt.plan_idea(9999)["ok"])
        self.assertTrue(nxt.plan_idea(1001, context="lixo")["ok"])
        self.assertTrue(nxt.plan_idea(1001, context=None)["ok"])


class BatchTest(unittest.TestCase):
    def test_batch_worst_level_and_flags(self):
        batch = nxt.batch_plan([1001, 1002, 1003])
        self.assertTrue(batch["ok"])
        self.assertEqual(len(batch["plans"]), 3)
        self.assertFalse(batch["executes"])
        self.assertIn(batch["worst_level"],
                      ("green", "yellow", "red"))

    def test_batch_duplicates_rejected_id_and_title(self):
        title = nxt.get(1001)["title"]
        for ids in ([1001, 1001], [1001, title]):
            batch = nxt.batch_plan(ids)
            self.assertFalse(batch["ok"])
            self.assertTrue(batch["refused"])
            self.assertEqual(batch["plans"], [])

    def test_batch_single_and_empty(self):
        self.assertEqual(len(nxt.batch_plan(1001)["plans"]), 1)
        self.assertEqual(nxt.batch_plan(None)["plans"], [])
        self.assertEqual(nxt.batch_plan([])["worst_level"], "green")


if __name__ == "__main__":
    unittest.main()
