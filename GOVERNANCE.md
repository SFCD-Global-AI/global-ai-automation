# Governance: protecting the project from bad faith

Open to everyone with good intent — and defended against bad faith.

## How contributions enter
- Every change arrives as a pull request or issue. Nothing merges
  directly to `main` without review and green tests.
- `main` is protected: required checks, no force-push, no deletion.
- Automated actions (purchases, payments, sending, deleting) stay
  opt-in, off by default, with limits, confirmation and audit — a
  malicious recipe cannot turn them on for anyone else.
- Recipes are data and reviewed code, never arbitrary code execution
  from strangers: no eval/exec/pickle, allowlists, trust tiers
  (official / community-reviewed / experimental), revocation list.
- Dependencies: zero in the core. Any future dependency needs review,
  pinning and supply-chain checks (SBOM, signed releases).

## Conduct and moderation
- Code of Conduct applies everywhere (repo, issues, discussions).
- Spam, scams, harassment, impersonation and malicious links are
  removed; repeat offenders are blocked and reported to the platform.
- Security reports go through private disclosure (SECURITY.md),
  never public exploit drops. Coordinated disclosure, credit given.
- Maintainer decisions are recorded in issues/CHANGELOG with reasons.
  Disagreement is welcome; sabotage is not.

## Anti-abuse by design
- No weapons, no surveillance of third parties, no spam/scraping
  abuse, no bypassing platform rules or safety systems — contributions
  that enable these are rejected, however clever.
- Safety-critical areas (medical, industrial, energized, robots) stay
  plan/checklist/alert only, with qualified human supervision.
- Secrets and personal data never enter the repo; scanners and review
  check every contribution.
- Releases are versioned and reproducible; a compromised release is
  yanked, disclosed and replaced.

## If something goes wrong
Report privately via SECURITY.md. Maintainers can revert, revoke
recipes, block accounts and publish an advisory. The project stays
open — bad-faith actors lose access, good contributors keep it.

## Use policy (San, 2026-12-25)

SFCD GLOBAL AI AUTOMATION for general-purpose use is for everything legitimate:
home, work, study, business, health routines, industry, hospitals
(planning/supervision), supermarkets, services, robots with human
supervision, internet tasks, accessibility, caregivers, communities.

Never for harm: weapons, attacks, fraud/scams, theft, harassment,
surveillance of people without consent, bypassing security, illegal
activity, or anything designed to hurt people. Dangerous requests are
refused by design (see `use_policy_check`), not by discretion.
