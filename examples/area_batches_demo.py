"""Batches A+B+C demo: family, office, fishing, wellbeing, university, mobility, weather, privacy, public services, environment, sport, culture (plan only).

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
        "university":
            batches.university_research_deadline_reading_plan(
                [{"item_label": "bolsa",
                  "category": "scholarship",
                  "due_label": "2027-01-20"}],
                advisor_approved=True,
                advisor_role="orientador",
                today_label="2026-12-31"),
        "mobility": batches.personal_mobility_trip_checklist_plan(
            [{"trip_label": "mercado", "mode": "bicycle",
              "distance_km": 3, "phone_hands_free": True}],
            owner_approved=True),
        "weather": batches.daily_weather_outfit_walk_plan(
            {"official_source_label": "official:inmet",
             "condition": "rain", "temperature_c": 22,
             "rain_chance_percent": 80,
             "activity_label": "caminhada"},
            owner_approved=True),
        "privacy": batches.privacy_data_sharing_review_plan(
            [{"item_label": "foto familia",
              "audience": "friends", "image_consent": True}],
            owner_approved=True),
        "public_services":
            batches.public_services_citizenship_deadline_plan(
                [{"item_label": "renovar documento",
                  "agency_label": "orgao oficial",
                  "official_source_label": "official:gov",
                  "due_label": "2027-01-20"}],
                citizen_approved=True,
                today_label="2026-12-31"),
        "environment":
            batches.environment_home_habits_observation_plan(
                [{"entry_label": "reciclavel",
                  "category": "recycling",
                  "declared_quantity": 2, "unit": "kg"}],
                owner_approved=True),
        "sport":
            batches.sport_leisure_tourism_activity_checklist_plan(
                [{"activity_label": "caminhada",
                  "category": "hike", "duration_minutes": 60,
                  "water_checked": True,
                  "route_checked": True}],
                participant_approved=True),
        "culture":
            batches.culture_media_creation_rights_draft_plan(
                [{"project_label": "curta",
                  "category": "script",
                  "rights_status": "own_work"}],
                creator_approved=True),
        "self_check": batches.run_all_tests(),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
