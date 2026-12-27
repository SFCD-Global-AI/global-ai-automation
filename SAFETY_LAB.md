# GLOBAL AI AUTOMATION — safety lab — audit, undo, duplicates, priority, gate

Planning/checking helpers first. Nothing is executed, sent, bought, paid
or deleted by these helpers themselves; a human reads the plan and decides.
The supervised transaction only calls handlers the caller supplies, after
the gate, with dry-run as the default.

Run it: `automation-toolkit safety-lab` or `python examples/safety_lab.py`,
or press the button in the one-button app (`automation-toolkit app`).

- `deduplicate_actions(actions, window_seconds=300)` — drops repeated
  actions inside a time window, keeping the first; reports which kept
  action each duplicate matched. Missing/contradictory fields are never
  guessed.
- `rollback_plan(executed_actions)` — reverse-order undo steps for
  completed actions. Irreversible or unknown-undo actions go to manual
  review; high-risk undo steps require owner approval.
- `build_audit_chain(events)` — SHA-256 hash chain; `verify()` detects
  later tampering with any record.
- `prioritize_actions(actions, now=...)` — ranks by impact, urgency,
  effort, risk and deadline. High-risk actions are penalized and flagged
  as requiring approval.
- `assess_execution_gate(action, policy=..., now=...)` — green/yellow/red
  gate: blocked types, missing target/requester, amount and blast-radius
  limits, confidence, freeze window, sensitive/external data, undo status
  and approval validity (self-approval and expired approval never count).
  The audit event is redacted (tokens, passwords, emails masked).
- `run_supervised_transaction(actions, handlers, undo_handlers, ...)` —
  dry-run by default; yellow waits for valid human approval, red never
  runs, duplicate ids block, a failure rolls completed steps back in
  reverse order (irreversible or missing undo handler = manual review),
  and every step is recorded in a verifiable audit chain.

- `plan_supervised_batch(actions, max_parallel=4, ...)` — plans
  green/yellow/red execution waves respecting dependencies and resource
  locks, detects cycles and unknown dependencies, reports the critical
  path and rollback order. Plan only: nothing runs.
- `reconcile_supervised_state(desired, observed, handlers, ...)` —
  reconciles desired vs observed state under the gate; dry-run by
  default, prune (delete) off by default and approval-gated, a failure
  rolls completed steps back in reverse order or goes to manual review,
  and every step is recorded in a verifiable audit chain.

- `grant_supervised_access(requests, existing_grants, handlers, ...)` —
  least-privilege access under the gate; dry-run by default, denied scopes
  and existing deny policies always win, sensitive scopes need MFA and a
  different human approver (never the subject), grants expire, only the
  missing scopes are granted, a failure revokes previous grants in reverse
  order or goes to manual review, and every step is recorded in a
  verifiable, redacted audit chain.
- `resolve_supervised_conflicts(base, local, remote, handlers, ...)` —
  three-way conflict resolution under the gate; dry-run by default,
  disjoint fields auto-merge, same-field and delete-vs-modify conflicts
  wait for a human resolution, protected fields need explicit resolution
  and approval, a failure restores the remote snapshot in reverse order or
  goes to manual review, and every step is recorded in a verifiable,
  redacted audit chain.

- `dispatch_supervised_notifications(messages, consent_records, ...)` —
  notifications under the gate; dry-run by default, consent/opt-out always
  wins, marketing needs approval, quiet hours, rate limits, expiry, cost
  caps and sensitive-data blocks, a failure rolls back in reverse order or
  goes to manual review, and every step is recorded in a verifiable,
  redacted audit chain.
- `reserve_supervised_capacity(requests, pools, ...)` — capacity
  reservations under the gate; dry-run by default, pool limits and
  exclusive conflicts block, overcommit/large/protected/long reservations
  need human approval, expiry and idempotency are honored, a failure
  releases in reverse order or goes to manual review, and every step is
  recorded in a verifiable, redacted audit chain.

- `authorize_supervised_payments(payments, accounts, ...)` — payments
  under the gate; dry-run by default, balance/daily-limit/currency/fraud
  checks, sanctioned beneficiaries block, instant payments need human
  approval, idempotency keys deduplicate, a failure refunds in reverse
  order or goes to manual review, and every step is recorded in a
  verifiable, redacted audit chain. By itself it pays nothing.
- `transfer_supervised_data(transfers, ...)` — data transfers under the
  gate; dry-run by default, sensitive fields need consent and encryption,
  checksum and record limits are enforced, external transfers and
  delete-source need approval, and every step is recorded in the audit
  chain. By itself it moves nothing.
- `run_sector_workflow(sector, requests, ...)` and the 64
  `supervise_<sector>` wrappers — sector workflows (healthcare to
  public safety, including aviation, rail, postal, waste management,
  recycling, forestry, fisheries, wildlife, pharmaceuticals,
  biotechnology, veterinary, telecommunications, software, electronics,
  textiles, chemicals, mining, weather, climate, libraries, museums,
  accounting and marketing) under the gate; required fields,
  sensitive-data flags and per-sector amount limits, dry-run by default,
  audit chain and safe undo. Planning/supervision only: never controls
  medical devices, machinery or vehicles; weapons, war and mass
  destruction are excluded.
- Twelve supervised workflows under the same gate, dry-run by default,
  human approval, verifiable redacted audit chain and safe undo:
  `schedule_supervised_jobs`, `rotate_supervised_secrets` (never exposes
  secret values), `deploy_supervised_releases`,
  `restore_supervised_backups`, `moderate_supervised_content`,
  `approve_supervised_documents`, `manage_supervised_inventory`,
  `plan_supervised_routes` (never drives a vehicle),
  `monitor_supervised_sensors`, `run_supervised_experiments` (consent
  flags), `manage_supervised_subscriptions` (never charges by itself)
  and `coordinate_supervised_incidents`. Specs live in `WORKFLOW_SPECS`;
  by themselves they only call handlers the user supplies.

Ugly cases are deliberate tests: duplicate records, missing fields,
contradictory requests, partial completion, stale data and rollback of
something that cannot be undone. In shadow mode the system only
proposes and records divergences; sending, publishing, paying, deleting
and irreversible actions stay behind explicit human approval.
