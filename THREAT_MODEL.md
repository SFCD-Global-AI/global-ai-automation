# Threat model

Who might attack or fail, and what the toolkit does about it.

| Threat | Defense |
|---|---|
| Family/employee misuse | Separate switches, limits, confirmation, audit |
| Network intruder | Local-first, no telemetry, vault references, egress policy |
| AI hallucinating / prompt injection | Untrusted content is data, never permission; deterministic executor; approval bound to plan hash |
| Broken/lying sensor | Freshness and consistency checks, safe stop, human review |
| Scammer via messages | Never click/download; show real destination; trusted-person approval |
| Malicious contribution | Review + green tests, trust tiers, revocation, zero-dependency core |
| Owner disappears | Dead-man's switch, budgets, graceful shutdown |
| Privacy violation | Local data, minimization, real deletion, export, consent of affected people |

The toolkit does not certify medical/industrial safety. Risk levels:
LOW, MEDIUM, HIGH, CRITICAL. Above MEDIUM requires physical e-stop,
presence sensing, force/speed limits and qualified supervision.
