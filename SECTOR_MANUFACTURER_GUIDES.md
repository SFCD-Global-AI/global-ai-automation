# Sector test guides and manufacturer connection guide

Refinement increment 72, v3.1761.0. Plan/simulation only, experimental; nothing real has run this.

Step-by-step sector test guides (school, farm, shop, hospital logistics, beach) and manufacturer connection guide (certified adapter, shadow pilot first, emergency stop, handover); sector guides and manufacturer guide strictly apart. Domains **sector_guides** and **manufacturer_guide** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `school_guide` (sector_guides): School test guide draft. First human action: school names responsible teacher.
- `farm_guide` (sector_guides): Farm test guide draft. First human action: farmer names responsible person.
- `shop_guide` (sector_guides): Shop test guide draft. First human action: owner names responsible person.
- `hospital_guide` (sector_guides): Hospital logistics test guide. First human action: hospital names responsible clinician.
- `beach_guide` (manufacturer_guide): Beach lifesaving test guide. First human action: lifeguard service names lead.
- `adapter_checklist` (manufacturer_guide): Certified adapter checklist. First human action: manufacturer declares adapter.
- `shadow_pilot_steps` (manufacturer_guide): Shadow pilot steps draft. First human action: manufacturer + owner approve.
- `handover_checklist` (manufacturer_guide): Handover checklist draft. First human action: manufacturer + owner sign off.

## Never
- command real robots
- skip supervised shadow pilot
- certify manufacturers
- operate without legal basis/insurance
- buy/sell/pay/send/delete

CLI: `automation-toolkit sector-manufacturer-guides` · Module: `automation_sector_manufacturer_guides.py` · Example: `examples/sector_manufacturer_guides_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
