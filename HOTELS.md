# Hotels assistant

Increment 50 (owner queue item 15), v3.1739.0. Plan/simulation only, experimental; nothing real has run this.

Manager decides guest, privacy and safety matters; occupied-room entry, guest data/keys, card charges, eviction, repairs and biohazards stay human/professional. Fire, medical emergency or lost child stops plan for official protocol. Domains **guest_services** and **housekeeping** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `checkin_checklist_labels` (guest_services): Check-in checklist (labels only). First human action: front desk confirms booking label.
- `concierge_request_labels` (guest_services): Concierge request labels. First human action: manager approves request labels.
- `accessibility_needs_consent` (guest_services): Accessibility needs with consent. First human action: guest consents to labels shared.
- `lost_property_log` (guest_services): Lost property log labels. First human action: manager secures item.
- `room_turnover_checklist` (housekeeping): Room turnover checklist. First human action: housekeeping lead approves.
- `linen_count_log` (housekeeping): Linen count log. First human action: staff counts in person.
- `sealed_minibar_count` (housekeeping): Sealed minibar count labels. First human action: staff checks seals in person.
- `maintenance_report_draft` (housekeeping): Maintenance report draft. First human action: manager reviews report.

## Roles
- `checkin_assistant` (guest_services): Check-in assistant.
- `concierge_assistant` (guest_services): Concierge assistant.
- `accessibility_assistant` (guest_services): Accessibility assistant.
- `lost_property_assistant` (guest_services): Lost property assistant.
- `room_turnover_assistant` (housekeeping): Room turnover assistant.
- `linen_count_assistant` (housekeeping): Linen count assistant.
- `minibar_count_assistant` (housekeeping): Minibar count assistant.
- `maintenance_report_assistant` (housekeeping): Maintenance report assistant.
- `hotel_log_assistant` (both): Hotel log assistant.
- `hotel_relay_assistant` (both): Hotel relay assistant.

## Never
- enter occupied room without consent/policy
- share guest data/keys
- charge guest cards
- evict guests
- repair electrical/plumbing
- clean biohazards
- record/track guests
- buy/sell/pay/send/delete

CLI: `automation-toolkit hotels` · Module: `automation_hotels.py` · Example: `examples/hotels_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
