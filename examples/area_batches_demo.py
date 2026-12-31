"""Batch A demo: family, office, fishing, wellbeing (plan only).

Run: python3 examples/area_batches_demo.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

import automation_area_batches as batches  # noqa: E402


def main():
    print(json.dumps({
        "family": batches.family_children_daily_routine_checklist_plan(
            [{"task_label": "mochila pronta",
              "category": "school_material",
              "time_label": "07:00"}],
            guardian_approved=True, guardian_role="responsavel"),
        "office": batches.office_meeting_actions_draft_plan(
            [{"action_label": "revisar pauta",
              "owner_role": "gestor", "urgency": "urgent",
              "due_label": "2027-01-05"}],
            owner_approved=True, today_label="2026-12-31"),
        "fish": batches.fish_aquaculture_tank_observation_log_plan(
            [{"tank_label": "tanque 1",
              "species_label": "tilapia", "fish_count": 100,
              "avg_weight_kg": 0.5, "temperature_c": 28,
              "oxygen_mg_l": 6, "feed_kg_day": 2}],
            technician_approved=True,
            technician_role="tecnico"),
        "wellbeing":
            batches.mental_wellbeing_daily_routine_checklist_plan(
                [{"entry_label": "pausa de tela",
                  "category": "screen_break",
                  "time_label": "21:00"}],
                consent=True, support_role="rede de apoio"),
        "self_check": batches.run_all_tests(),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
