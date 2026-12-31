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

### Builder robot/humanoid team system (v3.1709.0)

`automation_construction_robots.py` (see CONSTRUCTION_ROBOTS.md) plans
a whole builder team for general construction: 11 roles (humanoid
builder assistant, bricklaying, 3D concrete printing, rebar,
earthworks, painting/plastering, material carrier, layout/survey,
inspection drone, debris cleanup, remote demolition support), team
assignment by role and mapped zone with dependency ordering and zone
conflict checks, a simulated shift with safety-event rehearsal
(person nearby, low battery, bad weather, obstacle, emergency stop,
stale telemetry), a pre-pilot safety gate checklist and a materials
logistics draft. Structural, electrical, height, crane, excavation,
demolition, confined-space and gas/plumbing-pressure tasks are
professional-only and are never assigned to the robot team. Planning
and simulation only: it never commands a real robot or machine.
CLI: `automation-toolkit construction-robots`.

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
profiles (226 robot families in total today): autonomous tractor, autonomous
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
agricultural families (19 agricultural, 226 robot families in total today):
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


## Robots working in varied professions (profissões)

Simulation/planning only, like the rest of this layer. The catalog
covers **226 robot families**; **192 of them are profession families
across 38 professions** (`profession_catalog()` groups them,
`profession_work_plan(...)` plans and checks one supervised workday):
construction (bricklayer, house 3D printer, demolition plan-only,
rebar), cleaning (window/facade, sewer inspection, beach), kitchen
(chef, waiter, barista, dishwashing, bakery), retail (shelf stocker,
inventory scanner, assisted checkout), logistics (order picker,
palletizer, tugger, forklift, sidewalk delivery), health (pharmacy
separator, UV disinfection, patient transfer, plus surgical/
rehabilitation/prosthesis/hospital plan-or-professional-only),
education (tutor, librarian), office (archivist, receptionist, mail
sorting), industry (welder, painter, quality inspector, machine
tending, electronics/semiconductor, textile, food processing,
pharmaceutical packaging, chemical-plant inspection, cobot),
energy (solar, wind turbine, powerline drone, substation, offshore,
nuclear decommissioning plan-only), water (pipe, treatment, dam),
mining (haul truck plan-only, tunnel), port (crane, hull cleaning,
terminal vehicle), airport (baggage, runway, aircraft tug
plan-only), hotel (concierge, housekeeping, luggage porter), beauty
(hairdressing assistant plan-only), security patrol (never armed,
never force), fire/rescue support (plan/professional), fishing and
aquaculture, forest (tree planting, monitoring drone, logging
plan-only), laboratory (pipetting, sample analysis), museum guide,
sport (referee assist -- the human referee decides --, ball
retrieval/gandula, line marking), media camera robot, funeral admin
assistant (documents only), pet grooming/care assistant, city work
(recycling sorting, waste collection, road repair, snow removal,
bridge/railway inspection, parking valet plan-only, laundry) and
home/office companions, trades (electrician/HVAC/locksmith/appliance-repair assistants plan-only with licensed responsible professional, plumber, carpenter, auto mechanic, building painter, gardener/landscaper, bicycle mechanic) and health assistants (veterinary and dental, plan-only, never diagnose/treat).

### Sanitation workers (garis) and postal workers (correios)

Street/sidewalk sweeper robot, curbside recycling collector,
garbage-collector humanoid assistant (lixeiro assistido), mail
carrier robot, rural mail carrier, mail sorting and post-office
counter robot. Person, child or animal on the sidewalk/route stops
work; hazardous waste (glass, syringe/sharps, chemical) is alert
only -- the robot never touches it and calls a human crew with
protective equipment; nobody rides or walks behind a moving
collection truck without a certified safety system and crew
procedure; an illegible address means ask the supervisor/recipient
and never open the mail (postal secrecy); fragile parcels get slow
handling; heavy rain suspends outdoor routes; the supervisor
confirms each route and anyone can press e-stop.

### E-commerce delivery (entregadores tipo Amazon/Mercado Livre)

E-commerce delivery robot for sidewalk, building and condominium
gate, delivery drone plan-only with licence and responsible
professional, smart parcel locker, distribution-center
sorter/packer and returns processing. Route/delivery-window planning
is supervised; proof of delivery is by pickup/delivery code (and
parcel-only photo if used), never exposing recipient name, address,
phone or document data; wrong package or address mismatch stops and
asks, parcel stays sealed; recipient absent without authorization
never leaves the parcel on the street (hold, locker or concierge by
rule); locker release needs a verified pickup code; fragile/heavy
limits apply; person, child or pet in the path stops the robot;
supervisor confirms the route; e-stop always available.

