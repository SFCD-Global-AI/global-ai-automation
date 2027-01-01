# Warehouse ergonomics labels (plan/simulation)

Grand queue increment 128, v3.1817.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `ergonomics_labels` and `warehouse_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: certify_workplace_safety, operate_forklift, lift_heavy_load_alone, ignore_injury_report.

Never: certify workplace safety, operate forklift, lift heavy load alone, ignore injury report, buy/sell/pay/send/delete.

CLI: `automation-toolkit warehouse-ergonomics-labels`. Example: `examples/warehouse_ergonomics_labels_demo.py`.

Scenarios:
- Lifting Label Check (ergonomics_labels)
- Posture Reminder Labels (ergonomics_labels)
- Break Rota Labels (ergonomics_labels)
- Aisle Width Labels (ergonomics_labels)
- Lighting Labels (ergonomics_labels)
- Noise Labels (ergonomics_labels)
- Heat Labels (warehouse_admin)
- Trolley Check Labels (warehouse_admin)
- Incident Labels (warehouse_admin)
- Training Labels (warehouse_admin)
- Equipment Labels (warehouse_admin)
- Ergonomics Feedback Labels (warehouse_admin)
