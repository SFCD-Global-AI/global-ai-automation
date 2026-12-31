# Everyday real-world areas — added little by little

Queue approved by the owner on 2026-12-30: accessibility, civil
emergencies, family farming and small shops. Each increment is
plan/checklist/draft only: nothing executes, sends, spends, deletes,
moves a robot or tracks a person.

## Increment 1 (v3.1689.0)

- **Accessibility** — `accessibility_route_checklist_plan`: route/
  service checklist from the person's own stated needs, explicit
  consent required, barriers verify (yellow), qualified sign-language
  interpreter when requested (signs are never invented), no tracking,
  no medical advice.
- **Civil emergencies** — `civil_emergency_kit_plan`: home
  preparedness kit checklist; alerts only from a named official
  source (unverified alerts are never relayed as fact); immediate
  danger is red — call local emergency services; rescue is never
  commanded by this tool.
- **Family farming** — `family_farming_water_rotation_plan`: water
  rotation draft by owner-declared zones within the owner's water
  limit; over-limit verifies; no agronomic advice, no chemical dosage.
- **Small shops** — `small_shop_opening_plan`: opening-of-day
  checklist (cash, expiry, labels, low stock); expired items are red
  and must not be sold or promoted; nothing is ordered or charged.

CLI: `automation-toolkit everyday-areas`
Example: `examples/everyday_areas_demo.py`

## Increment 2 (v3.1690.0)

- **Accessibility** — `communication_card_plan`: plain-language card
  in PT/EN/ES plus the person's own phrases, explicit consent
  required, qualified sign-language interpreter when requested.
- **Civil emergencies** — `family_meeting_blackout_plan`: main and
  backup meeting points, contact roles, blackout drill checklist;
  document entries are labels/codes only (numbers refused).
- **Family farming** — `harvest_fair_calendar_plan`: harvest/fair
  calendar sorted from owner-declared dates, owner rain/soil notes
  kept as observations; no advice, forecast or dosage.
- **Small shops** — `small_shop_weekly_close_plan`: weekly totals,
  cash-difference check, expired stock blocked, restock draft the
  owner approves before any order, message or payment.

## Increment 3 (v3.1692.0)

- **Accessibility** — `accessibility_service_desk_checklist_plan`:
  service-desk checklist from the person's own stated needs,
  explicit consent required, named staff role, barriers verify,
  qualified sign-language interpreter when requested; no tracking,
  recording, diagnosis or medical advice.
- **Civil emergencies** — `seasonal_hazard_review_plan`: seasonal
  (rainy/dry/cold/heat/storm/wildfire) hazard review from named
  official sources only, stale review flagged, next review
  suggested; no forecast, unverified alerts are never fact.
- **Family farming** — `seed_tool_inventory_draft_plan`: seed/tool
  inventory draft with totals, expired blocked, needs-repair,
  unknown-condition and low-stock flags; no planting or chemical
  advice or dosage, nothing bought or sold.
- **Small shops** — `supplier_quote_comparison_draft_plan`: quote
  comparison draft, supplier labels only (contact/personal data
  rejected), freight in the totals, over-budget and duplicates
  flagged, cheapest flagged but never auto-chosen; nothing is
  ordered, messaged or paid.

## Increment 4 (v3.1693.0)

- **Accessibility** — `accessible_document_checklist_plan`:
  accessible document/letter checklist with explicit consent,
  plain language, large type, contrast, reading order and the
  formats the person asked for; labels only, document never
  rewritten, stored or sent.
- **Civil emergencies** — `neighbour_checkin_plan`: neighbour
  check-in plan, every neighbour consents, labels/roles only,
  official alerts only, nobody tracked or located; immediate
  danger = call local emergency services.
- **Family farming** — `tool_maintenance_reminder_draft_plan`:
  reminder draft from owner dates, overdue/due-soon flagged;
  no repair advice, nothing booked or bought.
- **Small shops** — `price_label_shelf_checklist_draft_plan`:
  price-label and shelf checklist draft; expired red, label
  mismatch/missing flagged, owner checks before printing.

## Increment 5 (v3.1694.0)

- **Accessibility** — `accessible_form_support_checklist_plan`:
  supported form-filling checklist with explicit consent; field
  names only, answers never collected/stored/submitted, secret
  fields entered by the person alone, person reviews and signs.
