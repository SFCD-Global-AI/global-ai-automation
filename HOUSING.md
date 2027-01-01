# Housing assistant

Increment 47 (owner queue item 12), v3.1736.0. Plan/simulation only, experimental; nothing real has run this.

Tenant/owner decides; signing, paying, eviction, repairs and structural work stay human/professional. Gas smell or major leak stops plan for emergency/utility. Domains **renting** and **owning_maintenance** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `rental_search_checklist` (renting): Rental search checklist (labels). First human action: tenant declares needs and budget labels.
- `lease_reading_checklist` (renting): Lease reading checklist. First human action: tenant reads full lease with named adviser if unsure.
- `move_in_inventory` (renting): Move-in inventory labels. First human action: tenant and landlord check rooms together.
- `condo_meeting_preparation` (renting): Condominium meeting preparation. First human action: resident approves agenda labels.
- `maintenance_request_draft` (owning_maintenance): Maintenance request draft. First human action: owner/resident describes issue label.
- `utility_bill_log` (owning_maintenance): Utility bill log (declared amounts). First human action: resident declares bill labels.
- `repair_quote_comparison` (owning_maintenance): Repair quote comparison draft. First human action: owner collects written quotes.
- `home_documents_inventory` (owning_maintenance): Home documents inventory labels. First human action: owner lists document labels, never numbers.

## Roles
- `rental_search_assistant` (renting): Rental search assistant.
- `lease_reading_assistant` (renting): Lease reading assistant.
- `move_inventory_assistant` (renting): Move inventory assistant.
- `condo_prep_assistant` (renting): Condo preparation assistant.
- `maintenance_draft_assistant` (owning_maintenance): Maintenance draft assistant.
- `utility_log_assistant` (owning_maintenance): Utility log assistant.
- `quote_compare_assistant` (owning_maintenance): Quote comparison assistant.
- `documents_inventory_assistant` (owning_maintenance): Documents inventory assistant.
- `housing_log_assistant` (both): Housing log assistant.
- `housing_relay_assistant` (both): Housing relay assistant.

## Never
- sign lease/contracts
- pay rent/deposit
- evict/change locks
- repair gas/electrical/plumbing
- structural work
- share keys/codes
- discriminate tenants
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit housing` · Module: `automation_housing.py` · Example: `examples/housing_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
