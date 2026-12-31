# Builder robots and humanoids for general construction

Added in v3.1709.0 (increment 20, owner request 2026-12-31).
Module: `automation_construction_robots.py` ·
CLI: `automation-toolkit construction-robots` ·
Example: `examples/construction_robots_demo.py`

## Plain-language picture

A construction site is a team job. This system plans how a team of
builder robots and humanoids could share the work — who does what,
in which mapped zone, in which order, with which safety checks —
and simulates a whole shift before anything real is touched.

**It never commands a real robot or machine.** Nothing connects,
moves, buys, pays, sends or deletes, and nobody is tracked. Real
motion belongs to each manufacturer's certified safety layer, under
a named site supervisor and, where the work requires it, a licensed
responsible professional. No real builder robot has run this
project yet; this is planning and simulation, experimental.

## The team (11 roles)

Humanoid builder assistant (light transport, layout marking,
tidying, progress photos), bricklaying/block robot, 3D concrete
printing robot, rebar cutting/bending/tying robot, earthworks
robot, painting/plastering robot, material carrier (AMR / wheeled
humanoid), layout/survey robot, site inspection drone (licensed
pilot), debris/cleanup robot and demolition support robot
(remote-operated, engineer-led). Each role lists what it does, what
humans always do, its mapped zone and conservative planning
speed/payload ceilings — the manufacturer's certified limits always
win and are never raised here.

## What the planner does

- `construction_team_plan` — assigns yellow tasks (layout marking,
  material transport, bricklaying, concrete printing, rebar
  fabrication, earthworks grading, painting/plastering, debris
  cleanup, progress inspection, inventory count) to a matching
  robot in the same mapped zone, orders tasks by their
  dependencies, and flags zone conflicts (two robots, same zone,
  same time), unknown roles/kinds, dependency cycles and missing
  supervisor/professional/owner approval.
- **Red tasks are professional-only and are never assigned to the
  robot team:** structural work (licensed structural engineer),
  electrical work (licensed electrician), work at height, crane
  lifts, excavation, demolition, confined spaces and
  gas/plumbing pressure work. The plan lists them for the named
  responsible professional instead.
- `construction_shift_simulation_plan` — simulates the shift step
  by step and rehearses events: person nearby (slow down), low
  battery (charge and re-plan), bad weather (pause outdoor work),
  obstacle (stop and re-plan inside the zone), emergency stop
  pressed (whole team stops and latches; only the supervisor
  resumes), stale telemetry (no fresh data, no motion).
- `construction_safety_gate_plan` — checklist before any real
  pilot: named supervisor and responsible professional, physical
  emergency stop, mapped exclusion zones, marked underground
  utilities, PPE and briefing, permits from a named official
  source, certified manufacturer adapter, emergency plan,
  insurance and local law. Green means only "ready for a
  supervised pilot decision by the named humans" — it certifies
  nothing and commands nothing.
- `construction_materials_logistics_draft_plan` — draft materials
  list with the owner's quantities totalled by unit; duplicates
  and invalid quantities verify, heavy/unstable loads verify for
  human loading. Nothing is ordered, bought, paid or moved.

## Never

Command a real robot/machine from this planner; structural,
energized-electrical or height work without the licensed
responsible professional; lift loads over people; work outside
mapped/geofenced zones; bypass safety interlocks or the physical
emergency stop; dig near unmarked utilities; enter an excavation
or collapse zone without qualified approval; buy, pay, send or
delete from a plan. Weapons, war and mass destruction are refused
in every mode; secrets in input are refused without echo.
