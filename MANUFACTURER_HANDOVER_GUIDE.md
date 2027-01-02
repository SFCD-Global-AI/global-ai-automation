# Manufacturer handover guide (plan/simulation)

Grand queue increment 296, v3.1985.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `manufacturer_handover_guide_work` and `manufacturer_handover_guide_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: transfer_credentials, certify_safety, delete_records, enable_motion.

Never: transfer credentials, certify safety, delete records, enable motion, buy/sell/pay/send/delete.

CLI: `automation-toolkit manufacturer-handover-guide`. Example: `examples/manufacturer_handover_guide_demo.py`.

Scenarios:
- Inventory labels (manufacturer_handover_guide_work)
- Version labels (manufacturer_handover_guide_work)
- Known Limit labels (manufacturer_handover_guide_work)
- Open Issue labels (manufacturer_handover_guide_work)
- Training labels (manufacturer_handover_guide_work)
- Support Contact labels (manufacturer_handover_guide_work)
- Rollback labels (manufacturer_handover_guide_admin)
- Evidence labels (manufacturer_handover_guide_admin)
- Access Transfer labels (manufacturer_handover_guide_admin)
- Maintenance labels (manufacturer_handover_guide_admin)
- Feedback labels (manufacturer_handover_guide_admin)
- Acceptance Draft labels (manufacturer_handover_guide_admin)
