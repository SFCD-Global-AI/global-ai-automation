# Robot-supervised autonomy (no person per task)

`automation_autonomy` lets a second robot supervise the first one. The
owner writes the rules once; after that, safe work runs with nobody
approving each step. Run `automation-toolkit autonomy` to see it.

## How far each of the 163 families can go (3.1686.0)

| Level | Families | What it needs |
|---|---|---|
| alone | 88 | a robot supervisor |
| isolated_area | 16 | a closed area with nobody inside |
| signature | 9 | a named professional signs each shift (max 24 h) |
| signature+isolated_area | 27 | both |
| plan_only | 23 | robot plans; a professional does the act |

The levels are read from the safety flags in `ROBOT_CATALOG`.

## What the robots do by themselves
Wait for people to leave, recharge, retry, pause and raise an alert on
fire, gas, a fallen person or intrusion, and pass unsent jobs to another
robot when one stops.

## What never changes
- The supervisor can only approve inside the owner's policy, or hold.
- Each approval is bound to one exact command, single use, 5 seconds.
- A red safety check never runs.
- Anyone can press emergency stop; software never resets a real one.
- An unknown outcome is never retried or handed over.
- Weapons, force and surveillance without consent stay refused.

## Before real hardware
A real robot needs a supervisor with its own sensor, a geofence and the
manufacturer's certified safety layer. Alerts are records: your
integration has to deliver them. Nothing here has run on a physical
robot. A second robot shares some failure modes with the first, so it
does not replace certified safety or the law of your country (in Brazil,
for example, medical decisions remain with a physician: CFM 2.454/2026).

## Example
```python
from automation_autonomy import AutonomousRunner, AutonomyPolicy, RobotSupervisor
from automation_robot_control import RobotCommand, RobotController, SimulatedRobotAdapter

policy = AutonomyPolicy(owner="City cleaning", geofence=((0, 0), (50, 0), (50, 50), (0, 50)))
robot = SimulatedRobotAdapter("gari-1", "street_sweeper_robot")
controller = RobotController(robot, policy.owner, mode="autonomous_by_exception")
runner = AutonomousRunner(controller, RobotSupervisor("fiscal-1", policy))
runner.start()
print(runner.run([RobotCommand("move_to", {"x": 5, "y": 5})]))
```

## Em português
Um segundo robô supervisiona o primeiro. O dono define as regras uma
vez; depois o trabalho seguro roda sem ninguém aprovar cada passo. Os
robôs esperam pessoas saírem, recarregam, avisam emergências e passam o
serviço a outro robô sozinhos. Ficam fora disso: atos que exigem
profissional habilitado, a parada de emergência (qualquer pessoa pode
apertar) e resultados desconhecidos. Tudo ainda é simulação.
