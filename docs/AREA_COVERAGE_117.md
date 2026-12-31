# Cobertura das 117 áreas de ideias

As 2.340 ideias catalogadas vivem em 117 áreas (50 + 27 + 40). Este mapa garante que **cada área tem pelo menos uma coisa concreta**: ou uma função específica que já existe no projeto, ou um modelo de plano próprio daquela área, com entradas e verificações dela — nada de texto genérico repetido.

## Números (conferidos contra os catálogos vivos)

- Áreas mapeadas: **117** de 117 (2340 ideias catalogadas)
- Com função específica existente: **102** áreas
- Com modelo de plano próprio: **15** áreas
- Áreas que exigem profissional responsável nomeado: **48**
- Das 47 funções de aprofundamento (`automation_deepening*`), 44 estão mapeadas aqui; as outras 3 (`debt_inventory_plan`, `nursery_price_list_draft`, `blood_donation_campaign_logistics_plan`) não foram forçadas para uma área que já tinha função mais direta.

## Como usar

```python
import automation_area_coverage as cobertura

# mapa completo (só descoberta, nada executa)
catalogo = cobertura.area_coverage_catalog()

# conferir o mapa contra os catálogos de ideias
relatorio = cobertura.coverage_report()

# plano de uma área: só fica pronto com supervisor nomeado
# confirmando com True exato (1 ou 'yes' não contam) e, nas
# áreas profissionais, profissional nomeado em facts
plano = cobertura.area_plan_template(
    'Hospital e clínica',
    facts={'professional': 'equipe_1'},
    supervisor='supervisor_1', supervisor_confirmed=True)
```

## Limites honestos

- Tudo é **só plano**: nada executa, envia, gasta, apaga, move robô ou rastreia pessoa, em nenhum modo.
- Função específica cobre **parte** da área (um trabalho concreto), não a área inteira; o modelo de plano é o passo a passo supervisionado para o restante.
- Sem supervisor nomeado, sem confirmação explícita ou sem profissional nomeado (quando exigido), o plano fica amarelo e **não** está pronto. Área desconhecida fica vermelha.
- Pedido de arma, guerra, destruição em massa, crime ou burlar aprovação é recusado, mesmo disfarçado ou em base64.
- Dado sensível nos fatos (e-mail, CPF, cartão, token, senha) é mascarado e nunca repetido na resposta.

## As 117 áreas

