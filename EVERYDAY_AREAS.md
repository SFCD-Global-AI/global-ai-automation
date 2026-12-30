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

## Next increments (one at a time, with tests)

- Accessibility: plain-language communication card PT/EN/ES.
- Civil emergencies: family meeting-point plan + blackout drill.
- Family farming: harvest/fair calendar with owner dates.
- Small shops: weekly close + restock draft (owner approves).

## Em português simples

Quatro áreas do dia a dia, adicionadas aos poucos: acessibilidade
(com consentimento da pessoa), emergências civis (preparação em casa;
perigo imediato = ligar emergência), agricultura familiar (rodízio
de água dentro do limite do dono) e pequenos comércios (abertura do
dia; produto vencido nunca vender). Tudo é plano e checklist — nada
executa, envia ou gasta sozinho.
