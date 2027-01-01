# Local history archives (plan/simulation)

Grand queue increment 161, v3.1850.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `archive_items` and `archive_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: destroy_original_record, publish_private_record, sell_archive_item, handle_fragile_original_untrained.

Never: destroy original record, publish private record, sell archive item, handle fragile original untrained, buy/sell/pay/send/delete.

CLI: `automation-toolkit local-history-archives`. Example: `examples/local_history_archives_demo.py`.

Scenarios:
- Photo Labels (archive_items)
- Document Labels (archive_items)
- Oral History Consent Labels (archive_items)
- Map Labels (archive_items)
- Artifact Labels (archive_items)
- Newspaper Labels (archive_items)
- Catalog Labels (archive_admin)
- Loan Labels (archive_admin)
- Digitization Queue Labels (archive_admin)
- Privacy Labels (archive_admin)
- Volunteer Labels (archive_admin)
- Feedback Labels (archive_admin)
