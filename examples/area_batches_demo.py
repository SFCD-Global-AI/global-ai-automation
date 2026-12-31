"""Batches A+B+C+D+E+F+G demo: family, office, fishing, wellbeing, university, mobility, weather, privacy, public services, environment, sport, culture, world contexts, pregnancy/babies, rehabilitation, ergonomics, food industry, textile, solar/batteries, municipal sanitation, ports/airports, rail/metro, telecom, cooperatives, insurance, real estate, small-team HR, photography/video/design (plan only).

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
        "world_contexts":
            batches.world_contexts_local_adaptation_plan(
                [{"place_label": "rota seca",
                  "season": "dry_season",
                  "local_risk": "desert_heat",
                  "official_source_label": "official:local",
                  "water_shade_rest_checked": True}],
                guide_approved=True, guide_role="guia local"),
        "pregnancy_baby":
            batches.pregnancy_baby_care_reminder_log_plan(
                [{"entry_label": "consulta pre-natal",
                  "category": "prenatal_appointment",
                  "date_label": "2027-01-20"}],
                family_approved=True,
                professional_role="obstetra"),
        "rehabilitation":
            batches.rehabilitation_prescribed_exercise_log_plan(
                [{"exercise_label": "exercicio prescrito",
                  "prescribed_by_professional": True,
                  "pain_before": 3, "pain_after": 3,
                  "support_checked": True}],
                therapist_approved=True,
                therapist_role="fisioterapeuta"),
        "ergonomics":
            batches.worker_ergonomics_workstation_check_plan(
                [{"station_label": "posto 1",
                  "chair_screen_keyboard_checked": True,
                  "feet_support_checked": True,
                  "break_recorded": True}],
                employer_approved=True,
                professional_role="saude do trabalho"),
        "food_industry":
            batches.food_industry_batch_quality_log_plan(
                [{"batch_label": "lote 1",
                  "ingredient_label": "ingrediente a",
                  "chamber_temperature_c": 4,
                  "declared_min_c": 2, "declared_max_c": 6,
                  "hygiene_checked": True,
                  "water_refrigeration_checked": True,
                  "expiry_label": "2027-01-20"}],
                technician_approved=True,
                technician_role="responsavel tecnico",
                today_label="2026-12-31"),
        "textile": batches.textile_garment_cutting_waste_plan(
            [{"fabric_label": "tecido a",
              "composition_label": "algodao",
              "meters_available": 10, "pieces": 4,
              "meters_per_piece": 2,
              "leftover_reuse_label": "retalho para bolso",
              "pattern_matches_fabric": True,
              "sewing_checked": True}],
            workshop_approved=True),
        "solar":
            batches.solar_battery_generation_observation_plan(
                [{"system_label": "sistema 1",
                  "monthly_consumption_kwh": 300,
                  "monthly_generation_kwh": 240,
                  "battery_percent": 80,
                  "visual_inspection_checked": True}],
                installer_approved=True,
                installer_role="instalador"),
        "sanitation":
            batches.municipal_sanitation_report_draft_plan(
                [{"report_label": "vazamento esquina",
                  "category": "street_leak",
                  "street_reference_label":
                      "rua a esquina rua b",
                  "agency_label": "orgao de saneamento"}],
                resident_approved=True),
        "terminal":
            batches.ports_airports_terminal_trip_checklist_plan(
                [{"trip_label": "voo manha",
                  "terminal_type": "airport",
                  "document_label": "documento com foto",
                  "document_expiry_label": "2028-01-20",
                  "name_matches_ticket": True,
                  "accessibility_checked": True,
                  "arrival_time_label": "08:00"}],
                traveler_approved=True,
                today_label="2026-12-31"),
        "rail": batches.rail_metro_urban_route_plan(
            [{"leg_label": "metro centro", "mode": "metro",
              "official_source_label": "official:metro",
              "transfer_buffer_minutes": 10,
              "crowding": "normal",
              "alternative_label": "onibus avenida"}],
            passenger_approved=True),
        "telecom":
            batches.telecom_local_network_observation_plan(
                [{"entry_label": "internet casa",
                  "declared_plan_mbps": 300,
                  "declared_measured_mbps": 270,
                  "declared_devices": 6,
                  "vault_checked": True}],
                owner_approved=True),
        "cooperative":
            batches.cooperative_assembly_minutes_cost_share_plan(
                [{"item_label": "rateio telhado",
                  "category": "cost_share",
                  "declared_total_cost": 1200,
                  "declared_members": 12}],
                assembly_approved=True),
        "insurance":
            batches.insurance_family_protection_policy_review_plan(
                [{"policy_label": "seguro casa",
                  "category": "home",
                  "coverage_label": "incendio e roubo",
                  "exclusions_read": True,
                  "inventory_photo_checked": True,
                  "inventory_offsite_checked": True,
                  "declared_premium": 120,
                  "renewal_label": "2027-01-20"}],
                family_approved=True, broker_role="corretor",
                today_label="2026-12-31"),
        "real_estate":
            batches.real_estate_purchase_sale_checklist_plan(
                [{"property_label": "casa bairro a",
                  "category": "buy", "declared_price": 300000,
                  "declared_taxes_fees": 15000,
                  "documents_checked": True,
                  "visit_notes_label": "visita registrada"}],
                buyer_approved=True,
                professional_role="advogado"),
        "hr": batches.small_team_hr_schedule_records_plan(
            [{"record_label": "equipe vendas",
              "category": "vacation",
              "coverage_checked": True}],
            manager_approved=True,
            accountant_role="contador"),
        "photo":
            batches.photography_video_design_job_checklist_plan(
                [{"job_label": "ensaio familia",
                  "category": "photo",
                  "equipment_checked": True,
                  "image_consent_recorded": True,
                  "contract_label": "contrato assinado",
                  "declared_backup_places": 2}],
                creator_approved=True, client_approved=True),
        "self_check": batches.run_all_tests(),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
