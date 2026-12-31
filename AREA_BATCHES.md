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
plan-template-only.

## Batch C — increment 28 (v3.1717.0)

- **Serviços públicos e cidadania** —
  `public_services_citizenship_deadline_plan`: document/tax/benefit/
  appointment deadlines and required documents only from a named
  official agency source, protocol recorded as a label with date and
  agency; citizen approves and does the service at the agency, no
  personal data sent, nothing submitted, scheduled or paid here.
- **Meio ambiente e natureza** —
  `environment_home_habits_observation_plan`: monthly energy/water,
  recycling by type and plastic-reduction log from declared
  quantities (arithmetic totals only); hazardous waste is red —
  official special collection only; cleanup only with gloves, water
  and a named supervisor; no planet-saving promise.
- **Esporte, lazer e turismo** —
  `sport_leisure_tourism_activity_checklist_plan`: gradual training,
  hike backpack/water/route and match-time checklist; pain,
  dizziness or extreme heat is red — stop and seek a named
  professional; high intensity needs a named professional; no
  training or medical prescription, nothing booked or paid here.
- **Cultura, mídia e criação** —
  `culture_media_creation_rights_draft_plan`: script/book-club/music/
  image/video draft with rights and author-credit review; missing or
  unknown permission stops use of another person's work, recorded
  permission/public domain needs the credit label; creator approves,
  nothing published here.

After batch C: 86/117 areas with a specific function, 31 still
plan-template-only.

## Batch D — increment 29 (v3.1718.0)

- **Contextos do mundo (países e regiões)** —
  `world_contexts_local_adaptation_plan`: place/season/local-risk
  adaptation checklist from a named official local source, supplies
  kept dry or warm, water/shade/rest checks; official alert or no
  water on the route is red — follow local official guidance; never
  copy another country's plan, nothing booked or tracked here.
- **Gestação, bebês e primeira infância** —
  `pregnancy_baby_care_reminder_log_plan`: prenatal appointment,
  maternity bag, feeding/diaper and safe-sleep reminder/log labels
  to show the pediatrician, vaccine dates only from a named
  official source; bleeding, strong pain or baby fever is red —
  seek care now; no symptom, medicine or treatment advice, no baby
  data leaves the plan.
- **Reabilitação e fisioterapia supervisionada** —
  `rehabilitation_prescribed_exercise_log_plan`: log of only the
  exercise prescribed by the named physiotherapist, pain before/
  after as declared numbers, support/handrail check; pain
  increase, dizziness or a fall is red — stop the exercise; load
  is never increased here.
- **Saúde do trabalhador e ergonomia** —
  `worker_ergonomics_workstation_check_plan`: chair/screen/
  keyboard/feet-support check, breaks and repetitive-strain
  symptoms recorded without punishing the worker; persistent pain
  or tingling is red — seek evaluation by the named occupational-
  health professional; no diagnosis, no worker monitored.

After batch D: 90/117 areas with a specific function, 27 still
plan-template-only (batches E–K next).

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
do público; dono decide, nada apagado aqui). Lote C fecha serviços
públicos e cidadania (prazos e documentos só da fonte oficial do
órgão, protocolo como rótulo, cidadão faz o atendimento, nenhum
dado pessoal enviado), meio ambiente e natureza (registro de
energia/água/reciclável/plástico com quantidades declaradas; resíduo
perigoso só na coleta especial oficial), esporte, lazer e turismo
(treino gradual, água e rota conferidos; dor, tontura ou calor
extremo = parar e procurar profissional nomeado) e cultura, mídia e
criação (rascunho com direitos e crédito do autor; sem permissão
registrada não usa obra de outra pessoa, nada publicado aqui). Lote D fecha
contextos do mundo (plano adaptado ao lugar, estação e risco local com fonte
oficial local nomeada; alerta oficial ou falta de água na rota = seguir a
orientação oficial local, sem copiar outro país), gestação, bebês e primeira
infância (lembretes de pré-natal, mala da maternidade e registros de mamada/
fralda e sono seguro para mostrar ao pediatra; sangramento, dor forte ou
febre do bebê = procurar atendimento agora, sem orientar sintoma ou remédio),
reabilitação e fisioterapia supervisionada (só o exercício prescrito, dor
antes/depois registrada, apoio conferido; dor aumentando, tontura ou queda =
parar o exercício, nunca aumentar carga por conta própria) e saúde do
trabalhador e ergonomia (cadeira, tela, teclado e apoio dos pés conferidos,
pausas registradas sem punir o trabalhador; dor persistente ou formigamento
= procurar avaliação com profissional nomeado, sem diagnóstico). Tudo é plano,
checklist e rascunho — nada executa, envia, compra ou gasta
sozinho.
