# Supply-chain SBOM refresh (plan/simulation)

Grand queue increment 268, v3.1957.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `supply_chain_sbom_refresh_work` and `supply_chain_sbom_refresh_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: publish_unverified_component, claim_certification, store_signing_key, auto_fix_production.

Never: publish unverified component, claim certification, store signing key, auto fix production, buy/sell/pay/send/delete.

CLI: `automation-toolkit supply-chain-sbom-refresh`. Example: `examples/supply_chain_sbom_refresh_demo.py`.

Scenarios:
- Component inventory labels (supply_chain_sbom_refresh_work)
- Hash labels (supply_chain_sbom_refresh_work)
- License labels (supply_chain_sbom_refresh_work)
- Freshness labels (supply_chain_sbom_refresh_work)
- Gap labels (supply_chain_sbom_refresh_work)
- Evidence labels (supply_chain_sbom_refresh_work)
- Review labels (supply_chain_sbom_refresh_admin)
- Priority labels (supply_chain_sbom_refresh_admin)
- Test labels (supply_chain_sbom_refresh_admin)
- Language labels (supply_chain_sbom_refresh_admin)
- Accessibility labels (supply_chain_sbom_refresh_admin)
- Feedback labels (supply_chain_sbom_refresh_admin)
