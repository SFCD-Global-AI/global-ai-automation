# Farm / harvest robots — plan and simulation only

Added in v3.1724.0 (increment 35, owner queue 2026-12-31, item 2:
farm / harvest robots). Next in the queue: ocean and beach
cleanup robots.

Module: `automation_farm_robots.py` ·
CLI: `automation-toolkit farm-robots` ·
Example: `examples/farm_robots_demo.py`

## Plain-language picture

Harvest time should not break the farmer's back. This system
plans how farm robots could scout crops, log soil moisture, help
plant and weed mechanically, pick ripe produce the farmer
marked, sort and pack, carry crates to the shed, inspect
irrigation lines and support the greenhouse — who does what, in
which mapped plot/row, in which order, with which safety
checks — and simulates the shift before anything real is
touched.

**It never commands a real robot, drone, tractor or irrigation
system.** Nothing connects, moves, sprays, buys, sells, pays,
sends or deletes. It never sprays pesticide or decides
fertilizer/pesticide doses, never diagnoses crop disease,
never treats or slaughters animals, never enters a grain silo
and never does chainsaw/heavy-machinery work — those are red,
professional-only tasks for the named farmer/agronomist/
veterinarian in charge. A possible pest or disease signal is
only a yellow alert for the agronomist to verify in person.
A person or animal in the row, an official weather alert or
fire risk stops the plan. Real motion belongs to each
manufacturer's certified safety layer under the responsible
farmer and local law. No real farm robot has run this project
yet; planning and simulation, experimental.
