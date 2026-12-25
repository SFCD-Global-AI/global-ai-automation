# Trusted core contract

Philosophy: Automate what is useful. Verify what is uncertain.
Stop what is unsafe. Keep humans in control.

Invariants (ChatGPT + Meta AI audit, 2026-12-25):
1. Deny by default; least privilege; switches are real booleans only.
2. Approval is bound to the exact plan/content hash, identity,
   resource, policy version and expiry; single use.
3. Dry-run by default: zero side effects, same validation as real.
4. Undo planned before executing; irreversible needs explicit
   confirmation; uncertain outcome reconciles before repeating.
5. Audit: unique operation id, decisions/approvals/refusals/results,
   hash-chained, no secrets, minimized personal data.
6. Kill switch: persistent stop, blocks new operations, revokes
   pending approvals, restart only with explicit authorization.
   Physical equipment needs an independent physical stop.
7. AI proposes; it never grants itself permission, changes the
   policies that restrict it, or replaces safety mechanisms.
8. Evidence gate: contradiction or stale evidence suspends decisions.
9. Humanoids: levels 0 checklist, 1 simulation, 2 telemetry are our
   scope; physical control belongs to certified manufacturer layers.

Maturity: experimental / preview / stable / deprecated. Stable means
contract-tested, not "worked in one example".

## Minimal human intervention (San, 2026-12-25)

Goal: the least human intervention possible. Humans step in only on
errors, problems, contradictions, risk or irreversible actions.
Everything safe, reversible and inside owner-approved limits runs by
itself, with audit and reports. The owner sets the boundaries once;
the system works inside them and escalates only exceptions:
error, conflict, stale evidence, limit reached, unknown outcome,
high risk, or anything irreversible.
