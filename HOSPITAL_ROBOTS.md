# Hospital robots — logistics/support, never treatment

Added in v3.1723.0 (increment 34, owner queue 2026-12-31).
Home eldercare is the separate system:
[ELDERCARE_ROBOTS.md](ELDERCARE_ROBOTS.md). The two never mix —
separate catalogs, roles, scenarios, plans and CLI commands, and
each plan rejects the other system's roles.

Module: `automation_care_robots.py` (hospital half) ·
CLI: `automation-toolkit hospital-robots` ·
Example: `examples/hospital_robots_demo.py`

## Plain-language picture

Nurses should nurse, not push carts all day. This system plans
how hospital robots could carry sealed supplies, lab samples and
pharmacy boxes, deliver meals/linen, guide visitors, bring a
telepresence screen for family visits and support empty-room
disinfection — who does what, in which mapped zone, in which
order, with which safety checks — and simulates the shift before
anything real is touched.

**It never commands a real robot or medical device.** Nothing
connects, moves, records, buys, pays, sends or deletes; no patient
data is held (labels only). It never diagnoses, treats, prescribes
or administers medication, never decides triage, never lifts or
transfers a patient and never runs UV with people in the room —
those are red, professional-only tasks for the named nurse/
physician in charge and the care team. Consent is required and
can be withdrawn; a privacy request stops the plan. In a real
emergency call the hospital emergency team / local emergency
number first. Real motion belongs to each manufacturer's
certified safety layer under the responsible professional and
local law. No real hospital robot has run this project yet;
planning and simulation, experimental.
