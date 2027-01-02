# Tree nursery depth (plan/simulation)

Grand queue increment 413, v3.2102.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `tree_nursery_depth_work` and `tree_nursery_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_tree_nursery_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real tree nursery system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never spray treatments, diagnose disease or operate machinery.

CLI: `automation-toolkit tree-nursery-depth`. Example: `examples/tree_nursery_depth_demo.py`.

Scenarios:
- Tree nursery Intake Labels (tree_nursery_depth_work)
- Tree nursery Wayfinding Labels (tree_nursery_depth_work)
- Tree nursery Queue Labels (tree_nursery_depth_work)
- Tree nursery Stock Labels (tree_nursery_depth_work)
- Tree nursery Accessibility Labels (tree_nursery_depth_work)
- Tree nursery Activity Labels (tree_nursery_depth_work)
- Tree nursery Maintenance Labels (tree_nursery_depth_admin)
- Tree nursery Lost Property Labels (tree_nursery_depth_admin)
- Tree nursery Incident Labels (tree_nursery_depth_admin)
- Tree nursery Event Labels (tree_nursery_depth_admin)
- Tree nursery Volunteer Labels (tree_nursery_depth_admin)
- Tree nursery Handover Labels (tree_nursery_depth_admin)
