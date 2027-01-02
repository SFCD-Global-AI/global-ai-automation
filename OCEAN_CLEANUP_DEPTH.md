# Ocean cleanup depth (plan/simulation)

Grand queue increment 306, v3.1995.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `ocean_cleanup_depth_work` and `ocean_cleanup_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: handle_hazardous_waste, touch_wildlife, enter_surf_or_current, dive_recovery.

Never: handle hazardous waste, touch wildlife, enter surf or current, dive recovery, buy/sell/pay/send/delete.

CLI: `automation-toolkit ocean-cleanup-depth`. Example: `examples/ocean_cleanup_depth_demo.py`.

Scenarios:
- Dry Beach Litter labels (ocean_cleanup_depth_work)
- Floating Debris labels (ocean_cleanup_depth_work)
- River Mouth labels (ocean_cleanup_depth_work)
- Mangrove Path labels (ocean_cleanup_depth_work)
- Ghost Net Report labels (ocean_cleanup_depth_work)
- Coastal Survey labels (ocean_cleanup_depth_work)
- Sorting labels (ocean_cleanup_depth_admin)
- Post Storm labels (ocean_cleanup_depth_admin)
- Wildlife Report labels (ocean_cleanup_depth_admin)
- Waste Handover labels (ocean_cleanup_depth_admin)
- Incident labels (ocean_cleanup_depth_admin)
- Volunteer labels (ocean_cleanup_depth_admin)
