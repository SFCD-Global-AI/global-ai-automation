# Community radio (plan/simulation)

Grand queue increment 159, v3.1848.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `radio_programs` and `radio_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: broadcast_unverified_news, record_person_without_consent, operate_transmitter_uncertified, sell_airtime_without_authority.

Never: broadcast unverified news, record person without consent, operate transmitter uncertified, sell airtime without authority, buy/sell/pay/send/delete.

CLI: `automation-toolkit community-radio`. Example: `examples/community_radio_demo.py`.

Scenarios:
- Program Labels (radio_programs)
- Interview Consent Labels (radio_programs)
- Music Labels (radio_programs)
- News Labels (radio_programs)
- Language Labels (radio_programs)
- Accessibility Labels (radio_programs)
- Schedule Labels (radio_admin)
- Volunteer Labels (radio_admin)
- Equipment Labels (radio_admin)
- Archive Labels (radio_admin)
- Privacy Labels (radio_admin)
- Feedback Labels (radio_admin)