| # | Área | Tipo | Função específica ou modelo | Profissional nomeado? |
|---|---|---|---|---|
| 1 | Casa e cozinha | função específica | `automation_deepening:weekly_meal_shopping_plan` | não |
| 2 | Limpeza e manutenção doméstica | função específica | `automation_home_shop_field_money:home_maintenance_diary` | não |
| 3 | Família e crianças | função específica | `automation_area_batches:family_children_daily_routine_checklist_plan` | sim |
| 4 | Idosos e cuidadores | função específica | `automation_deepening:fall_risk_home_checklist` | sim |
| 5 | Animais de estimação | função específica | `automation_deepening_next:pet_care_preventive_schedule_plan` | não |
| 6 | Jardim e horta urbana | função específica | `automation_deepening:irrigation_schedule_by_moisture_plan` | não |
| 7 | Lojinha e varejo | função específica | `automation_deepening:stock_expiry_markdown_plan` | não |
| 8 | Restaurante e comida | função específica | `automation_home_shop_field_money:end_of_day_leftovers` | não |
| 9 | Serviços de autônomos | função específica | `automation_home_shop_field_money:freelancer_receipt_draft` | não |
| 10 | Escritório e administração | função específica | `automation_area_batches:office_meeting_actions_draft_plan` | não |
| 11 | Campo e grãos | função específica | `automation_home_shop_field_money:harvest_window_plan` | não |
| 12 | Pecuária e animais de fazenda | função específica | `automation_deepening_more:rural_water_feed_stock_plan` | sim |
| 13 | Viveiro e hortifruti | função específica | `automation_deepening:seedling_batch_traceability_plan` | não |
| 14 | Pesca e aquicultura | função específica | `automation_area_batches:fish_aquaculture_tank_observation_log_plan` | sim |
| 15 | Saúde preventiva | função específica | `automation_deepening:appointment_prep_checklist_plan` | sim |
| 16 | Farmácia e medicamentos | função específica | `automation_deepening:medication_reminder_schedule_plan` | sim |
| 17 | Hospital e clínica | função específica | `automation_deepening_next:clinic_appointment_queue_checklist_plan` | sim |
| 18 | Bem-estar e saúde mental | função específica | `automation_area_batches:mental_wellbeing_daily_routine_checklist_plan` | sim |
| 19 | Escola fundamental | função específica | `automation_deepening_next:school_attendance_followup_draft` | sim |
| 20 | Ensino médio e vestibular | função específica | `automation_classroom:student_progress_plan` | não |
| 21 | Universidade e pesquisa | função específica | `automation_area_batches:university_research_deadline_reading_plan` | não |
| 22 | Idiomas e aprendizagem | função específica | `automation_robots_transport_safety:real_life_language_lesson` | não |
| 23 | Acessibilidade: visão | função específica | `automation_deepening:screen_reader_friendly_summary` | não |
| 24 | Acessibilidade: audição, mobilidade e cognição | função específica | `automation_deepening:plain_language_rewrite_check` | sim |
| 25 | Robôs em casa | função específica | `automation_robots_transport_safety:simulate_robot_2d_grid` | não |
| 26 | Robôs na indústria e no trabalho | função específica | `automation_robot_control:profession_work_plan` | sim |
| 27 | Robôs na cidade e serviços públicos | função específica | `automation_robots_transport_safety:beach_cleanup_robot_record` | não |
| 28 | Drones civis | função específica | `automation_robot_control:drone_delivery_plan` | sim |
| 29 | Transporte público | função específica | `automation_robots_transport_safety:talking_bus_stop_plan` | não |
| 30 | Mobilidade pessoal e trânsito | função específica | `automation_area_batches:personal_mobility_trip_checklist_plan` | não |
| 31 | Logística e entregas | função específica | `automation_deepening:delivery_route_batching_plan` | não |
| 32 | Clima no dia a dia | função específica | `automation_area_batches:daily_weather_outfit_walk_plan` | não |
| 33 | Desastres e emergência | função específica | `automation_robots_transport_safety:evacuation_drill_plan` | sim |
| 34 | Água e energia em casa e no bairro | função específica | `automation_deepening_next:home_water_energy_audit_plan` | não |
| 35 | Dinheiro pessoal e família | função específica | `automation_deepening:bill_due_date_calendar_plan` | não |
| 36 | Finanças do pequeno negócio | função específica | `automation_deepening:cash_close_reconciliation_plan` | não |
| 37 | Internet e segurança digital | função específica | `automation_robots_transport_safety:strong_password_vault_guide` | não |
| 38 | Privacidade e dados | função específica | `automation_area_batches:privacy_data_sharing_review_plan` | sim |
| 39 | Línguas, cultura e migrantes | função específica | `automation_robots_transport_safety:emergency_phrases_local` | sim |
| 40 | Contextos do mundo (países e regiões) | função específica | `automation_area_batches:world_contexts_local_adaptation_plan` | sim |
| 41 | Profissões: construção, limpeza e manutenção | função específica | `automation_deepening_next:tool_library_repair_workshop_plan` | sim |
| 42 | Profissões: comércio, beleza, hotelaria e serviços | função específica | `automation_deepening:supplier_restock_order_draft` | não |
| 43 | Comunidade, bairro e voluntariado | função específica | `automation_robots_transport_safety:community_support_map` | não |
| 44 | Serviços públicos e cidadania | função específica | `automation_area_batches:public_services_citizenship_deadline_plan` | não |
| 45 | Meio ambiente e natureza | função específica | `automation_area_batches:environment_home_habits_observation_plan` | não |
| 46 | Esporte, lazer e turismo | função específica | `automation_area_batches:sport_leisure_tourism_activity_checklist_plan` | sim |
| 47 | Cultura, mídia e criação | função específica | `automation_area_batches:culture_media_creation_rights_draft_plan` | não |
| 48 | Demo, testes e qualidade do projeto | função específica | `automation_pilot_kits:shadow_pilot_checklist` | não |
| 49 | Divulgação e comunidade do projeto | função específica | `automation_community:outreach_calendar` | não |
| 50 | Segurança, limites e recusas protetivas | função específica | `automation_decision:robust_refusal_check` | não |
| 51 | Moradia, aluguel e condomínio | função específica | `automation_deepening_more:condo_maintenance_reserve_plan` | não |
| 52 | Veículos próprios e manutenção | função específica | `automation_robots_transport_safety:vehicle_service_plan` | sim |
| 53 | Festas, casamentos e eventos familiares | função específica | `automation_deepening_next:community_event_logistics_plan` | não |
| 54 | Gestação, bebês e primeira infância | função específica | `automation_area_batches:pregnancy_baby_care_reminder_log_plan` | sim |
| 55 | Doenças crônicas e acompanhamento supervisionado | função específica | `automation_health_school_access:followup_exam_reminder_plan` | sim |
| 56 | Reabilitação e fisioterapia supervisionada | função específica | `automation_area_batches:rehabilitation_prescribed_exercise_log_plan` | sim |
| 57 | Saúde do trabalhador e ergonomia | função específica | `automation_area_batches:worker_ergonomics_workstation_check_plan` | sim |
| 58 | Indústria de alimentos e qualidade | função específica | `automation_area_batches:food_industry_batch_quality_log_plan` | sim |
| 59 | Têxtil, confecção e moda sustentável | função específica | `automation_area_batches:textile_garment_cutting_waste_plan` | não |
| 60 | Reciclagem e economia circular | função específica | `automation_deepening_next:recycling_collection_schedule_plan` | não |
| 61 | Energia solar, baterias e eficiência | função específica | `automation_area_batches:solar_battery_generation_observation_plan` | sim |
| 62 | Saneamento, água e resíduos municipais | função específica | `automation_area_batches:municipal_sanitation_report_draft_plan` | não |
| 63 | Portos, aeroportos e terminais de transporte | função específica | `automation_area_batches:ports_airports_terminal_trip_checklist_plan` | não |
| 64 | Ferrovias, metrô e mobilidade urbana | função específica | `automation_area_batches:rail_metro_urban_route_plan` | não |
| 65 | Telecomunicações e redes locais | função específica | `automation_area_batches:telecom_local_network_observation_plan` | não |
| 66 | Bibliotecas, museus e arquivos | função específica | `automation_deepening_next:library_lending_overdue_plan` | não |
| 67 | Cooperativas e associações | função específica | `automation_area_batches:cooperative_assembly_minutes_cost_share_plan` | não |
| 68 | Seguros e proteção familiar planejada | função específica | `automation_area_batches:insurance_family_protection_policy_review_plan` | sim |
| 69 | Imóveis, compra e venda planejada | função específica | `automation_area_batches:real_estate_purchase_sale_checklist_plan` | sim |
| 70 | Recursos humanos de pequenas equipes | função específica | `automation_area_batches:small_team_hr_schedule_records_plan` | sim |
| 71 | Vendas online e marketplaces | função específica | `automation_home_shop_field_money:shop_showcase` | não |
| 72 | Fotografia, vídeo e design autônomos | função específica | `automation_area_batches:photography_video_design_job_checklist_plan` | não |
| 73 | Música, artes cênicas e produção cultural | função específica | `automation_deepening_next:music_art_class_schedule_plan` | não |
| 74 | Apicultura, polinizadores e agrofloresta | modelo de plano | `area-apicultura-polinizadores-e-agrofloresta` | sim |
| 75 | Veterinária preventiva e bem-estar animal | modelo de plano | `area-veterinaria-preventiva-e-bem-estar-animal` | sim |
| 76 | Robôs subaquáticos, espaciais e ambientes extremos | modelo de plano | `area-robos-subaquaticos-espaciais-e-ambientes-extremos` | sim |
| 77 | Cidades inteligentes e dados abertos | modelo de plano | `area-cidades-inteligentes-e-dados-abertos` | não |
| 78 | Turismo, viagens e hospedagem familiar | função específica | `automation_deepening_more:trip_budget_itinerary_plan` | não |
| 79 | Esportes amadores e ligas de bairro | função específica | `automation_deepening_next:amateur_sports_training_load_checklist_plan` | sim |
| 80 | Construção: pedreiro, eletricista e encanador | função específica | `automation_deepening_more:construction_material_estimate_plan` | sim |
| 81 | Beleza: salão, barbearia e estética | função específica | `automation_deepening_more:salon_appointment_no_show_plan` | não |
| 82 | Alimentação: marmitas, food truck e feiras | função específica | `automation_deepening_more:food_truck_prep_plan` | não |
| 83 | Cuidado de idosos em casa | função específica | `automation_deepening_next:elder_transport_companion_plan` | sim |
| 84 | Crianças: escola, transporte e atividades | função específica | `automation_deepening_more:child_routine_school_bag_plan` | sim |
| 85 | Vida rural e pequenas propriedades | função específica | `automation_home_shop_field_money:farm_map_plan` | não |
| 86 | Vida urbana e transporte por aplicativo | função específica | `automation_deepening_more:urban_commute_plan` | não |
| 87 | Dívidas, renegociação e orçamento apertado | função específica | `automation_deepening:debt_payment_priority_plan` | sim |
| 88 | Documentos, certidões e burocracia cidadã | função específica | `automation_deepening:document_expiry_tracker_plan` | não |
| 89 | ONGs, projetos sociais e captação | função específica | `automation_deepening_more:ngo_donation_inventory_plan` | não |
| 90 | Comunidades de fé: logística neutra | modelo de plano | `area-comunidades-de-fe-logistica-neutra` | não |
| 91 | Eventos comunitários e feiras locais | função específica | `automation_deepening_next:market_stall_stock_change_plan` | não |
| 92 | Transporte: ônibus, van e fretamento | modelo de plano | `area-transporte-onibus-van-e-fretamento` | sim |
| 93 | Motoboys, entregadores e logística urbana | função específica | `automation_deepening:proof_of_delivery_code_plan` | não |
| 94 | Pequenas indústrias e oficinas | função específica | `automation_deepening_more:small_industry_batch_qc_plan` | sim |
| 95 | Comércio de bairro: padaria, mercado e farmácia | função específica | `automation_deepening_more:neighborhood_commerce_loyalty_draft` | não |
| 96 | Serviços domésticos e diaristas | função específica | `automation_deepening_more:domestic_services_schedule_quote_draft` | não |
| 97 | Agricultura familiar e feiras do produtor | função específica | `automation_deepening_more:family_farming_planting_calendar_plan` | não |
| 98 | Acessibilidade em serviços e atendimento | função específica | `automation_health_school_access:counter_text_conversation_plan` | não |
| 99 | Saúde mental: rotina e rede de apoio | modelo de plano | `area-saude-mental-rotina-e-rede-de-apoio` | sim |
| 100 | Emergências domésticas e primeiros socorros planejados | função específica | `automation_robots_transport_safety:emergency_kit_check` | sim |
| 101 | Clima extremo: calor, frio e tempestades | função específica | `automation_robots_transport_safety:extreme_heat_elder_plan` | sim |
| 102 | Animais: abrigo, adoção e cuidados | modelo de plano | `area-animais-abrigo-adocao-e-cuidados` | sim |
| 103 | Jardinagem, hortas e compostagem doméstica | modelo de plano | `area-jardinagem-hortas-e-compostagem-domestica` | não |
| 104 | Energia em casa: conta de luz e aparelhos | função específica | `automation_home_shop_field_money:utility_bill_anomaly` | não |
| 105 | Água em casa: caixa, vazamentos e economia | modelo de plano | `area-agua-em-casa-caixa-vazamentos-e-economia` | sim |
| 106 | Segurança digital para idosos e famílias | função específica | `automation_robots_transport_safety:suspicious_message_check` | não |
| 107 | Estudos: concursos, idiomas e reforço | modelo de plano | `area-estudos-concursos-idiomas-e-reforco` | não |
| 108 | Robôs de serviço em lojas e escritórios | função específica | `automation_robots_transport_safety:humanoid_market_helper_plan` | não |
| 109 | Robôs em hospitais: logística supervisionada | função específica | `automation_medical_robot:medical_robot_report` | sim |
| 110 | Drones civis: inspeção e mapeamento autorizado | modelo de plano | `area-drones-civis-inspecao-e-mapeamento-autorizado` | sim |
| 111 | Cidades: zeladoria, praças e iluminação | modelo de plano | `area-cidades-zeladoria-pracas-e-iluminacao` | não |
| 112 | Escolas: merenda, transporte e manutenção | função específica | `automation_health_school_access:school_meal_allergy_plan` | sim |
| 113 | Universidades: laboratórios e bibliotecas | modelo de plano | `area-universidades-laboratorios-e-bibliotecas` | sim |
| 114 | Pequenos negócios digitais e redes sociais | função específica | `automation_deepening_more:digital_business_content_order_draft` | não |
| 115 | Trabalho remoto e equipes distribuídas | função específica | `automation_deepening_more:remote_work_focus_meeting_notes_plan` | não |
| 116 | Mudanças, fretes e guarda-móveis | função específica | `automation_deepening_next:moving_household_inventory_plan` | não |
| 117 | Luto, inventário e organização familiar planejada | modelo de plano | `area-luto-inventario-e-organizacao-familiar-planejada` | sim |

Detalhe de cada modelo (entradas, verificações, ponto de aprovação e condições de parada) fica em `automation_area_coverage.AREA_TEMPLATES`, chaveado pelo nome exato da área.
