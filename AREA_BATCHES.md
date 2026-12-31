# Closing plan-template-only areas — batch by batch

From the 2026-12-31 gap map: 117 areas, 74 with a specific tested
function and 43 with only their own plan template. Each batch of 4
gives four areas a specific tested function. Plan/checklist/draft
only: nothing executes, sends, spends, deletes, moves a robot or
tracks a person.

## Batch A — increment 26 (v3.1715.0)

- **Família e crianças** —
  `family_children_daily_routine_checklist_plan`: morning/evening
  routine, next-day school material and family-agreed screen/sleep
  checklist, labels only, named guardian approves; no child data
  leaves the plan, never track/locate/record/message a child, no
  medical advice.
- **Escritório e administração** —
  `office_meeting_actions_draft_plan`: meeting actions with owner
  role, urgency and due date; duplicates and overdue flagged;
  confidential items stay out of the shared summary; owner approves
  agenda and minutes before anything is sent.
- **Pesca e aquicultura** —
  `fish_aquaculture_tank_observation_log_plan`: tank observation
  log from owner readings (count, average weight, declared biomass,
  temperature, oxygen, daily feed, mortality); fish gasping or
  water colour change is red — call the named technician now; no
  feed/chemical/medicine advice or dosage.
- **Bem-estar e saúde mental** —
  `mental_wellbeing_daily_routine_checklist_plan`: wellbeing
  routine in the person's own words (mood words, screen breaks,
  sleep time, support network, calm pause), explicit consent;
  no diagnosis, judgement or treatment; risk language stops the
  plan for professional/emergency help and is never echoed.

After batch A: 78/117 areas with a specific function, 39 still
plan-template-only.

## Batch B — increment 27 (v3.1716.0)

- **Universidade e pesquisa** —
  `university_research_deadline_reading_plan`: scholarship/course
  deadlines and required documents against the official notice,
  article summaries as initial reading only, citations checked in
  the original source; named advisor approves, nothing submitted.
- **Mobilidade pessoal e trânsito** —
  `personal_mobility_trip_checklist_plan`: car/bicycle/walk/transit
  trip checklist from declared distance/cost, city restriction and
  phone hands-free checks; nothing drives, navigates, tracks or pays.
- **Clima no dia a dia** — `daily_weather_outfit_walk_plan`:
  outfit/walk checklist from a named official forecast only;
  rain/sun/cold reminders, storm is red — follow official guidance;
  no weather fetched, no medical advice.
- **Privacidade e dados** — `privacy_data_sharing_review_plan`:
  audience and image-consent review, public address/plate/document/
  live-location/child-image flags; owner decides every change,
  nothing posted, shared, hidden or deleted here.

After batch B: 82/117 areas with a specific function, 35 still
plan-template-only (batches C–K next).

CLI: `automation-toolkit area-batches`
Example: `examples/area_batches_demo.py`

## Em português simples

Lote A fecha 4 áreas que só tinham modelo de plano: família e
crianças (rotina com responsável nomeado, sem rastrear criança),
escritório (ata/ações com responsável e prazo, sigiloso fora do
resumo), pesca e aquicultura (registro do tanque com leituras do
dono; peixe boiando ou água mudando de cor = chamar o técnico) e
bem-estar e saúde mental (rotina nas palavras da pessoa, com
consentimento, sem diagnóstico nem tratamento). Lote B fecha
universidade e pesquisa (prazos e leitura inicial com orientador),
mobilidade pessoal (trajeto, rodízio e celular fora da mão, sem
dirigir nem rastrear), clima no dia a dia (previsão oficial
declarada; tempestade = seguir orientação oficial) e privacidade e
dados (quem pode ver, consentimento de imagem, endereço/placa fora
do público; dono decide, nada apagado aqui). Tudo é plano,
checklist e rascunho — nada executa, envia, compra ou gasta
sozinho.