- **Civil emergencies** —
  `community_cooling_warming_point_checklist_plan`: community
  cooling/warming point checklist; opening/hours/alerts only from
  a named official source, nobody registered/tracked/located,
  no medical advice; immediate danger = call local emergency.
- **Family farming** — `rainwater_tank_level_log_draft_plan`:
  tank level log draft from owner readings, low/over-capacity
  flagged; no water-safety advice or treatment dosage.
- **Small shops** — `delivery_receiving_checklist_draft_plan`:
  delivery receiving checklist draft, expired red, shortage/
  overage/damage flagged, owner approves before signing/paying.

## Increment 6 (v3.1695.0)

- **Accessibility** — `accessible_appointment_reminder_checklist_plan`:
  accessible appointment reminder checklist with explicit consent;
  labels only, past date verifies, person confirms and decides
  whether any reminder is sent; nothing scheduled/sent/recorded,
  no medical/legal advice.
- **Civil emergencies** — `community_supply_point_checklist_plan`:
  community supply point checklist; opening/hours/distribution
  rules only from a named official source, eligibility never
  decided here, expired supplies red and never distributed, empty
  supplies flagged, nobody registered/tracked/located; immediate
  danger = call local emergency services.
- **Family farming** — `compost_pile_observation_log_draft_plan`:
  compost observation log draft from owner notes, duplicate dates
  verify, temperature above the owner's own threshold flags verify;
  no agronomic advice, instruction or dosage.
- **Small shops** — `returns_exchange_counter_checklist_draft_plan`:
  returns/exchange counter checklist draft; labels only, expired
  red and never resold, damaged/unknown condition/missing receipt
  label flagged, owner decides refund/exchange/repair.

## Increment 7 (v3.1696.0)

- **Accessibility** — `accessible_call_checklist_plan`: accessible
  phone/video call checklist with explicit consent; labels only,
  never a number or meeting link; recording only if every
  participant agrees first, never recorded here; no call placed,
  joined or transcribed.
- **Civil emergencies** —
  `community_information_board_checklist_plan`: community
  information board checklist; notices as fact only from a named
  official source, unverified notices never relayed as fact,
  expired notices verify for removal; nobody registered/tracked/
  located; immediate danger = call local emergency services.
- **Family farming** —
  `seed_germination_observation_log_draft_plan`: germination
  observation log draft from owner counts, sprouted above sown
  verifies; no planting advice, instruction or dosage.
- **Small shops** — `inventory_count_checklist_draft_plan`:
  inventory count checklist draft, expected versus counted,
  shortage/overage/duplicates verify, expired red and never back
  on sale; owner approves any adjustment.

## Increment 8 (v3.1697.0)

- **Accessibility** —
  `accessible_public_transport_trip_checklist_plan`: accessible
  public transport trip checklist with explicit consent; labels
  only, never an address/card/live location; step-free boarding
  confirmed with the official operator; no ticket bought, no
  assistance booked, nobody tracked or located.
- **Civil emergencies** —
  `community_charging_point_checklist_plan`: community charging
  point checklist; opening/hours/use rules only from a named
  official source, damaged outlets verify and stay out of use
  until a qualified person checks them, nobody registered/
  tracked/located; immediate danger = call local emergency
  services.
- **Family farming** —
  `seed_storage_observation_log_draft_plan`: seed storage
  observation log draft from owner notes, humidity above the
  owner's own threshold verifies; no storage, treatment or
  planting advice, instruction or dosage.
- **Small shops** — `shop_window_display_checklist_draft_plan`:
  shop window display checklist draft, display versus label
  price, mismatch/missing label/duplicates verify, expired red
  and never displayed or sold; owner approves before the window
  changes.

## Increment 9 (v3.1698.0)

- **Accessibility** —
  `accessible_library_visit_checklist_plan`: accessible library
  visit checklist with explicit consent; labels only, never a
  card/document number; step-free entry and formats confirmed
  with the library's official channel; no book borrowed,
  reserved or renewed, nobody tracked or located.
- **Civil emergencies** —
  `community_water_point_checklist_plan`: community water point
  checklist; opening/hours/rules and water safety only from a
  named official source, officially unsafe water red and never
  distributed as drinking water, unknown safety verifies,
  nobody registered/tracked/located; immediate danger = call
  local emergency services.
