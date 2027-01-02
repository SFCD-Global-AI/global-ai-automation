# Sector guide: hotel (plan/simulation)

Grand queue increment 289, v3.1978.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_hotel_work` and `sector_guide_hotel_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: collect_guest_data, enter_occupied_room_alone, decide_refund, repair_gas_or_electrical.

Never: collect guest data, enter occupied room alone, decide refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-hotel`. Example: `examples/sector_guide_hotel_demo.py`.

Scenarios:
- Front Desk labels (sector_guide_hotel_work)
- Accessible Room labels (sector_guide_hotel_work)
- Lost Property labels (sector_guide_hotel_work)
- Housekeeping labels (sector_guide_hotel_work)
- Linen labels (sector_guide_hotel_work)
- Minibar Sealed labels (sector_guide_hotel_work)
- Maintenance labels (sector_guide_hotel_admin)
- Breakfast labels (sector_guide_hotel_admin)
- Event Room labels (sector_guide_hotel_admin)
- Checkout labels (sector_guide_hotel_admin)
- Feedback labels (sector_guide_hotel_admin)
- Emergency Info labels (sector_guide_hotel_admin)
