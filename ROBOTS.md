# Robots under human supervision

How ai-automation-toolkit fits autonomous robots (AMRs, service and
industrial robots) in industry, hospitals, supermarkets, logistics,
agriculture and services.

## The model

Robots work alone on assigned jobs; a named human supervisor can pause,
stop and approve. This toolkit is the **planning and supervision layer**:

- `RobotTask` — a job with destination, priority, speed limit, allowed
  zones and a named supervisor. No supervisor, no job.
- `robot_fleet_schedule` — fleet manager pattern: assign jobs to idle,
  charged robots; never assign low-battery or busy ones.
- `robot_battery_plan` — who goes to charge, in what order.
- `robot_safety_check` — geofence zones, safety sensors, emergency
  stop and speed limits (slower near people) before/during work.
- `human_approval_gate` — critical jobs wait for the supervisor.
- `robot_path_plan` — route preview (A*) the supervisor can approve.
- `robot_incident_log` / `robot_shift_report` — nothing hidden; the
  supervisor reviews and signs each shift.

## Safety line

The robot vendor's certified safety layer (laser scanners, protective
fields, emergency-stop circuits) always owns real motion — navigation
software decides where to go, the safety layer decides when to slow or
stop. This toolkit never drives motors, never overrides safety systems,
and is never for weapons. Follow your sector's robot safety standards
and risk assessment for any real deployment.


## Service robots: home to hazardous work

The same model scales: home cleaning, laundry and organizing;
supermarkets, hospitals and factories; and dangerous work such as
power utilities. The robot inspects, records, carries and cleans from
a safe position. Energized/high-voltage work, confined-space decisions,
work-at-height anchoring and final safety sign-off remain with qualified
professionals under local safety law. Risk assessment, tested emergency
stop, rescue plan and stop-work authority for anyone are required.


## Construction robots

Bricklaying, earthworks, rebar, painting, drone inspection and
demolition robots work automatically inside mapped zones under a named
supervisor; licensed engineers approve structural/demolition work,
licensed pilots fly drones, and quality is inspected by humans before
the next phase. One command stops the whole fleet.

## Humanoids

Catalog: home assistant, elderly companion, hospital support,
factory worker, supermarket helper, construction assistant,
dangerous work, education. Each category carries a risk level and
required human supervision (`humanoid_catalog`,
`humanoid_task_plan`, `humanoid_safety_check`). Humanoids always
identify as robots, never pretend to be human.
