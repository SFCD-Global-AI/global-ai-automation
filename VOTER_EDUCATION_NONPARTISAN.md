# Voter education (nonpartisan) (plan/simulation)

Grand queue increment 145, v3.1834.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `voter_education` and `education_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: tell_person_how_to_vote, handle_ballot, decide_voter_eligibility, collect_voter_documents.

Never: tell person how to vote, handle ballot, decide voter eligibility, collect voter documents, buy/sell/pay/send/delete.

CLI: `automation-toolkit voter-education-nonpartisan`. Example: `examples/voter_education_nonpartisan_demo.py`.

Scenarios:
- Registration Steps Labels (voter_education)
- Polling Place Labels (voter_education)
- Ballot Words Labels (voter_education)
- Accessibility Labels (voter_education)
- Deadline Labels (voter_education)
- Official Source Labels (voter_education)
- Enrollment Labels (education_admin)
- Attendance Labels (education_admin)
- Materials Labels (education_admin)
- Trainer Labels (education_admin)
- Question Labels (education_admin)
- Feedback Labels (education_admin)
