# Manufacturer conformance kit + fault simulation

Plain-language picture: before a real-world test, a manufacturer (or
any tester) needs a clear checklist of what a safe shadow pilot
requires, and proof that the safety layer actually stops when things
go wrong. This kit provides both, entirely offline.

**It never certifies anything.** `certified` is always `False`; the
best verdict is "ready for a supervised shadow pilot". Real motion
still needs the manufacturer's certified adapter, real limits, a
physical emergency stop and a named supervisor on site.

## 1. Checklist report

```python
import automation_conformance_kit as kit

result = kit.evaluate_submission({
    "manufacturer": "Example Robotics",
    "model": "Helper-1",
    "supervisor_name": "Named Supervisor",
    "physical_estop": True,
    "shadow_only": True,
    "peaceful_use_attested": True,
    "certified_adapter_owns_motion": True,
    "people_sensor": True,
    "audit_log": True,
    "limits": {"max_linear_mps": 0.5},
    "telemetry_fields": ["age_seconds", "battery_percent",
                         "person_nearby", "estop_pressed"],
})
print(result["report"]["verdict"], result["report"]["gaps"])
```

Required before any pilot: manufacturer and model named, named
supervisor, physical e-stop, shadow-only agreement, declared limits,
declared telemetry, peaceful-use attestation. Profiles asking for
weapons/war/mass-destruction use, disabling safety, or unsupervised
real motion are refused outright. Secrets in a profile are refused
and never echoed back. The report carries a deterministic
`report_hash` so both sides can confirm they saw the same report.

## 2. Fault-injection simulation

```python
report = kit.run_fault_simulation()["report"]
print(report["passed"], "/", report["scenarios_run"])
```

Injects faults into the ROS 2 / MQTT shadow adapters — stale,
missing or malformed telemetry, person/child nearby, unknown people
sensor, pressed e-stop, ambiguous safety flag, over-speed plan, plan
on stale telemetry, missing supervisor, secret in payload, dangerous
instruction, retained MQTT command, wildcard publish, secret topic —
and checks each one stops (red) or verifies (yellow), never green,
with `executes/sends/moves_robot/network_opened = False` throughout.
Healthy baselines are included so a kit that stops everything also
fails. Nothing connects to a robot, a ROS graph or a broker.

## 3. Tester feedback becomes a test

```python
stub = kit.regression_stub_from_feedback({
    "title": "Plan stayed green near a child",
    "description": "child_nearby true but level green",
    "expected_level": "red",
})["stub"]
```

Returns a paste-ready unittest stub (text only; nothing is written
or executed). Review it, paste it into `tests/`, reproduce with the
exact inputs, and run the suite.

## CLI

```bash
automation-toolkit conformance-kit
```

Prints the catalog, the fault-simulation report and an example
checklist report as JSON. Example: `examples/conformance_kit_demo.py`.

## PT simples

Kit de conformidade do fabricante + simulação de falhas, tudo em modo
sombra (observar/simular, nunca comandar): uma lista de conferência do
que um piloto seguro exige — supervisor nomeado, parada de emergência
física, limites e telemetria declarados, uso pacífico atestado — com
relatório de lacunas, e uma simulação que injeta falhas (telemetria
velha/ausente, pessoa perto, parada apertada, plano rápido demais,
comando retido no MQTT, segredo no payload, instrução perigosa) e
confere se o sistema para. Não certifica nada: movimento real continua
sendo do adaptador certificado do fabricante, com supervisor presente.