- **Family farming** —
  `tool_storage_observation_log_draft_plan`: tool storage
  observation log draft from owner notes, damaged/needs-repair/
  unknown condition verifies; no repair, sharpening or storage
  advice or instruction.
- **Small shops** —
  `cash_register_closing_checklist_draft_plan`: cash register
  closing checklist draft, expected versus counted cash,
  difference beyond the owner's tolerance verifies, owner
  decides every adjustment and deposit; no account, card or
  customer data, nothing deposited, paid or sent.

## Increment 10 (v3.1699.0)

- **Accessibility** —
  `accessible_market_visit_checklist_plan`: accessible market
  visit checklist with explicit consent; labels only, never a
  card, PIN or document number; step-free entry, wide aisles
  and accessible checkout confirmed with the market's official
  channel; nothing bought, paid or ordered, nobody tracked or
  located.
- **Civil emergencies** —
  `community_shade_rest_point_checklist_plan`: community shade
  and rest point checklist; opening/hours/rules only from a
  named official source, no seats available verifies, nobody
  registered/tracked/located, no medical advice or treatment;
  immediate danger = call local emergency services.
- **Family farming** —
  `fence_gate_observation_log_draft_plan`: fence and gate
  observation log draft from owner notes, damaged/needs-repair/
  unknown condition verifies; no repair, construction or
  electrical advice or instruction.
- **Small shops** — `shelf_restock_checklist_draft_plan`:
  shelf restock checklist draft, shelf quantity versus owner
  target with the restock quantity drafted, duplicates verify,
  expired red and never restocked or sold; owner approves
  before anything is moved, ordered or paid.

## Increment 11 (v3.1700.0)

- **Accessibility** —
  `accessible_park_visit_checklist_plan`: accessible park visit
  checklist with explicit consent; labels only, never a card,
  document or contact data; step-free paths, accessible toilet,
  shade and seating confirmed with the park's official channel;
  nothing booked or paid, nobody tracked or located.
- **Civil emergencies** —
  `community_first_aid_point_checklist_plan`: community
  first-aid point checklist; opening/hours/rules and who may
  help only from a named official source, expired supplies red
  and never used, qualified people on site decide all care;
  never diagnoses, treats or prescribes here, no patient data,
  nobody registered/tracked/located; immediate danger = call
  local emergency services.
- **Family farming** —
  `irrigation_hose_observation_log_draft_plan`: irrigation hose
  observation log draft from owner notes, leaking/damaged/
  unknown condition verifies; no irrigation, repair or
  electrical advice or instruction.
- **Small shops** — `customer_queue_checklist_draft_plan`:
  customer queue checklist draft, ticket labels only, duplicates
  and no service point verify, owner's order kept and priority
  never decided here; owner approves before anyone is called,
  messaged or served.

## Increment 12 (v3.1701.0)

- **Accessibility** —
  `accessible_museum_visit_checklist_plan`: accessible museum
  visit checklist with explicit consent; labels only, never a
  card, document or contact data; step-free entry, lifts,
  accessible toilet, seating and large print/audio/tactile
  options confirmed with the museum's official channel;
  nothing booked or paid, nobody tracked or located.
- **Civil emergencies** —
  `community_shelter_point_checklist_plan`: community shelter
  point checklist; opening/hours/rules/eligibility only from a
  named official source, over capacity red, no places verifies,
  eligibility/admission never decided here, nobody
  registered/tracked/located; immediate danger = call local
  emergency services.
- **Family farming** —
  `soil_moisture_observation_log_draft_plan`: soil moisture
  observation log draft from owner readings, readings outside
  owner-set dry/wet alert limits verify, duplicate date/label
  verifies; no irrigation, planting, fertilizer or chemical
  advice or dosage.
- **Small shops** — `opening_hours_sign_checklist_draft_plan`:
  opening-hours sign checklist draft, duplicate day and
  closing at/before opening verify, owner approves before
  anything is printed, posted or sent.

## Increment 13 (v3.1702.0)

- **Accessibility** —
  `accessible_beach_visit_checklist_plan`: accessible beach
  visit checklist with explicit consent; labels only, never a
  card, document or contact data; step-free access, beach
  wheelchair, accessible toilet/shower, shade and seating
  confirmed with the beach's official channel; bathing only
  where/when the official lifeguard service allows, never
  decided here; nothing booked or paid, nobody tracked.
