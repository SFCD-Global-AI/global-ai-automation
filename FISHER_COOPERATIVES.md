# Fisher cooperatives (plan/simulation)

Grand queue increment 133, v3.1822.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `fishing_safety` and `coop_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: go_to_sea_in_storm, decide_fishing_quota, sell_unsafe_catch, repair_boat_engine_uncertified.

Never: go to sea in storm, decide fishing quota, sell unsafe catch, repair boat engine uncertified, buy/sell/pay/send/delete.

CLI: `automation-toolkit fisher-cooperatives`. Example: `examples/fisher_cooperatives_demo.py`.

Scenarios:
- Weather Check Labels (fishing_safety)
- Life Vest Labels (fishing_safety)
- Boat Check Labels (fishing_safety)
- Catch Labels (fishing_safety)
- Cold Chain Labels (fishing_safety)
- Harbor Labels (fishing_safety)
- Membership Labels (coop_admin)
- Meeting Labels (coop_admin)
- Gear Labels (coop_admin)
- Training Labels (coop_admin)
- Sales Record Labels (coop_admin)
- Feedback Labels (coop_admin)
