# Security

This toolkit is designed to plan and draft, never to act irreversibly on
its own. If you find a way it could spend money, send messages, delete
files or leak data without human approval, please report it privately
through GitHub Security Advisories on this repository.

## Local app
`automation-toolkit app` binds to 127.0.0.1 by default, uses only the
Python standard library, caps request bodies, sends no data anywhere
and only plans/drafts/checks/simulates. Do not expose it to a network
you do not trust; it has no accounts or passwords by design.

## Safety lab
Deduplication, rollback planning, SHA-256 audit chain and prioritization
are pure planning/checking. High-risk and irreversible steps require
explicit human approval; unknown outcomes stop and escalate.