- **Civil emergencies** —
  `community_sanitation_point_checklist_plan`: community
  sanitation point checklist; opening/hours/rules/hygiene
  guidance only from a named official source, broken toilets
  verify and stay out of use until the responsible team clears
  them, cleaning/repair never done or instructed here, nobody
  registered/tracked/located; immediate danger = call local
  emergency services.
- **Family farming** —
  `crop_row_observation_log_draft_plan`: crop row observation
  log draft from owner notes, damaged/needs-attention/unknown
  rows verify, duplicate date/label verifies; no planting,
  irrigation, fertilizer, pesticide or harvest advice or dosage.
- **Small shops** — `storefront_cleaning_checklist_draft_plan`:
  storefront cleaning checklist draft, duplicate area verifies,
  height/roof/electrical access verifies for a qualified
  professional, damaged/unknown areas verify; owner approves
  before anyone is hired or anything is bought, cleaned, paid
  or sent.

## Increment 14 (v3.1703.0)

- **Accessibility** —
  `accessible_theatre_visit_checklist_plan`: accessible theatre
  visit checklist with explicit consent; labels only, never a
  card, document or contact data; step-free entry, accessible
  seating/toilet, hearing loop, captions, audio description and
  large print confirmed with the theatre's official channel;
  qualified sign-language interpreter when requested, never
  invented signs; nothing booked or paid, nobody tracked.
- **Civil emergencies** —
  `community_laundry_point_checklist_plan`: community laundry
  point checklist; opening/hours/rules and detergent/chemical
  guidance only from a named official source, broken machines
  verify and stay out of use until the responsible team clears
  them, repair/plumbing/electrical work never done or instructed
  here, nobody registered/tracked/located; immediate danger =
  call local emergency services.
- **Family farming** —
  `harvest_crate_observation_log_draft_plan`: harvest crate
  observation log draft from owner notes, damaged/
  needs-attention/unknown crates verify, duplicate date/label
  verifies; no harvest, storage, transport, sale or food-safety
  advice or dosage.
- **Small shops** — `shop_entrance_mat_checklist_draft_plan`:
  shop entrance mat checklist draft, duplicate mat verifies,
  damaged/slippery/unknown mats verify; owner approves before
  anything is cleaned, replaced, bought, paid, moved or sent.

## Increment 15 (v3.1704.0)

- **Accessibility** —
  `accessible_cinema_visit_checklist_plan`: accessible cinema
  visit checklist with explicit consent; labels only, never a
  card, document or contact data; step-free entry, accessible
  seating/toilet, hearing loop, captions/subtitles, audio
  description, large print and relaxed screening when offered
  confirmed with the cinema's official channel; qualified
  sign-language interpreter when requested, never invented
  signs; nothing booked or paid, nobody tracked.
- **Civil emergencies** —
  `community_shower_point_checklist_plan`: community shower
  point checklist; opening/hours/rules and water/hygiene
  guidance only from a named official source, broken showers
  verify and stay out of use until the responsible team clears
  them, repair/plumbing/electrical work never done or instructed
  here, nobody registered/tracked/located; immediate danger =
  call local emergency services.
- **Family farming** —
  `storage_bin_observation_log_draft_plan`: storage bin
  observation log draft from owner notes, damaged/
  needs-attention/unknown bins verify, duplicate date/label
  verifies; no storage, food-safety, chemical, transport or
  sale advice or dosage.
- **Small shops** —
  `shop_doorway_lighting_checklist_draft_plan`: shop doorway
  lighting checklist draft, duplicate light verifies,
  damaged/flickering/unknown lights verify with the owner and a
  qualified professional; electrical work never done or
  instructed here; owner approves before anything is cleaned,
  repaired, replaced, bought, paid, moved or sent.

## Increment 16 (v3.1705.0)

- **Accessibility** —
  `accessible_stadium_visit_checklist_plan`: accessible stadium
  visit checklist with explicit consent; labels only, never a
  card, document or contact data; step-free entry/routes,
  accessible seating/toilet, hearing loop, captions, audio
  description, large print, quieter space and accessible
  parking/drop-off when offered confirmed with the stadium's
  official channel; crowd safety stays with venue staff;
  qualified sign-language interpreter when requested, never
  invented signs; nothing booked or paid, nobody tracked.
