# Bug report templates (plan/simulation)

Grand queue increment 299, v3.1988.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `bug_report_templates_work` and `bug_report_templates_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: include_credentials, publish_personal_data, auto_fix_production, claim_fixed_without_test.

Never: include credentials, publish personal data, auto-fix production, claim fixed without test, buy/sell/pay/send/delete.

CLI: `automation-toolkit bug-report-templates`. Example: `examples/bug_report_templates_demo.py`.

Scenarios:
- Summary labels (bug_report_templates_work)
- Step labels (bug_report_templates_work)
- Expected labels (bug_report_templates_work)
- Actual labels (bug_report_templates_work)
- Environment labels (bug_report_templates_work)
- Version labels (bug_report_templates_work)
- Evidence labels (bug_report_templates_admin)
- Severity Draft labels (bug_report_templates_admin)
- Accessibility Impact labels (bug_report_templates_admin)
- Language labels (bug_report_templates_admin)
- Workaround labels (bug_report_templates_admin)
- Privacy Check labels (bug_report_templates_admin)
