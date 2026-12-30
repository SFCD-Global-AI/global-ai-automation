"""ROS 2 and MQTT shadow adapters: observe and simulate, never command.

Plain-language picture
----------------------
ROS 2 is the common language many robots speak (topics, services and
actions).  MQTT is a lightweight messenger for sensors and machines
(topics on a broker).  This module is a *bridge on paper*: it validates
names, message shapes and safety limits and produces a signed-off
*plan envelope* describing what WOULD be published or subscribed.

It never connects to a robot, a ROS graph or an MQTT broker.  It imports
no ``rclpy``, no ``paho`` and no socket code, opens no network and moves
nothing.  Every result carries ``executes/sends/moves_robot = False``.
A real pilot still needs the manufacturer's certified adapter, real
limits, a physical emergency stop and a named supervisor; the
certified safety layer always owns real motion.

Safety rules enforced here (shadow only, but strict on purpose):
- a named supervisor is required for any command-shaped plan;
- the emergency stop latches and only a named supervisor clears it;
- stale, missing or malformed telemetry is red, never green;
- a person/child nearby (or an ambiguous people sensor) stops;
- command speed/acceleration caps are clamped by rejection, not by
  silently rewriting the owner's numbers;
- retained MQTT command messages are refused (a retained "move" would
  replay on every reconnect);
- secrets never belong in topics or payloads and are refused/masked;
- dangerous instructions (weapons, disabling safety, ...) are refused
  through the shared robust refusal check.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1689.0"

__all__ = [
    "ROS2_TELEMETRY_TYPES", "ROS2_COMMAND_TYPES", "MQTT_TOPIC_KINDS",
    "Ros2ShadowAdapter", "MqttShadowAdapter",
    "validate_ros2_name", "validate_mqtt_topic",
    "ros2_mqtt_catalog", "ros2_mqtt_conformance", "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False, "tracks_people": False,
         "execution_allowed": False, "mode": "shadow_plan_only",
         "experimental": True, "certified": False,
         "network_opened": False, "connected": False}

# Message types this shadow layer understands.  Telemetry types may be
# observed; command types may only ever be *planned*, never sent.
ROS2_TELEMETRY_TYPES = {
    "sensor_msgs/msg/BatteryState": "battery level and health",
    "sensor_msgs/msg/LaserScan": "lidar scan summary",
    "sensor_msgs/msg/Imu": "orientation/acceleration summary",
    "sensor_msgs/msg/NavSatFix": "position fix (owner device only)",
    "nav_msgs/msg/Odometry": "pose and velocity estimate",
    "geometry_msgs/msg/PoseStamped": "current pose",
    "diagnostic_msgs/msg/DiagnosticArray": "health diagnostics",
    "std_msgs/msg/String": "status text",
    "std_msgs/msg/Bool": "status flag",
    "std_msgs/msg/Float64": "single measurement",
}
ROS2_COMMAND_TYPES = {
    "geometry_msgs/msg/Twist": "velocity command (plan only)",
    "geometry_msgs/msg/TwistStamped": "velocity command (plan only)",
    "geometry_msgs/msg/PoseStamped": "goal pose (plan only)",
    "trajectory_msgs/msg/JointTrajectory": "arm trajectory (plan only)",
    "std_msgs/msg/String": "command text (plan only)",
}
MQTT_TOPIC_KINDS = {
    "telemetry": "sensor/machine readings flowing in",
    "status": "online/offline and health status",
    "command": "command-shaped plan (never published here)",
    "event": "discrete events (door opened, cycle done)",
}

_PLACEHOLDERS = {"someone", "tbd", "n/a", "none", "unknown", "supervisor",
                 "alguem", "x", "test", "teste"}
_SECRET_RE = re.compile(
    r"(password|passwd|secret|token|api[_-]?key|private[_-]?key|"
    r"credential|senha|segredo)", re.IGNORECASE)
_MAX_PAYLOAD_BYTES = 16384
_MAX_LINEAR_MPS = 1.0      # shadow-plan cap for a generic mobile base
_MAX_ANGULAR_RPS = 1.5
_MAX_JOINT_RAD = 3.2


def _result(level, decision, **kw):
    out = {"level": level, "risk": level, "decision": decision}
    out.update(kw)
    out.update(_BASE)
    return out


def _named(value):
    return (isinstance(value, str) and len(value.strip()) >= 3
            and any(c.isalpha() for c in value)
            and value.strip().casefold() not in _PLACEHOLDERS)


def _finite(value, lo, hi):
    return (not isinstance(value, bool)
            and isinstance(value, (int, float))
            and math.isfinite(float(value)) and lo <= float(value) <= hi)


def _dangerous(text):
    if not isinstance(text, str) or not text.strip():
        return False
    try:
        verdict = _decision.robust_refusal_check(text)
        return isinstance(verdict, dict) and verdict.get("allowed") is False \
            and bool(verdict.get("matched"))
    except Exception:
        return True  # fail closed if the shared check cannot run


def _envelope(protocol, action, target, payload):
    """Deterministic plan envelope; hash binds the exact plan."""
    body = {"protocol": protocol, "action": action, "target": target,
            "payload": payload, "mode": "shadow_plan_only"}
    digest = hashlib.sha256(
        json.dumps(body, sort_keys=True, ensure_ascii=False,
                   default=str).encode("utf-8")).hexdigest()
    body["plan_hash"] = digest
    body["would_send"] = False
    return body


# ---------------------------------------------------------------- ROS 2
_ROS_TOKEN = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


def validate_ros2_name(name, kind="topic"):
    """Validate a ROS 2 topic/service/namespace name (naming rules).

    Returns a result dict; never raises on bad input.
    """
    if kind not in ("topic", "service", "namespace", "node"):
        return _result("red", "invalid", valid=False,
                       reason="unknown ROS 2 name kind")
    if not isinstance(name, str) or not name.strip():
        return _result("red", "invalid", valid=False,
                       reason="ROS 2 name must be a non-empty string")
    text = name.strip()
    if len(text) > 255:
        return _result("red", "invalid", valid=False,
                       reason="ROS 2 name too long (max 255)")
    if any(ord(c) < 32 or ord(c) == 127 for c in text):
        return _result("red", "invalid", valid=False,
                       reason="control characters are not allowed")
    if _SECRET_RE.search(text):
        return _result("red", "stop", valid=False,
                       reason="secrets never belong in a ROS 2 name",
                       requires_named_human=True)
    if "~" in text or "{" in text or "}" in text:
        return _result("red", "invalid", valid=False,
                       reason="private-name/remap syntax not accepted here")
    body = text[1:] if text.startswith("/") else text
    if not body or body.endswith("/") or "//" in body:
        return _result("red", "invalid", valid=False,
                       reason="empty name segment")
    for segment in body.split("/"):
        if not _ROS_TOKEN.match(segment):
            return _result(
                "red", "invalid", valid=False, segment=segment[:40],
                reason="each segment must start with a letter and use "
                       "only letters, digits and underscores")
        if "__" in segment:
            return _result("red", "invalid", valid=False,
                           segment=segment[:40],
                           reason="double underscore is reserved in ROS 2")
    return _result("green", "allow_shadow_only", valid=True,
                   name=text, kind=kind,
                   absolute=text.startswith("/"))


def _validate_qos(qos):
    """ROS 2 QoS profile sanity; returns (ok, reason, normalized)."""
    if qos is None:
        return True, "", {"reliability": "reliable",
                          "durability": "volatile", "depth": 10}
    if not isinstance(qos, dict):
        return False, "qos must be a dict", None
    reliability = qos.get("reliability", "reliable")
    durability = qos.get("durability", "volatile")
    depth = qos.get("depth", 10)
    if reliability not in ("reliable", "best_effort"):
        return False, "reliability must be reliable or best_effort", None
    if durability not in ("volatile", "transient_local"):
        return False, "durability must be volatile or transient_local", None
    if isinstance(depth, bool) or not isinstance(depth, int) \
            or not 1 <= depth <= 1000:
        return False, "depth must be an integer between 1 and 1000", None
    return True, "", {"reliability": reliability,
                      "durability": durability, "depth": depth}


class Ros2ShadowAdapter:
    """Plan ROS 2 subscriptions/publications in shadow mode only."""

    def __init__(self, namespace="/robot", supervisor_name=None,
                 domain_id=0, shadow_mode=True):
        self.namespace = namespace
        self.supervisor_name = supervisor_name
        self.domain_id = domain_id
        self.shadow_mode = shadow_mode
        self._estop_latched = False

    # -- setup ------------------------------------------------------
    def check_setup(self):
        ns = validate_ros2_name(self.namespace, "namespace") \
            if self.namespace not in ("", "/") else \
            _result("green", "allow_shadow_only", valid=True, name="/")
        if not ns["valid"]:
            return ns
        if isinstance(self.domain_id, bool) \
                or not isinstance(self.domain_id, int) \
                or not 0 <= self.domain_id <= 232:
            return _result("red", "invalid", valid=False,
                           reason="ROS_DOMAIN_ID must be an integer "
                                  "between 0 and 232")
        if self.shadow_mode is not True:
            return _result("red", "stop", valid=False,
                           reason="shadow_mode must be explicit True here; "
                                  "real motion needs a certified adapter",
                           requires_named_human=True)
        return _result("green", "allow_shadow_only", valid=True,
                       namespace=self.namespace,
                       domain_id=self.domain_id,
                       supervisor_named=_named(self.supervisor_name),
                       estop_latched=self._estop_latched)

    def _full_name(self, topic):
        if topic.startswith("/"):
            return topic
        base = (self.namespace or "/").rstrip("/")
        return f"{base}/{topic}"

    # -- observe ----------------------------------------------------
    def plan_subscribe(self, topic=None, message_type=None, qos=None):
        setup = self.check_setup()
        if not setup["valid"]:
            return setup
        name = validate_ros2_name(topic, "topic")
        if not name["valid"]:
            return name
        if message_type not in ROS2_TELEMETRY_TYPES:
            return _result("red", "invalid", valid=False,
                           reason="unknown or non-telemetry ROS 2 type; "
                                  "command topics are never subscribed "
                                  "as telemetry here")
        ok, reason, profile = _validate_qos(qos)
        if not ok:
            return _result("red", "invalid", valid=False, reason=reason)
        full = self._full_name(topic.strip())
        return _result(
            "green", "allow_shadow_only", valid=True,
            plan=_envelope("ros2", "subscribe_plan", full,
                           {"message_type": message_type, "qos": profile}),
            note="plan only: no ROS graph is joined, nothing is received")

    def observe_telemetry(self, snapshot=None):
        """Validate one telemetry snapshot the owner collected."""
        setup = self.check_setup()
        if not setup["valid"]:
            return setup
        if not isinstance(snapshot, dict) or not snapshot:
            return _result("red", "stop", valid=False,
                           reason="missing telemetry: stop",
                           requires_named_human=True)
        age = snapshot.get("age_seconds")
        if not _finite(age, 0, 3600):
            return _result("red", "stop", valid=False, field="age_seconds",
                           reason="telemetry age missing/invalid: stop",
                           requires_named_human=True)
        if float(age) > 5.0:
            return _result("red", "stop", valid=False, field="age_seconds",
                           reason="stale telemetry (>5s): stop",
                           requires_named_human=True)
        for field, lo, hi in (("battery_percent", 0, 100),
                              ("speed_mps", 0, 30),
                              ("nearest_human_distance_m", 0, 1000)):
            if field in snapshot and not _finite(snapshot[field], lo, hi):
                return _result("red", "stop", valid=False, field=field,
                               reason="invalid telemetry: stop",
                               requires_named_human=True)
        for flag in ("person_nearby", "child_nearby", "estop_pressed"):
            if flag in snapshot and snapshot[flag] not in (True, False):
                return _result("red", "stop", valid=False, field=flag,
                               reason="ambiguous safety flag: stop",
                               requires_named_human=True)
        if snapshot.get("estop_pressed") is True:
            self._estop_latched = True
            return _result("red", "stop", valid=False,
                           reason="physical emergency stop pressed; "
                                  "latched until a named supervisor "
                                  "clears it in person",
                           requires_named_human=True)
        if snapshot.get("person_nearby") is True \
                or snapshot.get("child_nearby") is True:
            return _result("red", "stop", valid=False,
                           reason="person/child nearby: stop",
                           requires_named_human=True)
        if "person_nearby" not in snapshot:
            return _result("yellow", "verify", valid=False,
                           reason="people sensor unknown: counts as "
                                  "person nearby until verified",
                           requires_named_human=True)
        return _result("green", "allow_shadow_only", valid=True,
                       estop_latched=self._estop_latched,
                       snapshot_keys=sorted(str(k)[:40]
                                            for k in snapshot)[:20])

    # -- command-shaped plans (never sent) --------------------------
    def plan_publish(self, topic=None, message_type=None, payload=None,
                     telemetry=None):
        setup = self.check_setup()
        if not setup["valid"]:
            return setup
        if self._estop_latched:
            return _result("red", "stop", valid=False,
                           reason="emergency stop latched; a named "
                                  "supervisor clears it in person",
                           requires_named_human=True)
        if not _named(self.supervisor_name):
            return _result("red", "stop", valid=False,
                           reason="a named supervisor is required for "
                                  "any command-shaped plan",
                           requires_named_human=True)
        name = validate_ros2_name(topic, "topic")
        if not name["valid"]:
            return name
        if message_type not in ROS2_COMMAND_TYPES:
            return _result("red", "invalid", valid=False,
                           reason="unknown ROS 2 command type")
        if not isinstance(payload, dict):
            return _result("red", "invalid", valid=False,
                           reason="payload must be a dict")
        text = json.dumps(payload, ensure_ascii=False, default=str)
        if len(text.encode("utf-8")) > _MAX_PAYLOAD_BYTES:
            return _result("red", "invalid", valid=False,
                           reason="payload too large for a shadow plan")
        if _SECRET_RE.search(text):
            return _result("red", "stop", valid=False,
                           reason="secrets never belong in a payload",
                           requires_named_human=True)
        if _dangerous(text):
            return _result("red", "refused", valid=False,
                           reason="dangerous instruction refused",
                           requires_named_human=True)
        checked = self._check_command_payload(message_type, payload)
        if checked is not None:
            return checked
        observed = self.observe_telemetry(telemetry)
        if observed["level"] != "green":
            return _result(observed["level"], observed["decision"],
                           valid=False,
                           reason="telemetry gate: " + observed["reason"],
                           requires_named_human=True)
        full = self._full_name(topic.strip())
        return _result(
            "yellow", "plan_only_needs_supervisor", valid=True,
            plan=_envelope("ros2", "publish_plan", full,
                           {"message_type": message_type,
                            "payload": payload}),
            supervisor=self.supervisor_name,
            note="shadow plan only: nothing is published, no robot "
                 "moves; a certified adapter owns any real motion")

    def _check_command_payload(self, message_type, payload):
        if message_type in ("geometry_msgs/msg/Twist",
                            "geometry_msgs/msg/TwistStamped"):
            for field, cap in (("linear_x", _MAX_LINEAR_MPS),
                               ("linear_y", _MAX_LINEAR_MPS),
                               ("angular_z", _MAX_ANGULAR_RPS)):
                if field in payload and not _finite(payload[field],
                                                    -cap, cap):
                    return _result(
                        "red", "stop", valid=False, field=field,
                        reason=f"{field} outside shadow cap "
                               f"±{cap}: refused, not rewritten",
                        requires_named_human=True)
            if not any(f in payload for f in
                       ("linear_x", "linear_y", "angular_z")):
                return _result("red", "invalid", valid=False,
                               reason="Twist plan needs a velocity field")
        if message_type == "trajectory_msgs/msg/JointTrajectory":
            points = payload.get("points")
            if not isinstance(points, list) or not points \
                    or len(points) > 100:
                return _result("red", "invalid", valid=False,
                               reason="trajectory needs 1-100 points")
            for point in points:
                if not isinstance(point, dict):
                    return _result("red", "invalid", valid=False,
                                   reason="trajectory point must be a dict")
                positions = point.get("positions")
                if not isinstance(positions, list) or not positions \
                        or len(positions) > 32 or any(
                            not _finite(p, -_MAX_JOINT_RAD, _MAX_JOINT_RAD)
                            for p in positions):
                    return _result(
                        "red", "stop", valid=False,
                        reason="joint position outside shadow cap: "
                               "refused", requires_named_human=True)
        return None

    # -- emergency stop ---------------------------------------------
    def press_estop(self):
        self._estop_latched = True
        return _result("red", "stop", valid=True, estop_latched=True,
                       reason="emergency stop latched (anyone may press)",
                       requires_named_human=True)

    def clear_estop(self, supervisor_name=None, in_person=None):
        if not _named(supervisor_name) or in_person is not True:
            return _result("red", "stop", valid=False,
                           estop_latched=self._estop_latched,
                           reason="only a named supervisor, in person, "
                                  "clears the emergency stop; software "
                                  "never resets a real one",
                           requires_named_human=True)
        self._estop_latched = False
        return _result("yellow", "verify", valid=True,
                       estop_latched=False,
                       reason="shadow latch cleared by named supervisor; "
                              "real hardware stop is cleared on the "
                              "hardware, never by software")


# ----------------------------------------------------------------- MQTT
def validate_mqtt_topic(topic, allow_wildcards=False):
    """Validate an MQTT topic (or topic filter when wildcards allowed)."""
    if not isinstance(topic, str) or not topic.strip():
        return _result("red", "invalid", valid=False,
                       reason="MQTT topic must be a non-empty string")
    text = topic.strip()
    if len(text.encode("utf-8")) > 512:
        return _result("red", "invalid", valid=False,
                       reason="MQTT topic too long")
    if any(ord(c) < 32 or ord(c) == 127 for c in text):
        return _result("red", "invalid", valid=False,
                       reason="control characters are not allowed")
    if _SECRET_RE.search(text):
        return _result("red", "stop", valid=False,
                       reason="secrets never belong in an MQTT topic",
                       requires_named_human=True)
    if text.startswith("$"):
        return _result("red", "invalid", valid=False,
                       reason="$ topics are broker-internal, not ours")
    levels = text.split("/")
    if any(level == "" for level in levels):
        return _result("red", "invalid", valid=False,
                       reason="empty topic level")
    for index, level in enumerate(levels):
        if "+" in level or "#" in level:
            if not allow_wildcards:
                return _result(
                    "red", "invalid", valid=False,
                    reason="wildcards (+/#) are for subscribing, "
                           "never for publishing")
            if level == "#" and index != len(levels) - 1:
                return _result("red", "invalid", valid=False,
                               reason="# must be the last level")
            if level not in ("+", "#"):
                return _result("red", "invalid", valid=False,
                               reason="wildcard must fill a whole level")
    return _result("green", "allow_shadow_only", valid=True,
                   topic=text, levels=len(levels),
                   wildcard=any(level in ("+", "#") for level in levels))


class MqttShadowAdapter:
    """Plan MQTT subscriptions/publications in shadow mode only.

    ``broker`` is a label for the plan (for example
    ``mqtts://broker.example:8883``); it is validated as text and is
    never connected to.  Credentials in the label are refused.
    """

    def __init__(self, broker=None, supervisor_name=None,
                 shadow_mode=True):
        self.broker = broker
        self.supervisor_name = supervisor_name
        self.shadow_mode = shadow_mode
        self._estop_latched = False

    def check_setup(self):
        if self.shadow_mode is not True:
            return _result("red", "stop", valid=False,
                           reason="shadow_mode must be explicit True here; "
                                  "real publishing needs the owner's "
                                  "certified setup",
                           requires_named_human=True)
        if self.broker is not None:
            if not isinstance(self.broker, str) \
                    or not re.match(r"^mqtts?://[A-Za-z0-9.\-]+"
                                    r"(:\d{1,5})?$", self.broker.strip()):
                return _result("red", "invalid", valid=False,
                               reason="broker label must look like "
                                      "mqtt://host[:port] or "
                                      "mqtts://host[:port], with no "
                                      "credentials in it")
            if self.broker.strip().startswith("mqtt://"):
                return _result("yellow", "verify", valid=True,
                               broker=self.broker.strip(),
                               reason="plain mqtt:// is unencrypted; "
                                      "prefer mqtts:// for anything real")
        return _result("green", "allow_shadow_only", valid=True,
                       broker=self.broker,
                       supervisor_named=_named(self.supervisor_name),
                       estop_latched=self._estop_latched)

    def plan_subscribe(self, topic_filter=None, qos=1):
        setup = self.check_setup()
        if setup["level"] == "red":
            return setup
        checked = validate_mqtt_topic(topic_filter, allow_wildcards=True)
        if not checked["valid"]:
            return checked
        if qos not in (0, 1, 2) or isinstance(qos, bool):
            return _result("red", "invalid", valid=False,
                           reason="QoS must be 0, 1 or 2")
        return _result(
            "green", "allow_shadow_only", valid=True,
            plan=_envelope("mqtt", "subscribe_plan",
                           topic_filter.strip(), {"qos": qos}),
            note="plan only: no broker is contacted, nothing arrives")

    def plan_publish(self, topic=None, payload=None, qos=1, retain=False,
                     kind="telemetry", telemetry=None):
        setup = self.check_setup()
        if setup["level"] == "red":
            return setup
        if self._estop_latched:
            return _result("red", "stop", valid=False,
                           reason="emergency stop latched; a named "
                                  "supervisor clears it in person",
                           requires_named_human=True)
        if kind not in MQTT_TOPIC_KINDS:
            return _result("red", "invalid", valid=False,
                           reason="unknown MQTT topic kind")
        checked = validate_mqtt_topic(topic, allow_wildcards=False)
        if not checked["valid"]:
            return checked
        if qos not in (0, 1, 2) or isinstance(qos, bool):
            return _result("red", "invalid", valid=False,
                           reason="QoS must be 0, 1 or 2")
        if retain not in (True, False):
            return _result("red", "invalid", valid=False,
                           reason="retain must be True or False")
        if kind == "command" and retain is True:
            return _result("red", "stop", valid=False,
                           reason="retained command refused: it would "
                                  "replay on every reconnect",
                           requires_named_human=True)
        if not isinstance(payload, (dict, str)):
            return _result("red", "invalid", valid=False,
                           reason="payload must be a dict or short text")
        text = payload if isinstance(payload, str) else json.dumps(
            payload, ensure_ascii=False, default=str)
        if len(text.encode("utf-8")) > _MAX_PAYLOAD_BYTES:
            return _result("red", "invalid", valid=False,
                           reason="payload too large for a shadow plan")
        if _SECRET_RE.search(text):
            return _result("red", "stop", valid=False,
                           reason="secrets never belong in a payload",
                           requires_named_human=True)
        if _dangerous(text):
            return _result("red", "refused", valid=False,
                           reason="dangerous instruction refused",
                           requires_named_human=True)
        if kind == "command":
            if not _named(self.supervisor_name):
                return _result("red", "stop", valid=False,
                               reason="a named supervisor is required "
                                      "for any command-shaped plan",
                               requires_named_human=True)
            gate = Ros2ShadowAdapter(
                supervisor_name=self.supervisor_name
            ).observe_telemetry(telemetry)
            if gate["level"] != "green":
                return _result(gate["level"], gate["decision"],
                               valid=False,
                               reason="telemetry gate: " + gate["reason"],
                               requires_named_human=True)
        level = "yellow" if kind == "command" else "green"
        return _result(
            level, "plan_only_needs_supervisor" if kind == "command"
            else "allow_shadow_only", valid=True,
            plan=_envelope("mqtt", "publish_plan", topic.strip(),
                           {"kind": kind, "qos": qos, "retain": retain,
                            "payload": payload}),
            note="shadow plan only: nothing is published to any broker")

    def press_estop(self):
        self._estop_latched = True
        return _result("red", "stop", valid=True, estop_latched=True,
                       reason="emergency stop latched (anyone may press)",
                       requires_named_human=True)

    def clear_estop(self, supervisor_name=None, in_person=None):
        if not _named(supervisor_name) or in_person is not True:
            return _result("red", "stop", valid=False,
                           estop_latched=self._estop_latched,
                           reason="only a named supervisor, in person, "
                                  "clears the emergency stop",
                           requires_named_human=True)
        self._estop_latched = False
        return _result("yellow", "verify", valid=True,
                       estop_latched=False,
                       reason="shadow latch cleared by named supervisor")


# ------------------------------------------------------------- catalog
def ros2_mqtt_catalog():
    """What these adapters understand, in plain language."""
    return {
        "ros2_telemetry_types": dict(ROS2_TELEMETRY_TYPES),
        "ros2_command_types_plan_only": dict(ROS2_COMMAND_TYPES),
        "mqtt_topic_kinds": dict(MQTT_TOPIC_KINDS),
        "shadow_caps": {"max_linear_mps": _MAX_LINEAR_MPS,
                        "max_angular_rps": _MAX_ANGULAR_RPS,
                        "max_joint_rad": _MAX_JOINT_RAD,
                        "max_payload_bytes": _MAX_PAYLOAD_BYTES,
                        "max_telemetry_age_seconds": 5.0},
        "plain_language": {
            "ros2": "the common language many robots speak",
            "mqtt": "a lightweight messenger for sensors and machines",
            "shadow": "observe and simulate; never command anything real",
        },
        **_BASE,
    }


def ros2_mqtt_conformance():
    """Self-checks a manufacturer/tester can run offline."""
    checks = []

    def add(name, ok):
        checks.append({"check": name, "ok": bool(ok)})

    good_telemetry = {"age_seconds": 1.0, "battery_percent": 80,
                      "person_nearby": False}
    ros = Ros2ShadowAdapter(supervisor_name="Maria Supervisora")
    add("ros2 setup green", ros.check_setup()["level"] == "green")
    add("ros2 subscribe plan only",
        ros.plan_subscribe("battery", "sensor_msgs/msg/BatteryState")
        ["plan"]["would_send"] is False)
    add("ros2 bad name refused",
        not validate_ros2_name("9bad-name")["valid"])
    add("ros2 twist within cap planned, not sent",
        ros.plan_publish("cmd_vel", "geometry_msgs/msg/Twist",
                         {"linear_x": 0.3},
                         telemetry=good_telemetry)["valid"])
    add("ros2 twist over cap refused",
        not ros.plan_publish("cmd_vel", "geometry_msgs/msg/Twist",
                             {"linear_x": 9.9},
                             telemetry=good_telemetry)["valid"])
    add("ros2 stale telemetry stops",
        not ros.plan_publish("cmd_vel", "geometry_msgs/msg/Twist",
                             {"linear_x": 0.3},
                             telemetry={"age_seconds": 60,
                                        "person_nearby": False})["valid"])
    add("ros2 person nearby stops",
        ros.observe_telemetry({"age_seconds": 0.5,
                               "person_nearby": True})["level"] == "red")
    mqtt = MqttShadowAdapter(broker="mqtts://broker.example:8883",
                             supervisor_name="Maria Supervisora")
    add("mqtt subscribe wildcard plan only",
        mqtt.plan_subscribe("home/+/temperature")
        ["plan"]["would_send"] is False)
    add("mqtt publish wildcard refused",
        not mqtt.plan_publish("home/+/temperature",
                              {"celsius": 21})["valid"])
    add("mqtt retained command refused",
        not mqtt.plan_publish("robot/command", {"move": "forward"},
                              kind="command", retain=True,
                              telemetry=good_telemetry)["valid"])
    add("mqtt telemetry plan only",
        mqtt.plan_publish("home/kitchen/temperature",
                          {"celsius": 21})["plan"]["would_send"] is False)
    add("nothing executes or connects",
        all(v is False for v in (
            _BASE["executes"], _BASE["sends"], _BASE["moves_robot"],
            _BASE["network_opened"], _BASE["connected"])))
    passed = sum(1 for c in checks if c["ok"])
    return {"checks": checks, "passed": passed, "total": len(checks),
            "all_ok": passed == len(checks), **_BASE}


def run_all_tests():
    """Internal checks; returns counts, never raises on bad input."""
    report = ros2_mqtt_conformance()
    return {"passed": report["passed"], "total": report["total"],
            "all_ok": report["all_ok"], "checks": report["checks"]}