Rules for every profession: named supervisor confirms each workday;
person nearby stops hazardous work; child nearby is a total stop
outside child-expected settings (tutor, museum, ball retrieval,
still supervised); supervisor present, consent, licence and named
responsible professional are required where the profession demands
them; plan-only professions stay plan/checklist; armed, force,
spying, prescribing/diagnosing and deciding-for-humans tasks are
refused outright. Honest status: no real robot in any of these
professions has run this layer. Real use requires the
manufacturer's certified adapter and safety layer, site risk
assessment, sector rules/certification, a named responsible
professional where required and a supervised pilot
(simulation -> shadow -> supervised) first.

## Delivery drones (drone de entrega: comida, mercadorias, farmácia)

Delivery drones already fly for real in some places -- food apps
(iFood-like), general goods, pharmacy, urgent documents and rural
areas -- each under its local aviation regulation. This layer does
not fly any of them: it deepens the plan-only cargo drone into a
useful, supervised flight-planning layer (`drone_delivery_plan`,
`drone_delivery_estimate`, `drone_delivery_queue` in
`automation_robot_control.py`), simulation only.

Six new families (226 robot families in total today): food delivery
drone, pharmacy delivery drone, document courier drone, rural/remote
delivery drone, building delivery drone (window/balcony point only
with resident/building authorization and a safe point) and drone
landing/pickup station, plus the generic cargo drone for general
goods.

Every simulated flight is checked green/yellow/red: licensed
operator and registered aircraft, named responsible professional,
supervisor present and confirming each flight by name, authorized
area and a configurable altitude ceiling (the local rule is a
parameter, never invented here), no crowd/school/hospital overflight
without authorization, wind/rain suspension, battery with return
reserve, geofence route, signal-loss return or planned safe
landing, fresh telemetry, payload weight/size limits, food time
since ready and temperature range, medicine only with prescription/
pharmacy confirmation and a sealed chain of custody, safe and
authorized landing/delivery point, child/pet at the point waits or
aborts, absent recipient never means dropping the parcel (return or
pickup station, unless leaving at the authorized point was allowed),
proof of delivery by recipient code with no personal data exposed,
e-stop/safe abort always available, and an audit record of the
decision. Weapons/explosives/illegal cargo are refused outright.

Practical utility, all declared illustrative simulation: delivery
time and window estimate, simulated cost, drone-vs-human-courier
choice by distance/payload/weather/urgency, and an order queue
(medicine and urgent documents first, then food by waiting time,
then the rest) that dispatches nothing -- the supervisor confirms
the queue and each flight.

Honest status: no real drone has flown this layer. Any real
operation requires the local aviation licence/registration, the
manufacturer's certified aircraft and safety systems, area/route
authorization, insurance where required, a named responsible
operator and a supervised pilot (simulation -> shadow ->
supervised) first.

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


## Increment 23 — remaining professions and next audit (2026-12-31)

Added 18 profession families (159 profession families, 193 robot families): accountant/lawyer/social-worker/psychologist admin, optician, nursing/paramedic support, pilot, ship captain/harbor pilot (robôs piloto de navio — plan/simulation/shadow only, licensed captain responsible, never commands a real ship), train driver support, journalist, musician, sports coach, tailor, shoemaker, watchmaker, IT/data-center technician and elevator technician assistants. Regulated roles are plan-only with responsible professional, consent and license where required.

Next audit queue (not yet implemented): real-estate admin, insurance admin, bank admin, HR admin, marketer, graphic designer, photographer, actor/dancer support, beekeeper, fisher support, crane-operator support (plan/shadow), truck/bus/taxi driver support (plan/shadow), butcher, florist, jeweler, blacksmith, glassblower, potter and weaver assistants. Each must be checked against existing families before adding, to avoid duplicates.


## Increment 24 — queued professions, duplicate-checked (2026-12-31)

Added 14 plan-only profession families (192 profession families across 38 groups, 226 robot families): physician, dentist and pharmacist admin; physiotherapist, radiology and midwife support; air-traffic-controller shadow; dispatcher, customs and court admin; translator/interpreter draft with qualified human review; architect, civil-engineer and land-surveyor assistants. Duplicate check: no exact family existed; related dental-assistant, pharmacy-dispensing, rehabilitation and hospital families remain distinct. All require a named responsible professional, consent and license where required. Never diagnose/treat/prescribe, operate X-ray or interpret exams, deliver a baby, dispense medicine, control air traffic, submit official filings, clear customs, decide court cases, certify translations, sign architectural/structural projects or certify land boundaries.

Increment 25: remaining professions duplicate-checked — added 19 plan-only families (192 profession / 226 robot families): real-estate, insurance, bank, HR admin; marketing, designer, photographer, actor/dancer; beekeeper, fisher, crane-operator shadow, road-driver shadow, butcher, florist, jeweler, blacksmith, glassblower, potter, weaver. Named responsible professional, consent and license where required; never sign/approve/hire/fire/publish/perform, operate crane, drive, slaughter or work forge/glass/kiln/loom/hive alone.
