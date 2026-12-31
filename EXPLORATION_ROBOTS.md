# Space exploration + deep-sea robots — plan and simulation only

Added in v3.1727.0 (increment 38, owner queue item 4,
2026-12-31). Next in the queue: teaching + library robots.

Module: `automation_exploration_robots.py` ·
CLI: `automation-toolkit exploration-robots` ·
Example: `examples/exploration_robots_demo.py`

## Plain-language picture

Two extreme places, one safety planner, kept strictly apart:
**space** (lunar surface survey, Mars-analog field test on
Earth, orbital station/satellite inspection support, asteroid
sample-site survey) and **deep sea** (hydrothermal vent
survey, wreck documentation by photo map only, abyssal plain
mapping, subsea cable inspection support). A planetary rover
plans a mapped traverse with abort points and communication
delay; a deep-sea ROV/AUV plans survey lines inside a mapped
box with current limits and no-touch distances; sealed sample
containers move only with a signed chain of custody. Space
roles never take deep-sea tasks and deep-sea roles never take
space tasks — the planner rejects mixing, and a test proves it.

**It never commands a real rover, ROV, AUV, spacecraft or
submersible.** Nothing connects, moves, launches, lands, buys,
pays, sends or deletes. Launch/landing, EVA spacewalk,
life-support repair, collecting a protected sample, operating
a crewed submersible, touching marine life/vents/coral,
disturbing or recovering a wreck and seabed salvage are red,
professional-only tasks for the named mission director /
expedition leader / principal scientist in charge, with
permits, planetary protection and marine/heritage protection.
Solar storm, pressure anomaly, strong current, wildlife
nearby or comms loss stops the plan. Real motion belongs to
each agency/manufacturer's certified safety layer. No real
exploration robot has run this project yet; planning and
simulation, experimental.