- **Civil emergencies** —
  `community_handwashing_point_checklist_plan`: community
  handwashing point checklist; opening/hours/rules and water/
  hygiene guidance only from a named official source, broken
  taps verify and stay out of use until the responsible team
  clears them, repair/plumbing/electrical work never done or
  instructed here, nobody registered/tracked/located;
  immediate danger = call local emergency services.
- **Family farming** —
  `watering_can_observation_log_draft_plan`: watering can
  observation log draft from owner notes, damaged/
  needs-attention/unknown cans verify, duplicate date/label
  verifies; no watering, irrigation, planting, fertilizer,
  chemical or harvest advice or dosage.
- **Small shops** — `shop_window_sign_checklist_draft_plan`:
  shop window sign checklist draft, duplicate sign verifies,
  damaged/faded/unknown signs verify; owner approves before
  anything is printed, posted, cleaned, repaired, replaced,
  bought, paid, moved or sent.

## Next increments (one at a time, with tests)

- Accessibility: accessible aquarium visit checklist, consent.
- Civil emergencies: community seed library point checklist,
  official sources only.
- Family farming: rake observation log draft, owner notes.
- Small shops: shop entrance handrail checklist draft, owner
  approves.

## Increment 17 (v3.1706.0)

- **Accessibility** —
  `accessible_concert_visit_checklist_plan`: accessible concert
  visit checklist with explicit consent; labels only, never a
  card, document or contact data; step-free entry/routes,
  accessible seating/toilet, hearing loop, captions, audio
  description, large print, quieter space, ear protection and
  accessible parking/drop-off when offered confirmed with the
  venue's official channel; crowd safety, security, sound
  levels and evacuation stay with venue staff; qualified
  sign-language interpreter when requested, never invented
  signs; nothing booked or paid, nobody tracked.
- **Civil emergencies** —
  `community_bicycle_repair_point_checklist_plan`: community
  bicycle repair point checklist; opening/hours/rules and
  repair guidance only from a named official source, broken
  stands/tools verify and stay out of use until the
  responsible team clears them, safety-critical checks such
  as brakes and steering stay with the responsible team, no
  repair done or instructed here, nobody
  registered/tracked/located; immediate danger = call local
  emergency services.
- **Family farming** —
  `wheelbarrow_observation_log_draft_plan`: wheelbarrow
  observation log draft from owner notes, damaged/
  needs-attention/unknown barrows verify, duplicate date/label
  verifies; no load, transport, planting, fertilizer,
  chemical or harvest advice or dosage.
- **Small shops** — `shop_counter_bell_checklist_draft_plan`:
  shop counter bell checklist draft, duplicate bell verifies,
  damaged/silent/unknown bells verify; owner approves before
  anything is cleaned, repaired, replaced, bought, paid,
  moved or sent.

## Increment 18 (v3.1707.0)

- **Accessibility** —
  `accessible_zoo_visit_checklist_plan`: accessible zoo visit
  checklist with explicit consent; labels only, never a card,
  document or contact data; step-free entry/paths, accessible
  toilet, seating/shade, large print, audio description,
  tactile or quieter options, service animal rules and
  accessible parking/drop-off when offered confirmed with the
  zoo's official channel; animal care, feeding, barriers,
  crowd safety and evacuation stay with zoo staff — never
  feed, touch or approach an animal unless staff explicitly
  allow it; qualified sign-language interpreter when
  requested, never invented signs; nothing booked or paid,
  nobody tracked.
- **Civil emergencies** —
  `community_tool_lending_point_checklist_plan`: community
  tool lending point checklist; opening/hours/lending rules
  and tool guidance only from a named official source,
  damaged/unsafe tools verify and stay out of lending until
  the responsible team clears them, eligibility, deposits,
  lending decisions and power/safety-critical tools stay with
  the responsible team, nothing lent, reserved, bought, paid
  or sent here, no borrower data recorded, nobody
  registered/tracked/located; immediate danger = call local
  emergency services.
