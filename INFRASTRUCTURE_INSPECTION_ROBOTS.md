# Infrastructure inspection robots — bridges, tunnels, power plants

Added v3.1731.0 (increment 42, owner queue item 7, 2026-12-31).
Next: reforestation/planting robots.

Module `automation_infrastructure_inspection_robots.py` · CLI
`automation-toolkit infrastructure-inspection-robots` · Example
`examples/infrastructure_inspection_robots_demo.py`

Bridge/tunnel survey and power-plant survey stay strictly apart.
Robots plan visual/sensor survey and flag anomaly labels; a named
licensed engineer/operator judges severity and owns permits.
Never repair, climb, enter confined spaces, switch power, operate
plant/dam/turbine/reactor, close roads/tunnels, rescue, or handle
hazardous/radiation material. Alarms stop the plan. Simulation only.
