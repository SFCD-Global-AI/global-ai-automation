# Eldercare robots — home/care home, with consent

Added in v3.1723.0 (increment 34, owner queue 2026-12-31).
Hospital logistics is the separate system:
[HOSPITAL_ROBOTS.md](HOSPITAL_ROBOTS.md). The two never mix —
separate catalogs, roles, scenarios, plans and CLI commands, and
each plan rejects the other system's roles.

Module: `automation_care_robots.py` (eldercare half) ·
CLI: `automation-toolkit eldercare-robots` ·
Example: `examples/eldercare_robots_demo.py`

## Plain-language picture

An older person at home may want reminders, a walking companion,
help setting up a family video call, a soft light at night and a
possible-fall alert so a human checks quickly. This system plans
that support — who does what, in which approved room, in which
order, with which safety checks — and simulates the day before
anything real is touched. The older person consents to every part
and can stop it at any time.

**It never commands a real robot.** Nothing connects, moves,
records, watches, buys, pays, sends or deletes; nobody is tracked
and no health data is held (labels only). A possible fall is only
a yellow alert for the named caregiver to verify in person —
never a confirmed fall. It never lifts or restrains a person,
never administers medication, never diagnoses and never decides
diet or the care plan — those are red, professional-only tasks
for the named caregiver and health professional. No bedroom/
bathroom watching and no sleeping watch. In a real emergency
call the local emergency number first. Real motion belongs to
each manufacturer's certified safety layer under the responsible
professional and local law. No real eldercare robot has run this
project yet; planning and simulation, experimental.
