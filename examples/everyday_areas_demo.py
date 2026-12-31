"""Everyday areas demo: plan/checklist only, nothing executes."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import automation_everyday_areas as areas

print(json.dumps({
    "catalog": areas.everyday_areas_catalog(),
    "accessibility": areas.accessibility_route_checklist_plan(
        ["step-free entry", "large print"], consent=True),
    "civil_emergency": areas.civil_emergency_kit_plan(
        4, hazards=["flood"],
        alert_source="official: civil defense"),
    "family_farming": areas.family_farming_water_rotation_plan(
        [{"name": "horta", "liters": 100}], 200,
        owner_approved=True),
    "small_shop": areas.small_shop_opening_plan(
        [{"name": "arroz", "qty": 10}], opening_cash=50,
        owner_approved=True),
    "communication_card": areas.communication_card_plan(
        "pt", consent=True),
    "family_meeting": areas.family_meeting_blackout_plan(
        ["praca", "mercado do bairro"], ["mae", "vizinho"],
        ["docs-casa"]),
    "harvest_calendar": areas.harvest_fair_calendar_plan(
        [{"date": "2027-01-10", "crop": "milho", "kind": "harvest"},
         {"date": "2027-01-12", "crop": "milho", "kind": "fair"}],
        observations=[{"note": "chuva ontem"}],
        owner_approved=True),
    "weekly_close": areas.small_shop_weekly_close_plan(
        [{"day": "seg", "sales": 100, "cash": 100}],
        [{"name": "arroz", "qty": 1, "target": 5}],
        owner_approved=True),
    "service_desk": areas.accessibility_service_desk_checklist_plan(
        "balcao da loja", ["letra grande"], consent=True,
        staff_role="atendente"),
    "seasonal_review": areas.seasonal_hazard_review_plan(
        "rainy", ["alagamento"],
        official_sources=["official: defesa civil"],
        last_review_date="2026-10-01", review_date="2026-12-30"),
    "seed_tool_inventory": areas.seed_tool_inventory_draft_plan(
        [{"name": "milho", "kind": "seed", "qty": 3},
         {"name": "enxada", "kind": "tool", "qty": 1}],
        owner_approved=True),
    "quote_comparison": areas.supplier_quote_comparison_draft_plan(
        [{"supplier": "loja a", "item": "arroz",
          "unit_price": 10, "qty": 2, "freight": 5},
         {"supplier": "loja b", "item": "arroz",
          "unit_price": 11, "qty": 2}],
        owner_approved=True),
    "accessible_document": areas.accessible_document_checklist_plan(
        "carta do banco", ["letra grande"], consent=True,
        formats=["papel grande"]),
    "neighbour_checkin": areas.neighbour_checkin_plan(
        [{"label": "vizinha do 12", "role": "check-in"}],
        consent_all=True,
        official_alert_source="official: defesa civil"),
    "tool_maintenance": areas.tool_maintenance_reminder_draft_plan(
        [{"name": "enxada", "next_due": "2027-02-01"}],
        today="2026-12-30", owner_approved=True),
    "shelf_labels": areas.price_label_shelf_checklist_draft_plan(
        [{"name": "arroz", "price": 10, "label_price": 10,
          "qty": 3}], owner_approved=True),
    "form_support": areas.accessible_form_support_checklist_plan(
        "formulario do banco", ["nome", "endereco"],
        ["letra grande"], consent=True, helper_role="atendente"),
    "cooling_point":
        areas.community_cooling_warming_point_checklist_plan(
            "salao da comunidade", "cooling",
            official_sources=["official: defesa civil"],
            features=["agua", "cadeiras"], capacity=50),
    "rainwater_tank": areas.rainwater_tank_level_log_draft_plan(
        [{"date": "2026-12-28", "level_percent": 60},
         {"date": "2026-12-30", "level_liters": 700}],
        1000, owner_approved=True),
    "delivery_receiving":
        areas.delivery_receiving_checklist_draft_plan(
            [{"name": "arroz", "expected_qty": 10,
              "received_qty": 10}],
            supplier_label="distribuidora a", owner_approved=True),
    "appointment_reminder":
        areas.accessible_appointment_reminder_checklist_plan(
            "consulta de rotina", "2027-01-10", ["letra grande"],
            ["papel grande"], consent=True, helper_role="filha",
            today="2026-12-30"),
    "supply_point": areas.community_supply_point_checklist_plan(
        "galpao da comunidade", [{"name": "agua", "qty": 20}],
        official_sources=["official: defesa civil"],
        features=["fila acessivel"]),
    "compost_log": areas.compost_pile_observation_log_draft_plan(
        [{"date": "2026-12-30", "note": "umido",
          "temperature_c": 45}], owner_approved=True,
        temperature_alert_c=70),
    "returns_counter":
        areas.returns_exchange_counter_checklist_draft_plan(
            [{"name": "camiseta", "qty": 1, "condition": "sealed",
              "requested_action": "exchange",
              "receipt_label": "nota-azul"}], owner_approved=True),
    "accessible_call": areas.accessible_call_checklist_plan(
        "ligacao com a familia", "video", ["legendas"],
        ["camera fixa"], consent=True, helper_role="filha"),
    "information_board":
        areas.community_information_board_checklist_plan(
            "quadro da praca",
            [{"title": "ponto de agua aberto",
              "source": "official: defesa civil",
              "valid_until": "2027-01-10"}],
            official_sources=["official: defesa civil"],
            features=["letra grande"], today="2026-12-30"),
    "germination_log":
        areas.seed_germination_observation_log_draft_plan(
            [{"date": "2026-12-30", "seed_label": "milho",
              "sown": 20, "sprouted": 15}], owner_approved=True),
    "inventory_count": areas.inventory_count_checklist_draft_plan(
        [{"name": "arroz", "expected_qty": 10, "counted_qty": 10,
          "location_label": "prateleira 1"}], owner_approved=True),
    "transport_trip":
        areas.accessible_public_transport_trip_checklist_plan(
            "ida ao mercado", "bus", ["embarque sem degrau"],
            ["rampa"], consent=True, helper_role="filha"),
    "charging_point": areas.community_charging_point_checklist_plan(
        "salao da comunidade", 10, 9,
        official_sources=["official: defesa civil"],
        features=["cadeiras", "fila acessivel"]),
    "seed_storage": areas.seed_storage_observation_log_draft_plan(
        [{"date": "2026-12-30", "seed_label": "milho",
          "container_label": "pote 1", "humidity_percent": 40}],
        owner_approved=True, humidity_alert_percent=60),
    "window_display": areas.shop_window_display_checklist_draft_plan(
        [{"name": "arroz", "price": 10, "label_price": 10,
          "qty": 2}], owner_approved=True),
    "library_visit":
        areas.accessible_library_visit_checklist_plan(
            "visita de sabado", ["letra grande"], ["rampa"],
            consent=True, helper_role="filha"),
    "water_point": areas.community_water_point_checklist_plan(
        "ponto da praca", 4, 4, water_status="official_safe",
        official_sources=["official: defesa civil"],
        features=["sombra", "fila acessivel"]),
    "tool_storage": areas.tool_storage_observation_log_draft_plan(
        [{"date": "2026-12-30", "tool_label": "enxada",
          "storage_label": "galpao", "condition": "good"}],
        owner_approved=True),
    "cash_closing":
        areas.cash_register_closing_checklist_draft_plan(
            expected_cash=200, counted_cash=200, card_total=150,
            other_total=50, owner_approved=True),
    "market_visit":
        areas.accessible_market_visit_checklist_plan(
            "mercado de sabado", ["corredor largo"], ["rampa"],
            consent=True, helper_role="filha"),
    "shade_rest_point":
        areas.community_shade_rest_point_checklist_plan(
            "sombra da praca", 20, 15,
            official_sources=["official: defesa civil"],
            features=["bancos", "rampa"]),
    "fence_gate_log":
        areas.fence_gate_observation_log_draft_plan(
            [{"date": "2026-12-31", "fence_label": "cerca fundo",
              "gate_label": "portao 1", "condition": "good"}],
            owner_approved=True),
    "shelf_restock":
        areas.shelf_restock_checklist_draft_plan(
            [{"name": "arroz", "shelf_qty": 2, "target_qty": 10,
              "location_label": "prateleira 1"}],
            owner_approved=True),
    "park_visit":
        areas.accessible_park_visit_checklist_plan(
            "parque de sabado", ["caminho sem degrau"], ["rampa"],
            consent=True, helper_role="filha"),
    "first_aid_point":
        areas.community_first_aid_point_checklist_plan(
            "posto da praca", staff_role="equipe qualificada",
            supplies=["curativos"], features=["sombra"],
            official_sources=["official: defesa civil"]),
    "irrigation_hose_log":
        areas.irrigation_hose_observation_log_draft_plan(
            [{"date": "2026-12-31", "hose_label": "mangueira 1",
              "area_label": "horta", "condition": "good"}],
            owner_approved=True),
    "customer_queue":
        areas.customer_queue_checklist_draft_plan(
            [{"ticket_label": "senha 1", "need_label": "balcao"}],
            service_points=2, owner_approved=True),
    "museum_visit":
        areas.accessible_museum_visit_checklist_plan(
            "museu de sabado", ["letra grande"], ["rampa"],
            consent=True, helper_role="filha"),
    "shelter_point":
        areas.community_shelter_point_checklist_plan(
            "abrigo da escola", 50, 20,
            official_sources=["official: defesa civil"],
            features=["banheiro acessivel"]),
    "soil_moisture_log":
        areas.soil_moisture_observation_log_draft_plan(
            [{"date": "2026-12-31", "plot_label": "canteiro 1",
              "moisture_percent": 45}], owner_approved=True,
            dry_alert_percent=25, wet_alert_percent=80),
    "opening_hours_sign":
        areas.opening_hours_sign_checklist_draft_plan(
            [{"day_label": "segunda", "opens": "08:00",
              "closes": "18:00"},
             {"day_label": "domingo", "closed": True}],
            owner_approved=True),
    "beach_visit":
        areas.accessible_beach_visit_checklist_plan(
            "praia de sabado", ["cadeira acessivel"], ["rampa"],
            consent=True, helper_role="filha"),
    "sanitation_point":
        areas.community_sanitation_point_checklist_plan(
            "banheiro da praca", 4, 4,
            official_sources=["official: defesa civil"],
            features=["lavatorio acessivel"]),
    "crop_row_log":
        areas.crop_row_observation_log_draft_plan(
            [{"date": "2026-12-31", "row_label": "fileira 1",
              "crop_label": "milho", "condition": "good"}],
            owner_approved=True),
    "storefront_cleaning":
        areas.storefront_cleaning_checklist_draft_plan(
            [{"area_label": "vitrine",
              "condition": "needs_cleaning",
              "access_label": "chao"}], owner_approved=True),
    "theatre_visit":
        areas.accessible_theatre_visit_checklist_plan(
            "teatro de sabado", ["legenda"], ["rampa"],
            consent=True, helper_role="filha"),
    "laundry_point":
        areas.community_laundry_point_checklist_plan(
            "lavanderia da praca", 6, 6,
            official_sources=["official: defesa civil"],
            features=["bancos"]),
    "harvest_crate_log":
        areas.harvest_crate_observation_log_draft_plan(
            [{"date": "2026-12-31", "crate_label": "caixa 1",
              "crop_label": "milho", "condition": "good"}],
            owner_approved=True),
    "entrance_mat":
        areas.shop_entrance_mat_checklist_draft_plan(
            [{"mat_label": "tapete da porta", "condition": "good",
              "location_label": "entrada"}], owner_approved=True),
    "cinema_visit":
        areas.accessible_cinema_visit_checklist_plan(
            "cinema de sabado", ["legenda"], ["rampa"],
            consent=True, helper_role="filha"),
    "shower_point":
        areas.community_shower_point_checklist_plan(
            "chuveiro da praca", 6, 6,
            official_sources=["official: defesa civil"],
            features=["bancos"]),
    "storage_bin_log":
        areas.storage_bin_observation_log_draft_plan(
            [{"date": "2026-12-31", "bin_label": "recipiente 1",
              "contents_label": "milho", "condition": "good"}],
            owner_approved=True),
    "doorway_lighting":
        areas.shop_doorway_lighting_checklist_draft_plan(
            [{"light_label": "luz da porta", "condition": "good",
              "location_label": "entrada"}], owner_approved=True),
    "stadium_visit":
        areas.accessible_stadium_visit_checklist_plan(
            "estadio de sabado", ["assento acessivel"], ["rampa"],
            consent=True, helper_role="filha"),
    "handwashing_point":
        areas.community_handwashing_point_checklist_plan(
            "lavagem de maos da praca", 6, 6,
            official_sources=["official: defesa civil"],
            features=["sabao"]),
    "watering_can_log":
        areas.watering_can_observation_log_draft_plan(
            [{"date": "2026-12-31", "can_label": "regador 1",
              "area_label": "horta", "condition": "good"}],
            owner_approved=True),
    "window_sign":
        areas.shop_window_sign_checklist_draft_plan(
            [{"sign_label": "placa da vitrine", "condition": "good",
              "location_label": "vitrine"}], owner_approved=True),
    "concert_visit":
        areas.accessible_concert_visit_checklist_plan(
            "concerto de sabado", ["assento acessivel"], ["rampa"],
            consent=True, helper_role="filha"),
    "bicycle_repair_point":
        areas.community_bicycle_repair_point_checklist_plan(
            "reparo de bicicletas da praca", 4, 4,
            official_sources=["official: defesa civil"],
            features=["bancos"]),
    "wheelbarrow_log":
        areas.wheelbarrow_observation_log_draft_plan(
            [{"date": "2026-12-31", "barrow_label": "carrinho 1",
              "area_label": "horta", "condition": "good"}],
            owner_approved=True),
    "counter_bell":
        areas.shop_counter_bell_checklist_draft_plan(
            [{"bell_label": "campainha do balcao",
              "condition": "good", "location_label": "balcao"}],
            owner_approved=True),
    "zoo_visit":
        areas.accessible_zoo_visit_checklist_plan(
            "zoologico de sabado", ["caminho sem degrau"],
            ["rampa"], consent=True, helper_role="filha"),
    "tool_lending_point":
        areas.community_tool_lending_point_checklist_plan(
            "emprestimo de ferramentas da praca", 20, 20,
            official_sources=["official: defesa civil"],
            features=["bancos"]),
    "hoe_log":
        areas.hoe_observation_log_draft_plan(
            [{"date": "2026-12-31", "hoe_label": "enxada 1",
              "area_label": "horta", "condition": "good"}],
            owner_approved=True),
    "entrance_ramp":
        areas.shop_entrance_ramp_checklist_draft_plan(
            [{"ramp_label": "rampa da entrada",
              "condition": "good", "location_label": "entrada"}],
            owner_approved=True),
    "aquarium_visit":
        areas.accessible_aquarium_visit_checklist_plan(
            "aquario de sabado", ["rota sem degrau"], ["corrimao"],
            consent=True, helper_role="filha"),
    "seed_library_point":
        areas.community_seed_library_point_checklist_plan(
            "biblioteca de sementes da praca", 30, 30,
            official_sources=["official: defesa civil"],
            features=["bancos"]),
    "rake_log":
        areas.rake_observation_log_draft_plan(
            [{"date": "2026-12-31", "rake_label": "ancinho 1",
              "area_label": "horta", "condition": "good"}],
            owner_approved=True),
    "entrance_handrail":
        areas.shop_entrance_handrail_checklist_draft_plan(
            [{"handrail_label": "corrimao da entrada",
              "condition": "good", "location_label": "entrada"}],
            owner_approved=True),
    "botanical_garden_visit":
        areas.accessible_botanical_garden_visit_checklist_plan(
            "jardim botanico de sabado", ["caminho sem degrau"],
            ["rampa"], consent=True, helper_role="filha"),
    "book_exchange_point":
        areas.community_book_exchange_point_checklist_plan(
            "troca de livros da praca", 40, 40,
            official_sources=["official: defesa civil"],
            features=["bancos"]),
    "shovel_log":
        areas.shovel_observation_log_draft_plan(
            [{"date": "2026-12-31", "shovel_label": "pa 1",
              "area_label": "horta", "condition": "good"}],
            owner_approved=True),
    "entrance_door_handle":
        areas.shop_entrance_door_handle_checklist_draft_plan(
            [{"handle_label": "macaneta da porta",
              "condition": "good", "location_label": "entrada"}],
            owner_approved=True),
    "self_check": areas.run_all_tests(),
}, ensure_ascii=False, indent=2))