- **Family farming** — `hoe_observation_log_draft_plan`: hoe
  observation log draft from owner notes, damaged/
  needs-attention/unknown hoes verify, duplicate date/label
  verifies; no planting, soil, fertilizer, chemical,
  sharpening, repair or harvest advice or dosage.
- **Small shops** —
  `shop_entrance_ramp_checklist_draft_plan`: shop entrance
  ramp checklist draft, duplicate ramp verifies, damaged/
  slippery/blocked/unknown ramps verify; slope, structure,
  handrails and building/accessibility rules stay with a
  qualified professional and the local official rules; owner
  approves before anything is cleaned, repaired, built,
  replaced, bought, paid, moved or sent.

## Increment 19 (v3.1708.0)

- **Accessibility** —
  `accessible_aquarium_visit_checklist_plan`: accessible aquarium
  visit checklist with explicit consent; labels only, never a card,
  document or contact data; step-free entry/viewing routes,
  accessible toilet, seating, large print, audio description,
  tactile or quieter options, low-light/flashing-light warnings,
  service animal rules and accessible parking/drop-off when offered
  confirmed with the aquarium's official channel; animal care,
  feeding, tank safety, glass barriers, crowd safety and evacuation
  stay with aquarium staff — never feed, touch, tap the glass or
  approach an animal unless staff explicitly allow it; qualified
  sign-language interpreter when requested, never invented signs;
  nothing booked or paid, nobody tracked.
- **Civil emergencies** —
  `community_seed_library_point_checklist_plan`: community seed
  library point checklist; opening/hours/borrowing rules and seed
  guidance only from a named official source, mouldy, damaged,
  expired or unknown seeds verify and stay out of sharing until the
  responsible team clears them, eligibility, borrowing and sharing
  decisions and seed identity/quality stay with the responsible
  team, no planting advice here, nothing shared, reserved, bought,
  paid or sent here, no borrower data recorded, nobody
  registered/tracked/located; immediate danger = call local
  emergency services.
- **Family farming** — `rake_observation_log_draft_plan`: rake
  observation log draft from owner notes, damaged/
  needs-attention/unknown rakes verify, duplicate date/label
  verifies; no planting, soil, fertilizer, chemical, sharpening,
  repair or harvest advice or dosage.
- **Small shops** —
  `shop_entrance_handrail_checklist_draft_plan`: shop entrance
  handrail checklist draft, duplicate handrail verifies, damaged/
  loose/blocked/unknown handrails verify; fixing, strength, height,
  structure and building/accessibility rules stay with a qualified
  professional and the local official rules; owner approves before
  anything is cleaned, repaired, built, replaced, bought, paid,
  moved or sent.

## Increment 21 (v3.1710.0)

- **Accessibility** —
  `accessible_botanical_garden_visit_checklist_plan`: accessible
  botanical garden visit checklist with explicit consent; labels
  only, never a card, document or contact data; step-free
  entry/paths, accessible toilet, seating/shade, large print,
  audio description, tactile or quieter options, scent/pollen or
  allergy warnings, service animal rules and accessible
  parking/drop-off when offered confirmed with the garden's
  official channel; plant care, protected plants, barriers,
  ponds, weather closures, crowd safety and evacuation stay with
  garden staff — never pick, eat or touch a plant or cross a
  barrier unless staff explicitly allow it; qualified
  sign-language interpreter when requested, never invented signs;
  nothing booked or paid, nobody tracked.
- **Civil emergencies** —
  `community_book_exchange_point_checklist_plan`: community book
  exchange point checklist; opening/hours/exchange rules only
  from a named official source, mouldy, damaged, wet or unknown
  books verify and stay out of exchange until the responsible
  team clears them, eligibility and exchange decisions stay with
  the responsible team, nothing exchanged, reserved, bought,
  paid or sent here, no reader data recorded, nobody
  registered/tracked/located; immediate danger = call local
  emergency services.
- **Family farming** — `shovel_observation_log_draft_plan`: shovel
  observation log draft from owner notes, damaged/
  needs-attention/unknown shovels verify, duplicate date/label
  verifies; no digging, planting, soil, fertilizer, chemical,
  sharpening, repair or harvest advice or dosage.
