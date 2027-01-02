# Port logistics shadow (plan/simulation)

Grand queue increment 324, v3.2013.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `port_logistics_shadow_work` and `port_logistics_shadow_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_port_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real port system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit port-logistics-shadow`. Example: `examples/port_logistics_shadow_demo.py`.

Scenarios:
- Port Intake Labels (port_logistics_shadow_work)
- Port Wayfinding Labels (port_logistics_shadow_work)
- Port Queue Labels (port_logistics_shadow_work)
- Port Stock Labels (port_logistics_shadow_work)
- Port Accessibility Labels (port_logistics_shadow_work)
- Port Activity Labels (port_logistics_shadow_work)
- Port Maintenance Labels (port_logistics_shadow_admin)
- Port Lost Property Labels (port_logistics_shadow_admin)
- Port Incident Labels (port_logistics_shadow_admin)
- Port Event Labels (port_logistics_shadow_admin)
- Port Volunteer Labels (port_logistics_shadow_admin)
- Port Handover Labels (port_logistics_shadow_admin)
