# Library robots depth (plan/simulation)

Grand queue increment 321, v3.2010.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `library_robots_depth_work` and `library_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_library_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real library system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit library-robots-depth`. Example: `examples/library_robots_depth_demo.py`.

Scenarios:
- Library Intake Labels (library_robots_depth_work)
- Library Wayfinding Labels (library_robots_depth_work)
- Library Queue Labels (library_robots_depth_work)
- Library Stock Labels (library_robots_depth_work)
- Library Accessibility Labels (library_robots_depth_work)
- Library Activity Labels (library_robots_depth_work)
- Library Maintenance Labels (library_robots_depth_admin)
- Library Lost Property Labels (library_robots_depth_admin)
- Library Incident Labels (library_robots_depth_admin)
- Library Event Labels (library_robots_depth_admin)
- Library Volunteer Labels (library_robots_depth_admin)
- Library Handover Labels (library_robots_depth_admin)
