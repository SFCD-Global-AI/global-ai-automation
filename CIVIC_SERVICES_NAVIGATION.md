# Civic services navigation (plan/simulation)

Grand queue increment 146, v3.1835.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `service_navigation` and `service_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: decide_benefit_eligibility, submit_application_for_person, hold_original_documents, guarantee_service_outcome.

Never: decide benefit eligibility, submit application for person, hold original documents, guarantee service outcome, buy/sell/pay/send/delete.

CLI: `automation-toolkit civic-services-navigation`. Example: `examples/civic_services_navigation_demo.py`.

Scenarios:
- Service Map Labels (service_navigation)
- Document Labels (service_navigation)
- Queue Labels (service_navigation)
- Appointment Labels (service_navigation)
- Accessibility Labels (service_navigation)
- Official Channel Labels (service_navigation)
- Welcome Labels (service_admin)
- Waiting Labels (service_admin)
- Materials Labels (service_admin)
- Volunteer Labels (service_admin)
- Privacy Labels (service_admin)
- Feedback Labels (service_admin)
