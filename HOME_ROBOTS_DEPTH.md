# Home robots depth (plan/simulation)

Grand queue increment 317, v3.2006.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `home_robots_depth_work` and `home_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: unlock_door, disable_alarm_or_camera, share_access_codes, repair_gas_or_electrical.

Never: unlock door, disable alarm or camera, share access codes, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit home-robots-depth`. Example: `examples/home_robots_depth_demo.py`.

Scenarios:
- Morning Routine labels (home_robots_depth_work)
- Energy Saving labels (home_robots_depth_work)
- Climate Comfort labels (home_robots_depth_work)
- Appliance Schedule labels (home_robots_depth_work)
- Door Window Reminder labels (home_robots_depth_work)
- Smoke Co Test labels (home_robots_depth_work)
- Travel Checklist labels (home_robots_depth_admin)
- Visitor Reminder labels (home_robots_depth_admin)
- Cleaning labels (home_robots_depth_admin)
- Accessibility labels (home_robots_depth_admin)
- Incident labels (home_robots_depth_admin)
- Handover labels (home_robots_depth_admin)