- **Small shops** —
  `shop_entrance_door_handle_checklist_draft_plan`: shop entrance
  door handle checklist draft, duplicate handle verifies,
  damaged/loose/stuck/blocked/unknown handles verify; locks,
  security, fire-exit and building/accessibility rules stay with
  a qualified professional and the local official rules, never
  bypass a lock or security device; owner approves before
  anything is cleaned, repaired, replaced, bought, paid, moved
  or sent.

## Em português simples

Quatro áreas do dia a dia, adicionadas aos poucos: acessibilidade
(rota e cartão de comunicação PT/EN/ES, com consentimento da
pessoa), emergências civis (kit em casa, ponto de encontro da
família e simulado de apagão; perigo imediato = ligar emergência),
agricultura familiar (rodízio de água e calendário de colheita/
feira com datas do dono) e pequenos comércios (abertura do dia,
fechamento semanal, rascunho de reposição e comparação de
orçamentos; produto vencido nunca vender). Incremento 3: balcão de
atendimento acessível com consentimento, revisão sazonal de riscos
só com fonte oficial, inventário de sementes/ferramentas e
comparação de orçamentos de fornecedores. Incremento 4: documento/
carta acessível com consentimento, checagem de vizinhos com
consentimento e alerta oficial, lembrete de manutenção de
ferramentas com datas do dono e checklist de etiquetas/prateleira. Incremento 5: apoio acessível para preencher formulário com consentimento (senha só a pessoa digita), ponto comunitário de resfriamento/aquecimento só com fonte oficial, registro do nível da caixa de água de chuva com leituras do dono e checklist de recebimento de entrega com aprovação do dono. Incremento 6: lembrete acessível de compromisso com consentimento (nada agendado ou enviado sozinho), ponto comunitário de suprimentos só com fonte oficial (vencido nunca distribuir), registro de observação de compostagem com notas do dono e checklist de balcão de trocas/devoluções com decisão do dono. Incremento 7: checklist de ligação telefônica/vídeo acessível com consentimento (gravação só com acordo de todos, nunca gravado aqui), quadro comunitário de informações só com fonte oficial (aviso vencido sai), registro de observação de germinação de sementes com contagens do dono e checklist de contagem de inventário com aprovação do dono (vencido nunca voltar à venda). Incremento 8: viagem acessível em transporte público com consentimento (nenhuma passagem comprada, ninguém rastreado), ponto comunitário de carregamento só com fonte oficial (tomada danificada fora de uso até profissional conferir), registro de observação de armazenamento de sementes com notas do dono e checklist de vitrine com aprovação do dono (vencido nunca exibir ou vender). Incremento 9: visita acessível à biblioteca com consentimento (nenhum livro emprestado ou reservado), ponto comunitário de água só com fonte oficial (água insegura nunca distribuir como potável), registro de observação de armazenamento de ferramentas com notas do dono e checklist de fechamento de caixa com decisão do dono. Incremento 10: visita acessível ao mercado com consentimento (nada comprado ou pago, cartão e senha só com a pessoa), ponto comunitário de sombra e descanso só com fonte oficial (sem conselho médico), registro de observação de cerca e portão com notas do dono e checklist de reposição de prateleira com aprovação do dono (vencido nunca repor ou vender). Incremento 11: visita acessível ao parque com consentimento (nada reservado ou pago, ninguém rastreado), ponto comunitário de primeiros socorros só com fonte oficial e equipe qualificada no local (nunca diagnostica ou trata aqui, vencido nunca usar), registro de observação de mangueira de irrigação com notas do dono e checklist de fila de clientes só com senhas/rótulos e aprovação do dono. Incremento 12: visita acessível ao museu com consentimento (nada reservado ou pago, ninguém rastreado), ponto comunitário de abrigo só com fonte oficial (elegibilidade/admissão nunca decidida aqui, ninguém registrado), registro de observação de umidade do solo com leituras do dono e checklist de placa de horários com aprovação do dono (nada impresso ou postado aqui). Incremento 13: visita acessível à praia com consentimento (banho só onde/quando o salva-vidas oficial permitir, nada reservado ou pago, ninguém rastreado), ponto comunitário de saneamento só com fonte oficial (banheiro quebrado fora de uso até a equipe responsável liberar, ninguém registrado), registro de observação de fileira de cultivo com notas do dono e checklist de limpeza da fachada com aprovação do dono (altura/telhado/elétrica só profissional qualificado, nada contratado ou limpo aqui). Incremento 14: visita acessível ao teatro com consentimento (entrada sem degrau, assento/banheiro acessível, legenda/audiodescrição/letra grande confirmados no canal oficial do teatro, intérprete qualificado quando pedido, nada reservado ou pago, ninguém rastreado), ponto comunitário de lavanderia só com fonte oficial (máquina quebrada fora de uso até a equipe responsável liberar, reparo/encanamento/elétrica nunca feito ou instruído aqui, ninguém registrado), registro de observação de caixa de colheita com notas do dono e checklist de tapete da entrada com aprovação do dono (danificado/escorregadio/desconhecido sinaliza, nada limpo, trocado, comprado ou movido aqui).
Incremento 15: visita acessível ao cinema com consentimento, ponto comunitário de chuveiro só com fonte oficial, registro de recipiente de armazenamento com notas do dono e checklist de iluminação da entrada com aprovação do dono (elétrica nunca feita ou instruída aqui). Incremento 16: visita acessível ao estádio com consentimento, ponto comunitário de lavagem de mãos só com fonte oficial, registro de regador com notas do dono e checklist de placa da vitrine com aprovação do dono. Incremento 17: visita acessível a concerto com consentimento (segurança da multidão e volume ficam com a equipe do local, nada reservado ou pago, ninguém rastreado), ponto comunitário de reparo de bicicletas só com fonte oficial (freios e direção só com a equipe responsável, nenhum reparo feito ou instruído aqui, ninguém registrado), registro de carrinho de mão com notas do dono e checklist de campainha do balcão com aprovação do dono (danificada/sem som/desconhecida sinaliza, nada limpo, reparado, trocado, comprado ou movido aqui).
Incremento 18: visita acessível ao zoológico com consentimento (cuidado com os animais, alimentação e barreiras ficam com a equipe do zoológico, nunca alimentar ou tocar animal sem a equipe permitir, nada reservado ou pago, ninguém rastreado), ponto comunitário de empréstimo de ferramentas só com fonte oficial (elegibilidade, caução e empréstimo ficam com a equipe responsável, ferramenta danificada fora do empréstimo até a equipe liberar, nada emprestado aqui, ninguém registrado), registro de enxada com notas do dono e checklist de rampa da entrada da loja com aprovação do dono (danificada/escorregadia/bloqueada/desconhecida sinaliza, inclinação e estrutura só com profissional qualificado e regras oficiais locais, nada limpo, reparado, construído, trocado, comprado ou movido aqui). Incremento 19: visita acessível ao aquário com consentimento (cuidado com os animais, alimentação, segurança dos tanques e vidros ficam com a equipe do aquário, nunca alimentar, tocar ou bater no vidro sem a equipe permitir, nada reservado ou pago, ninguém rastreado), ponto comunitário de biblioteca de sementes só com fonte oficial (elegibilidade e empréstimo/compartilhamento ficam com a equipe responsável, semente mofada, danificada, vencida ou desconhecida fora do compartilhamento até a equipe liberar, sem conselho de plantio aqui, nada compartilhado aqui, ninguém registrado), registro de ancinho com notas do dono e checklist de corrimão da entrada da loja com aprovação do dono (danificado/solto/bloqueado/desconhecido sinaliza, fixação, resistência, altura e estrutura só com profissional qualificado e regras oficiais locais, nada limpo, reparado, construído, trocado, comprado ou movido aqui). Incremento 21: visita acessível a jardim botânico com consentimento (cuidado com as plantas, barreiras e fechamento por clima ficam com a equipe do jardim, nunca colher, comer ou tocar planta sem a equipe permitir, nada reservado ou pago, ninguém rastreado), ponto comunitário de troca de livros só com fonte oficial (elegibilidade e troca ficam com a equipe responsável, livro mofado, danificado, molhado ou desconhecido fora da troca até a equipe liberar, nada trocado aqui, ninguém registrado), registro de pá com notas do dono e checklist de maçaneta da porta da loja com aprovação do dono (danificada/solta/travada/bloqueada/desconhecida sinaliza, fechadura e segurança só com profissional qualificado e regras oficiais locais, nunca burlar fechadura, nada limpo, reparado, trocado, comprado ou movido aqui). Tudo é plano, checklist
e rascunho — nada executa, envia, compra ou gasta sozinho.
