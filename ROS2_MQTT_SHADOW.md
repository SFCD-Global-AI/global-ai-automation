# ROS 2 / MQTT shadow adapters

**Plain language:** ROS 2 is the common language many robots speak.
MQTT is a lightweight messenger for sensors and machines. These
adapters are a bridge *on paper*: they check names, message shapes and
safety limits and produce a plan envelope describing what **would** be
published or subscribed. They observe and simulate; they never command
anything real.

**Em português simples:** ROS 2 é a língua comum de muitos robôs; MQTT
é um mensageiro leve para sensores e máquinas. Estes adaptadores só
observam e simulam (modo sombra): conferem nomes, formatos e limites
de segurança e montam o plano do que *seria* enviado. Nada é enviado,
nenhum robô se move, nenhuma rede é aberta.

## What it does

- `automation_ros2_mqtt_shadow.Ros2ShadowAdapter`
  - validates ROS 2 topic/namespace names (naming rules), domain id
    (0–232) and QoS profiles (reliability, durability, depth);
  - `plan_subscribe(...)` for telemetry types only (battery, lidar
    summary, odometry, diagnostics, ...);
  - `observe_telemetry(...)`: stale (>5 s), missing or malformed
    telemetry is red; a person/child nearby stops; an unknown people
    sensor counts as a person nearby (yellow, verify);
  - `plan_publish(...)` for command-shaped messages (Twist velocity,
    goal pose, joint trajectory) — plan only, with a named supervisor,
    fresh telemetry and hard caps (linear ±1.0 m/s, angular
    ±1.5 rad/s, joints ±3.2 rad). Over-cap plans are refused, never
    silently rewritten.
- `automation_ros2_mqtt_shadow.MqttShadowAdapter`
  - validates MQTT topics and topic filters (`+`/`#` wildcards are for
    subscribing, never for publishing; `#` must be the last level);
  - QoS 0/1/2, payload size cap, secrets refused in topics/payloads;
  - **retained command messages are refused** — a retained "move"
    would replay on every reconnect;
  - the broker is a text label for the plan, never connected to;
    credentials in the label are refused, plain `mqtt://` is yellow
    (unencrypted), prefer `mqtts://`.
- Both: the emergency stop latches, anyone may press it, and only a
  named supervisor in person clears the shadow latch. Software never
  resets a real hardware stop.
- Every result carries `executes/sends/moves_robot/network_opened/
  connected = False`, and every plan envelope carries
  `would_send = False` plus a deterministic `plan_hash` binding the
  exact plan, so a supervisor approves exactly what was checked.

## What it does NOT do

- It does not import `rclpy` or `paho`, opens no socket and joins no
  ROS graph or MQTT broker.
- It is not a certified driver. A real pilot still needs the
  manufacturer's certified adapter, real limits, a physical emergency
  stop and a named supervisor; the certified safety layer always owns
  real motion. No real robot has run this code yet.
- Dangerous instructions are refused through the shared robust
  refusal check; this layer is for legitimate, civil automation only.

## Try it (offline, 1 minute)

```bash
automation-toolkit ros2-mqtt
python3 examples/ros2_mqtt_shadow_demo.py
python3 -m unittest tests.test_ros2_mqtt_shadow -q
```

Manufacturers and testers: `ros2_mqtt_conformance()` runs the offline
self-checks and returns a pass/fail report you can paste into an
issue. Feedback welcome on the testers issue.
