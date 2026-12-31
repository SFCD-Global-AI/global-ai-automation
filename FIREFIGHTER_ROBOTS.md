# Firefighter robots — bombeiros (fire, collapse, flood...)

Added in v3.1722.0 (increment 33, owner request 2026-12-31, with
the owner's correction kept explicit: **fire, building collapse,
flood and similar emergencies are firefighter robots, not beach
lifesaving robots**). Beach drowning prevention/support belongs
to the separate beach lifesaving system:
[LIFESAVING_ROBOTS.md](LIFESAVING_ROBOTS.md). The two systems
never mix — separate catalogs, roles, scenarios, plans and CLI
commands, and each plan rejects the other system's roles.

Module: `automation_lifesaving_robots.py` (firefighter half) ·
CLI: `automation-toolkit firefighter-robots` ·
Example: `examples/firefighter_robots_demo.py`

## Plain-language picture

In a fire, a collapse or a flood, firefighters must not become
victims themselves. This system plans how a team of firefighter
robots could support the human crews — thermal scouting from
outside the hot zone, camera search in rubble voids, supply runs
across flood water, voice contact with a trapped person — and
simulates the whole mission before anything real is touched.

**It never commands a real robot, drone or boat.** Nothing
connects, moves, buys, pays, sends or deletes; nobody is located
or tracked. It never diagnoses, treats, lifts or extracts a
victim. In a real emergency, call the fire service / local
emergency number first. Real motion belongs to each
manufacturer's certified safety layer, under a named fire service
incident commander and the licensed responsible professionals
(firefighters, paramedics, structural engineers, hazmat and dive
teams, drone pilots). No real firefighter robot has run this
project yet; planning and simulation, experimental.

## Scenarios (10 roles, 8 scenarios)

Building fire, forest fire, building collapse / earthquake
rubble, flood rescue, landslide/mudslide, hazardous materials /
gas leak, vehicle fire / serious crash, mountain/avalanche
support. Each scenario states the first human action. Beach
scenarios do not exist here — they are beach lifesaving
scenarios.

## The team (10 roles)

Fire scout robot (thermal/gas from outside the hot zone), rubble
search robot (snake/tracked camera + voice relay), flood boat
robot (supplies/line, never carries people by plan alone), hazmat
scout robot (sensing only, safe perimeter), fire search drone
(thermal, licensed pilot), firefighter humanoid assistant
(staging-area logistics), victim voice-contact robot (a
firefighter's voice), fire communications relay, underwater ROV
for flooded areas (tethered), avalanche/mountain search support.
Each role lists what it does and what humans always do.

## Tasks: green / yellow / red

Yellow (robot support in mapped zones under the incident
commander): fire thermal scouting, rubble camera search, flood
supply run, hazmat sensing, aerial incident scan, voice contact
with a trapped person, staging-area support, comms relay, flooded
camera search, avalanche surface search. Green: supplies count.
Red (professional-only, never assigned to a robot): entering a
burning building, swift-water entry, unstable-collapse entry,
hazmat entry, medical treatment, victim extraction/lift, live
electrical area — handed to the fire service, swift-water,
structural/USAR, hazmat, medical, rescue and utility teams.

## Functions

- `firefighter_robots_catalog()` — roles, scenarios, task kinds.
- `firefighter_mission_plan(...)` — team + tasks with
  dependencies, zone conflicts, professional-only tasks separated;
  requires named incident commander, named responsible
  professional, legal basis from an official source
  (`official: ...`) and owner/agency approval, else it verifies.
- `firefighter_simulation_plan(plan, events)` — offline
  simulation; possible signal = yellow alert for humans to verify
  (never a found person), water rising / fire spread / aftershock
  / comms lost / e-stop = red stop and withdraw.
- `firefighter_safety_gate_plan(...)` — 10-check gate before any
  supervised pilot decision; certifies and commands nothing.
- `firefighter_supplies_draft_plan(items)` — ropes, flotation,
  thermal cameras etc.; critical supplies need a named human
  check first.
- `rescue_systems_catalog()` — both systems side by side, clearly
  separated; `run_all_tests()` — self-check for both.

See also the separate beach system:
[LIFESAVING_ROBOTS.md](LIFESAVING_ROBOTS.md).
