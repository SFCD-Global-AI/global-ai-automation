# Community newspapers (plan/simulation)

Grand queue increment 160, v3.1849.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `newsroom_labels` and `paper_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: publish_unverified_story, photograph_person_without_consent, reveal_confidential_source, sell_advertising_without_authority.

Never: publish unverified story, photograph person without consent, reveal confidential source, sell advertising without authority, buy/sell/pay/send/delete.

CLI: `automation-toolkit community-newspapers`. Example: `examples/community_newspapers_demo.py`.

Scenarios:
- Story Labels (newsroom_labels)
- Interview Consent Labels (newsroom_labels)
- Photo Labels (newsroom_labels)
- Fact Check Labels (newsroom_labels)
- Language Labels (newsroom_labels)
- Accessibility Labels (newsroom_labels)
- Schedule Labels (paper_admin)
- Volunteer Labels (paper_admin)
- Archive Labels (paper_admin)
- Distribution Labels (paper_admin)
- Privacy Labels (paper_admin)
- Feedback Labels (paper_admin)
