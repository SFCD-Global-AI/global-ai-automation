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

## Robot control layer (v3.1662.0)

`automation_robot_control.py` is the bridge from a human order to a
robot: order -> plan -> simulate -> safety check -> supervisor
confirmation -> manufacturer adapter -> telemetry -> audit.

- **Parameter: every robot family that exists in the world** —
  warehouse AMRs/AGVs, autonomous forklifts, industrial arms, cobots,
  SCARA/delta/cartesian arms, humanoids, wheeled humanoids, quadrupeds,
  bipeds, domestic, service, delivery, hospital, surgical,
  rehabilitation/exoskeleton, agricultural, construction, mining,
  inspection drones, underwater, space, educational, soft and swarm
  robots — each with conservative speed/payload ceilings, protocols
  (ROS 2, MQTT, OPC UA, VDA 5050, MAVLink...) and the safety standards
  that apply (ISO 10218:2025, ISO 3691-4, ISO 13482, ISO/CD 25785-1
  draft for balancing robots...). The stricter limit always wins.
- **Motion is off by default.** A named supervisor enables it; in
  supervised mode every motion command needs their confirmation; in
  autonomous-by-exception only green commands run alone.
- **Anyone can press emergency stop.** It latches; only the supervisor
  resumes, after checking the area, and motion stays off until
  re-enabled.
- Geofence, people-nearby slow ceiling, battery/obstacle gates,
  stale-telemetry refusal, idempotency, command expiry and
  unknown-outcome retry blocking are enforced before any command
  reaches an adapter. Every decision lands in a tamper-evident audit
  chain.
- Simulation and shadow modes never move real hardware. Surgical,
  rehabilitation and space robots are plan/checklist only in this
  layer; critical families need a named responsible professional.
- A manufacturer supplies the adapter (telemetry / execute /
  safe_stop) through its certified safety layer, which always owns
  real motion and can refuse. `SimulatedRobotAdapter` is the
  reference contract; `adapter_conformance_check` verifies an adapter
  before it is trusted. Demo: `examples/robot_control_demo.py`
  (simulation only — no real robot has run this yet).

### Left for each tester / manufacturer to do

What cannot be added here stays with whoever tests on real hardware:
supply the manufacturer adapter for your exact model and firmware,
map your robot's real speed/payload/sensor limits (never raise the
ceilings without your risk assessment), wire the certified safety
layer and physical emergency stop, run simulation -> shadow ->
supervised pilot in that order, validate geofence/people detection on
site, obtain sector certification and a named responsible
professional where required, and report results back. Until that is
done and verified, this layer is integrated in code and simulation
only — it has not controlled a real robot.

## Agricultural robots — planting, harvesting, autonomous tractors

Simulation/planning only, like the rest of this layer. The catalog now
names the agricultural families that exist in the world as parameter
profiles (60 robot families in total): autonomous tractor, autonomous
combine harvester, robotic planter/seeder, mechanical weeding robot,
fruit/vegetable picking robot, farm humanoid worker, automatic
milking robot, livestock feeding robot, greenhouse robot, plus the
generic agricultural field robot and the spraying/mapping drone —
each with conservative speed/payload ceilings and the standards that
apply (ISO 18497, ISO 25119, NR-31 by analogy in Brazil...).

`agricultural_work_plan(...)` plans and checks one supervised farm
workday (jornada): planting row by row inside the geofence,
harvesting, tilling, weeding, milking, feeding, greenhouse work and
a humanoid carrying crates within its weight limit. The named
supervisor confirms each workday. Work stops (red) on: a child in
the field (total stop), a person near the harvester, an animal or
obstacle in the path, stale telemetry, low battery/fuel, heavy rain
in the field, a route outside the geofence, overload, or a latched
emergency stop anyone can press. Spraying is plan-only and refused
without a spraying licence and a named responsible professional
(agronomist/applicator).

Honest status: no real tractor, combine harvester or farm robot has
run this. Any real use requires the manufacturer's certified adapter
and safety layer, site risk assessment, NR/ISO compliance, a named
responsible professional and a supervised pilot
(simulation -> shadow -> supervised) first.

## Seedling nursery and fruit/vegetable robots (viveiro/hortifruti)

Simulation/planning only, like the rest of this layer. Eight more
agricultural families (19 agricultural, 60 robot families in total):
seedling nursery robot (tray seeding, transplanting/repicagem,
precision irrigation), grafting robot (enxertia), pruning robot
(poda), crop scouting robot (pest/disease imaging), selective
fruit/vegetable harvest robot (only ripe produce), post-harvest
sorting/grading robot (seleção/classificação), produce packing robot
(embalagem) and monitored cold room (câmara fria).

`nursery_horticulture_plan(...)` plans and checks one supervised
workday; the named supervisor confirms each workday, and blade work
(grafting/pruning) also needs the supervisor present. Humidity
outside the seedling range alerts; irrigation with a stale sensor is
refused; a tray whose variety does not match the plan stops work; a
child in the nursery is a total stop; unripe produce picked or rotten
produce left unseparated stops harvest/packing; a broken cold chain
or an over-temperature cold room is red, and people — never the
robot — decide any discard.

Scouting is **alert only**: pest or disease spotted by image alerts
the agronomist/technician, and applying any product from this layer
is refused. The responsible professional (agrônomo/técnico) decides
defensive/product use and crop management.

Honest status: no real nursery, grafting, pruning, scouting,
harvest, sorting, packing or cold-room robot has run this. Any real
use requires the manufacturer's certified adapter and safety layer,
site risk assessment, NR/ISO and food-hygiene compliance, a named
responsible professional and a supervised pilot
(simulation -> shadow -> supervised) first.

## Medication-delivery robot ("robô médico") — simulation only

`automation_medical_robot.py` plans and checks a robot/humanoid bringing
a patient, in hospital or at home, the medication a physician prescribed:

- Only a **signed prescription from an identified physician** enters
  (medication, dose, route, schedule, validity). The robot **never
  prescribes, never adjusts a dose and never decides**.
- Every delivery is checked green/yellow/red: wrong patient, known
  allergy, expired medication or prescription, any dose/medication/
  route deviation, outside the prescribed window, stale telemetry, low
  battery or obstacle = stop and escalate to a human.
- A **named supervisor confirms each delivery** (nurse/physician/
  pharmacist in hospital, named responsible caregiver at home).
  High-alert medication needs a second confirmer in hospital and is
  refused at home. Injectable routes are professional-only.
- Patient refusal and missed doses are recorded and escalated to the
  physician; the robot never forces, never retries and never doubles
  the next dose. Duplicates are blocked. Patient unwell = immediate
  alert with the local emergency number; the robot does not treat.
- Patients are identified **by code only**; no real patient data is
  stored. Every decision lands in a tamper-evident audit chain.

Honest status: this is a simulation/planning layer. It commands no
medical device, dispenses and administers nothing, and no real robot
has run it. Any real use requires medical validation, health
regulation approval (ANVISA/FDA/EMA), a certified manufacturer adapter,
a named responsible professional and a supervised pilot
(simulation -> shadow -> supervised) first.
