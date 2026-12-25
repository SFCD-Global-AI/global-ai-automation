import unittest
from datetime import datetime

from automation_toolkit import (
    Task,
    checklist,
    content_changed,
    daily_briefing,
    extract_action_items,
    organize_files_plan,
    parse_reminder,
    plan_tasks,
    summarize_text,
)


class PlanTasksTests(unittest.TestCase):
    def test_priority_and_fit(self):
        tasks = [Task("email", 15, 2), Task("report", 60, 1), Task("gym", 45, 3)]
        plan = plan_tasks(tasks, 75)
        self.assertEqual(plan["selected"], ["report", "email"])
        self.assertEqual(plan["deferred"], ["gym"])
        self.assertEqual(plan["free_minutes"], 0)

    def test_done_tasks_are_ignored(self):
        plan = plan_tasks([Task("done", 10, 1, done=True)], 60)
        self.assertEqual(plan["selected"], [])


class ReminderTests(unittest.TestCase):
    def test_english_and_portuguese(self):
        now = datetime(2026, 12, 25, 9, 0)
        self.assertEqual(parse_reminder("call mom in 2 hours", now)["when"].hour, 11)
        self.assertEqual(parse_reminder("ligar para mãe em 30 minutos", now)["when"].minute, 30)

    def test_unparsed_raises(self):
        with self.assertRaises(ValueError):
            parse_reminder("someday maybe")


class OrganizeTests(unittest.TestCase):
    def test_plan_groups_by_category(self):
        plan = organize_files_plan(["a.jpg", "b.pdf", "c.unknown"])
        self.assertEqual(plan["images"], ["a.jpg"])
        self.assertEqual(plan["documents"], ["b.pdf"])
        self.assertEqual(plan["other"], ["c.unknown"])


class TextTests(unittest.TestCase):
    def test_summary_keeps_key_sentence(self):
        text = (
            "Cats sleep all day. Dogs bark at night. "
            "Cats and dogs both need food. Birds fly south."
        )
        summary = summarize_text(text, max_sentences=1)
        self.assertIn("Cats and dogs", summary)

    def test_action_items_bilingual(self):
        notes = "Meeting notes\nTODO: send report\nlembrar de: pagar conta\njust a line"
        self.assertEqual(extract_action_items(notes), ["send report", "pagar conta"])


class WatchTests(unittest.TestCase):
    def test_change_detection_ignores_whitespace(self):
        self.assertFalse(content_changed("Price: 10", "Price:   10")["changed"])
        self.assertTrue(content_changed("Price: 10", "Price: 9")["changed"])


class ChecklistAndBriefingTests(unittest.TestCase):
    def test_checklist_progress(self):
        result = checklist(["a", "b"], done=["a"])
        self.assertEqual(result["percent"], 50)

    def test_daily_briefing(self):
        text = daily_briefing([Task("report", 60, 1)], notes="TODO: call Ana", available_minutes=120)
        self.assertIn("report", text)
        self.assertIn("call Ana", text)


if __name__ == "__main__":
    unittest.main()


from automation_toolkit import (  # noqa: E402
    content_week,
    inbox_triage,
    price_watch,
    small_business_day,
    study_plan,
)


class RecipeTests(unittest.TestCase):
    def test_study_plan_spaced_review(self):
        plan = study_plan(["algebra", "history"], days=4, minutes_per_day=30)
        self.assertEqual(plan[0]["new"], ["algebra"])
        self.assertIn("algebra", plan[1]["review"])  # +1 day review
        self.assertEqual(plan[0]["minutes"], 30)
        with self.assertRaises(ValueError):
            study_plan([])

    def test_small_business_day(self):
        result = small_business_day(orders=["Ana - cake"], follow_ups=["Bob"])
        labels = [row["item"] for row in result["items"]]
        self.assertIn("Confirm order: Ana - cake", labels)
        self.assertIn("Follow up: Bob", labels)
        self.assertEqual(result["percent"], 0)

    def test_content_week_cycles_ideas(self):
        week = content_week(["tip A", "tip B"], posts_per_week=3)
        self.assertEqual([w["idea"] for w in week], ["tip A", "tip B", "tip A"])
        self.assertTrue(all(len(w["steps"]) == 4 for w in week))

    def test_inbox_triage_never_sends(self):
        result = inbox_triage([
            {"subject": "URGENT: deadline today"},
            {"subject": "Weekly newsletter", "body": "unsubscribe"},
            {"subject": "Can you help?", "body": ""},
            {"subject": "Hello"},
        ])
        self.assertEqual([r["category"] for r in result],
                         ["urgent", "newsletter", "question", "other"])

    def test_price_watch(self):
        watch = price_watch(100.0, 80.0, target_price=85.0)
        self.assertTrue(watch["dropped"])
        self.assertTrue(watch["target_reached"])
        self.assertEqual(watch["percent"], -20.0)
        self.assertFalse(price_watch(50.0, 60.0)["target_reached"])

    def test_reminder_spanish_and_weeks(self):
        now = datetime(2026, 12, 25, 9, 0)
        self.assertEqual(parse_reminder("llamar a mamá en 2 horas", now)["when"].hour, 11)
        self.assertEqual(parse_reminder("revisar em 2 semanas", now)["when"].day, 8)
        self.assertEqual(parse_reminder("check in 1 week", now)["when"].day, 1)


class MoreLanguagesTests(unittest.TestCase):
    def test_reminder_fr_de_it(self):
        now = datetime(2026, 12, 25, 9, 0)
        self.assertEqual(parse_reminder("appeler maman dans 2 heures", now)["when"].hour, 11)
        self.assertEqual(parse_reminder("Mama anrufen in 3 Tagen", now)["when"].day, 28)
        self.assertEqual(parse_reminder("chiamare mamma tra 2 ore", now)["when"].hour, 11)
        self.assertEqual(parse_reminder("réviser dans 1 semaine", now)["when"].day, 1)
        self.assertEqual(parse_reminder("leggere tra 30 minuti", now)["when"].minute, 30)

    def test_action_items_more_languages(self):
        notes = "à faire: appeler Ana\nzu tun: Bericht senden\nda fare: pagare la bolletta"
        self.assertEqual(
            extract_action_items(notes),
            ["appeler Ana", "Bericht senden", "pagare la bolletta"],
        )


class CliTests(unittest.TestCase):
    def run_cli(self, argv):
        import io
        from contextlib import redirect_stdout

        from automation_cli import main

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(argv)
        return code, buffer.getvalue()

    def test_cli_price_and_organize(self):
        import json

        code, out = self.run_cli(["price", "100", "80", "--target", "85"])
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(out)["target_reached"])
        code, out = self.run_cli(["organize", "a.jpg", "b.pdf"])
        self.assertEqual(json.loads(out)["images"], ["a.jpg"])

    def test_cli_reminder_and_error(self):
        import json

        code, out = self.run_cli(["reminder", "call mom in 2 hours"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["what"], "call mom")
        code, _ = self.run_cli(["reminder", "someday maybe"])
        self.assertEqual(code, 2)


class DemoPageTests(unittest.TestCase):
    def test_demo_is_self_contained_and_safe(self):
        from pathlib import Path

        demo = Path(__file__).resolve().parent.parent / "docs" / "index.html"
        html = demo.read_text(encoding="utf-8")
        self.assertIn("Human always in control", html)
        self.assertIn("reminderBtn", html)
        # No external resources: the demo must work offline and send nothing.
        self.assertNotIn("http://", html)
        self.assertNotIn("https://", html)
        self.assertNotIn("fetch(", html)
