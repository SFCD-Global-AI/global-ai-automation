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

## Next increments (one at a time, with tests)

- Accessibility: service-desk checklist with consent.
- Civil emergencies: seasonal hazard review, official sources.
- Family farming: seed and tool inventory draft.
- Small shops: supplier quote comparison draft.

## Em português simples

Quatro áreas do dia a dia, adicionadas aos poucos: acessibilidade
(rota e cartão de comunicação PT/EN/ES, com consentimento da
pessoa), emergências civis (kit em casa, ponto de encontro da
família e simulado de apagão; perigo imediato = ligar emergência),
agricultura familiar (rodízio de água e calendário de colheita/
feira com datas do dono) e pequenos comércios (abertura do dia,
fechamento semanal e rascunho de reposição; produto vencido nunca
vender). Tudo é plano e checklist — nada executa, envia ou gasta
sozinho.
