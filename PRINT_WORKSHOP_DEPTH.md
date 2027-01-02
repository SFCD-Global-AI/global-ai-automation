# Print workshop depth (plan/simulation)

Grand queue increment 394, v3.2083.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `print_workshop_depth_work` and `print_workshop_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_print_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real print workshop system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate presses, handle solvents or repair machinery.

CLI: `automation-toolkit print-workshop-depth`. Example: `examples/print_workshop_depth_demo.py`.

Scenarios:
- Print workshop Intake Labels (print_workshop_depth_work)
- Print workshop Wayfinding Labels (print_workshop_depth_work)
- Print workshop Queue Labels (print_workshop_depth_work)
- Print workshop Stock Labels (print_workshop_depth_work)
- Print workshop Accessibility Labels (print_workshop_depth_work)
- Print workshop Activity Labels (print_workshop_depth_work)
- Print workshop Maintenance Labels (print_workshop_depth_admin)
- Print workshop Lost Property Labels (print_workshop_depth_admin)
- Print workshop Incident Labels (print_workshop_depth_admin)
- Print workshop Event Labels (print_workshop_depth_admin)
- Print workshop Volunteer Labels (print_workshop_depth_admin)
- Print workshop Handover Labels (print_workshop_depth_admin)
