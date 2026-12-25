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
