# Reforestation robots depth (plan/simulation)

Grand queue increment 313, v3.2002.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `reforestation_robots_depth_work` and `reforestation_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: spray_herbicide, cut_or_burn_vegetation, choose_species_or_site_alone, handle_wildlife.

Never: spray herbicide, cut or burn vegetation, choose species or site alone, handle wildlife, buy/sell/pay/send/delete.

CLI: `automation-toolkit reforestation-robots-depth`. Example: `examples/reforestation_robots_depth_demo.py`.

Scenarios:
- Native Seedling labels (reforestation_robots_depth_work)
- Direct Seeding labels (reforestation_robots_depth_work)
- Seedling Watering labels (reforestation_robots_depth_work)
- Nursery Triage labels (reforestation_robots_depth_work)
- Survival Monitoring labels (reforestation_robots_depth_work)
- Canopy labels (reforestation_robots_depth_work)
- Soil Moisture labels (reforestation_robots_depth_admin)
- Wildlife Sign labels (reforestation_robots_depth_admin)
- Erosion labels (reforestation_robots_depth_admin)
- Volunteer labels (reforestation_robots_depth_admin)
- Incident labels (reforestation_robots_depth_admin)
- Handover labels (reforestation_robots_depth_admin)
