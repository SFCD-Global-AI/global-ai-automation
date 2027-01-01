# Street vendor support (plan/simulation)

Grand queue increment 130, v3.1819.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `stall_day` and `vendor_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: sell_expired_food, block_emergency_access, decide_permit_eligibility, handle_hazardous_waste.

Never: sell expired food, block emergency access, decide permit eligibility, handle hazardous waste, buy/sell/pay/send/delete.

CLI: `automation-toolkit street-vendor-support`. Example: `examples/street_vendor_support_demo.py`.

Scenarios:
- Stall Setup Labels (stall_day)
- Shade Water Labels (stall_day)
- Price Sign Labels (stall_day)
- Stock Labels (stall_day)
- Hygiene Labels (stall_day)
- Queue Labels (stall_day)
- Permit Paperwork Labels (vendor_admin)
- Waste Labels (vendor_admin)
- Weather Plan Labels (vendor_admin)
- Neighbor Labels (vendor_admin)
- Cash Box Labels (vendor_admin)
- Feedback Labels (vendor_admin)
