# Safety report templates (plan/simulation)

Grand queue increment 300, v3.1989.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `safety_report_templates_work` and `safety_report_templates_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: conceal_hazard, restart_alone, publish_personal_data, certify_safe.

Never: conceal hazard, restart alone, publish personal data, certify safe, buy/sell/pay/send/delete.

CLI: `automation-toolkit safety-report-templates`. Example: `examples/safety_report_templates_demo.py`.

Scenarios:
- Hazard labels (safety_report_templates_work)
- Affected labels (safety_report_templates_work)
- Severity Draft labels (safety_report_templates_work)
- Stop Condition labels (safety_report_templates_work)
- Responsible Role labels (safety_report_templates_work)
- Evidence labels (safety_report_templates_work)
- Consent labels (safety_report_templates_admin)
- Immediate Action Draft labels (safety_report_templates_admin)
- Review labels (safety_report_templates_admin)
- Rollback labels (safety_report_templates_admin)
- Disclosure Draft labels (safety_report_templates_admin)
- Closure labels (safety_report_templates_admin)
