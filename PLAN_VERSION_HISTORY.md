# Plan version history (plan/simulation)

Grand queue increment 116, v3.1805.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `history_record` and `history_review` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: rewrite_history_silently, delete_audit_trail, approve_own_change, restore_without_owner.

Never: silently rewrite history, delete audit trail, self-approve changes, restore without owner, buy/sell/pay/send/delete.

CLI: `automation-toolkit plan-version-history`. Example: `examples/plan_version_history_demo.py`.

Scenarios:
- Version Label Record (history_record)
- Change Reason Labels (history_record)
- Author Role Labels (history_record)
- Approval Record (history_record)
- Rollback Point Labels (history_record)
- Diff Summary Labels (history_record)
- Restore Draft Labels (history_review)
- Compare Versions Labels (history_review)
- Archive Old Labels (history_review)
- Retention Labels (history_review)
- Audit Export Labels (history_review)
- History Feedback Labels (history_review)
