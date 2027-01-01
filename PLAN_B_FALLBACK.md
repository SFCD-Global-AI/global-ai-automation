# Plan-B fallback test (plan/simulation)

Grand queue increment 118, v3.1807.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `fallback_plan` and `fallback_test` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: safety_fallback_removal, test_on_real_emergency, approval_stop_omission, hide_fallback_failure.

Never: disable safety fallback, test on a real emergency, skip approval stop, hide fallback failure, buy/sell/pay/send/delete.

CLI: `automation-toolkit plan-b-fallback`. Example: `examples/plan_b_fallback_demo.py`.

Scenarios:
- Fallback Trigger Labels (fallback_plan)
- Backup Route Labels (fallback_plan)
- Backup Contact Labels (fallback_plan)
- Backup Supply Labels (fallback_plan)
- Manual Checklist Labels (fallback_plan)
- Degraded Mode Labels (fallback_plan)
- Fallback Drill Labels (fallback_test)
- Timing Labels (fallback_test)
- Failure Injection Labels (fallback_test)
- Recovery Labels (fallback_test)
- Lessons Labels (fallback_test)
- Fallback Feedback Labels (fallback_test)
