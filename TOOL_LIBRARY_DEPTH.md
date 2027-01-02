# Tool library depth (plan/simulation)

Grand queue increment 340, v3.2029.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `tool_library_depth_work` and `tool_library_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_tool_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real tool system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit tool-library-depth`. Example: `examples/tool_library_depth_demo.py`.

Scenarios:
- Tool Intake Labels (tool_library_depth_work)
- Tool Wayfinding Labels (tool_library_depth_work)
- Tool Queue Labels (tool_library_depth_work)
- Tool Stock Labels (tool_library_depth_work)
- Tool Accessibility Labels (tool_library_depth_work)
- Tool Activity Labels (tool_library_depth_work)
- Tool Maintenance Labels (tool_library_depth_admin)
- Tool Lost Property Labels (tool_library_depth_admin)
- Tool Incident Labels (tool_library_depth_admin)
- Tool Event Labels (tool_library_depth_admin)
- Tool Volunteer Labels (tool_library_depth_admin)
- Tool Handover Labels (tool_library_depth_admin)
