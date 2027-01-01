# Export plan as PDF/print draft (plan/simulation)

Grand queue increment 115, v3.1804.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `export_draft` and `print_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: export_personal_data_without_consent, remove_safety_warnings, signature_forgery, send_export_automatically.

Never: export personal data without consent, remove safety warnings, forge signatures, auto-send exports, buy/sell/pay/send/delete.

CLI: `automation-toolkit plan-export-print`. Example: `examples/plan_export_print_demo.py`.

Scenarios:
- One-Page Summary Labels (export_draft)
- Full Plan Labels (export_draft)
- Checklist Print Labels (export_draft)
- Large-Print Labels (export_draft)
- Plain-Language Labels (export_draft)
- Bilingual Header Labels (export_draft)
- Evidence Appendix Labels (print_admin)
- Redaction Check Labels (print_admin)
- File Name Labels (print_admin)
- Copies Count Labels (print_admin)
- Printer Queue Labels (print_admin)
- Archive Copy Labels (print_admin)
