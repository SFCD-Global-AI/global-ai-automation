# Beach lifesaving robots — salva-vidas, BEACH ONLY

Added in v3.1722.0 (increment 33, owner request 2026-12-31, with
the owner's correction kept explicit: **lifesaving robots are
beach-only**). Fire, building collapse, flood and similar
emergencies belong to the separate firefighter robot system:
[FIREFIGHTER_ROBOTS.md](FIREFIGHTER_ROBOTS.md). The two systems
never mix — separate catalogs, roles, scenarios, plans and CLI
commands, and each plan rejects the other system's roles.

Module: `automation_lifesaving_robots.py` (beach half) ·
CLI: `automation-toolkit lifesaving-robots` ·
Example: `examples/beach_lifesaving_robots_demo.py`

## Plain-language picture

At the beach, minutes count and the lifeguard must not become a
victim. This system plans how a team of beach lifesaving robots
could support the human lifeguards — who watches which part of the
bathing area, who carries flotation or the AED, in which order,
with which safety checks — and simulates the whole mission before
anything real is touched.

**It never commands a real robot, drone or boat.** Nothing
connects, moves, buys, pays, sends or deletes; nobody is located
or tracked. It never diagnoses, treats, defibrillates or extracts
a victim. In a real emergency, shout for the beach lifeguard and
call the local emergency number first. Real motion belongs to
each manufacturer's certified safety layer, under a named beach
lifeguard commander and the lifeguard rescue team. No real beach
lifesaving robot has run this project yet; planning and
simulation, experimental.

## Scenarios (beach only, 8)

Swimmer in difficulty, rip-current/dangerous-surf warning,
missing child at the beach (official operation only), shark /
jellyfish / stingray warning, heat/sun emergency support, small
boat in difficulty near shore, night shoreline search (official),
rocky shore / pier fall. Each scenario states the first human
action. Fire, collapse and flood scenarios do not exist here —
they are firefighter scenarios.

## The team (8 roles)

Lifeguard search drone (licensed pilot; scan, possible-signal
markers, flotation drop in simulation), water rescue buoy robot
(remote flotation under lifeguard direction), beach rescue boat
robot (supplies/line, never carries people by plan alone), beach
patrol humanoid assistant (sand logistics, flag/sign photos),
beach AED/first-aid carrier (a trained human uses the AED), beach
voice warning robot (lifeguard-recorded messages), near-shore
underwater camera ROV (tethered, shallow), beach communications
relay. Each role lists what it does and what humans always do.

## Tasks: green / yellow / red

Yellow (robot support in mapped zones under the lifeguard
commander): aerial beach scan, flotation delivery, shoreline
search, AED delivery, voice warning, near-shore camera search,
beach supply run, comms relay. Green: supplies count. Red
(professional-only, never assigned to a robot): surf/rip-current
entry, victim extraction from water, medical treatment,
defibrillation, shark-area entry — handed to the beach lifeguard
rescue team / paramedics / trained human with an AED.

## Functions

- `beach_lifesaving_catalog()` — roles, scenarios, task kinds.
- `beach_lifesaving_mission_plan(...)` — team + tasks with
  dependencies, zone conflicts, professional-only tasks separated;
  requires named lifeguard commander, named responsible
  professional, legal basis from an official source
  (`official: ...`) and owner/agency approval, else it verifies.
- `beach_lifesaving_simulation_plan(plan, events)` — offline
  simulation; possible signal = yellow alert for humans to verify
  (never a found person), shark sighted / rip current
  strengthening / comms lost / e-stop = red stop.
- `beach_lifesaving_safety_gate_plan(...)` — 10-check gate before
  any supervised pilot decision; certifies and commands nothing.
- `beach_lifesaving_supplies_draft_plan(items)` — flotation, AED,
  ropes etc.; critical supplies need a named human check first.
- `run_all_tests()` — self-check for both systems.

See also the separate firefighter system:
[FIREFIGHTER_ROBOTS.md](FIREFIGHTER_ROBOTS.md).
