"""Robot-supervised autonomy: no person per task.

The owner writes an :class:`AutonomyPolicy` once. From then on a
supervising robot approves each command, robots recover from ordinary
problems by themselves, another robot takes over when one stops, and
only what needs a person (licensed acts, a pressed e-stop, an unknown
outcome) goes to a queue that never holds up the other work.

Rules no setting changes:
1. The supervisor approves inside the owner's policy, or holds. It
   never widens a limit and never runs a red check.
2. Each approval is bound to one exact command, single use, 5 s.
3. In doubt the robot does the safe thing by itself (wait, charge,
   pause and alert) instead of waiting for a person.
4. Anyone can press emergency stop; software never resets a real one.

Physical motion still belongs to the manufacturer's certified layer.
"""
from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, replace

from automation_decision import DecisionEnvelope
from automation_robot_control import (ROBOT_CATALOG, RobotCommand,
                                      RobotController,
                                      SimulatedRobotAdapter, command_payload)

APPROVAL_TTL_S = 5.0
# Brazil. Nothing is dialled here: the integrator delivers the alert.
ALERT_NUMBERS = {"fire": "193", "smoke": "193", "gas": "193",
                 "person_down": "192", "intrusion": "190"}
_MOTION = ("move_to", "follow_path", "dock", "return_home")
_TRANSIENT = ("obstacle too close", "telemetry is stale",
              "telemetry unavailable", "battery below safe minimum",
              "telemetry lost")


def autonomy_level(family: str) -> dict:
    """What a family needs to work with no person per task, read from
    the safety flags already in ROBOT_CATALOG."""
    profile = ROBOT_CATALOG.get(family)
    if profile is None:
        raise ValueError(f"unknown robot family: {family!r}")
    needs = []
    if not profile.get("plan_only"):
        if (profile.get("professional_required")
                or profile.get("license_required")
                or profile.get("critical")):
            needs.append("signature")
        if profile.get("supervisor_present_required"):
            needs.append("isolated_area")
    level = "plan_only" if profile.get("plan_only") else \
        "+".join(needs) or "alone"
    return {"family": family, "level": level, "needs": needs,
            "stops_for_people": bool(profile.get("people_stop")),
            "consent": bool(profile.get("consent_required"))}


def autonomy_map() -> dict:
    """Every family grouped by level."""
    families: dict[str, list] = {}
    for family in sorted(ROBOT_CATALOG):
        families.setdefault(autonomy_level(family)["level"], []).append(family)
    return {"total": len(ROBOT_CATALOG),
            "counts": {k: len(v) for k, v in families.items()},
            "families": families,
            "meaning": {
                "alone": "robot works with a robot supervisor, no person",
                "signature": "a named professional signs each shift once",
                "isolated_area": "closed area with nobody inside",
                "signature+isolated_area": "both of the above",
                "plan_only": "robot plans; a professional does the act"}}


@dataclass(frozen=True)
class AutonomyPolicy:
    """Written once by the owner, who answers for the robots."""
    owner: str
    geofence: tuple = ()
    allowed_kinds: frozenset = frozenset(_MOTION) | {
        "pick", "place", "grip", "release", "inspect", "speak", "charge"}
    max_speed_mps: float = 1.0
    isolated_area: bool = False
    professional: str = ""
    shift_ends_at: float = 0.0
    consent: bool = False
    max_waits: int = 5

    def signed(self) -> bool:
        """A signature covers one shift, never more than 24 hours."""
        return bool(self.professional.strip()) and \
            0 < self.shift_ends_at - time.time() <= 24 * 3600


class RobotSupervisor:
    """A second robot that checks every command. ``sensor`` is its own
    hardware, returning people_nearby, obstacle_m and hazards; danger
    seen by either robot counts."""

    def __init__(self, robot_id: str, policy: AutonomyPolicy, sensor=None):
        if not str(robot_id or "").strip():
            raise ValueError("robot supervisor id required")
        self.robot_id, self.policy, self.sensor = robot_id, policy, sensor

    def review(self, command: RobotCommand,
               controller: RobotController) -> tuple:
        """("approve", command) or (verdict, reason), where verdict is
        wait, charge, emergency, refuse or person."""
        if command.kind in ("stop", "pause"):
            return "approve", command  # stopping is always allowed
        try:
            own = dict(self.sensor()) if self.sensor else {}
            seen = dict(controller.adapter.telemetry())
        except Exception as exc:
            return "wait", f"supervisor is blind ({type(exc).__name__})"
        hazards = set()
        for source in (own, seen):
            found = source.get("hazards") or ()
            hazards.update([found] if isinstance(found, str) else found)
        if hazards:
            return "emergency", sorted(hazards)
        people = seen.get("people_nearby") is not False or (
            self.sensor is not None
            and own.get("people_nearby") is not False)
        policy = self.policy
        if command.kind not in policy.allowed_kinds:
            return "refuse", f"{command.kind} is outside the owner's policy"
        try:
            info = autonomy_level(seen.get("family", ""))
        except ValueError as exc:
            return "refuse", str(exc)
        simulation = controller.mode == "simulation"
        if info["level"] == "plan_only" and not simulation:
            return "person", "plan-only: a professional does this act"
        if "signature" in info["needs"] and not policy.signed():
            return "person", "a named professional must sign the shift"
        if info["consent"] and not policy.consent:
            return "person", "consent of the people served is missing"
        if "isolated_area" in info["needs"]:
            if not policy.isolated_area:
                return "person", "needs an isolated area or a person present"
            if people:
                return "wait", "someone entered the isolated area"
        if info["stops_for_people"] and people:
            return "wait", "person nearby: holding until they leave"
        try:
            if command.kind != "charge" and \
                    seen["battery_pct"] < controller.min_battery_pct:
                return "charge", "battery low"
            if command.kind in _MOTION and self.sensor is not None \
                    and own["obstacle_m"] < controller.min_obstacle_m:
                return "wait", "supervisor sees an obstacle"
        except (KeyError, TypeError):
            return "wait", "sensor reading missing"
        # Only ever lower the speed.
        profile = ROBOT_CATALOG[info["family"]]
        near = profile.get("near_people_mps", 0.3)
        limit = min(policy.max_speed_mps, near if people
                    else profile.get("max_speed_mps", near))
        speed = command.speed_mps
        if speed is None:
            command = replace(command, speed_mps=min(limit, near))
        elif isinstance(speed, (int, float)) and speed > limit:
            command = replace(command, speed_mps=limit)
        return "approve", command

    def approve(self, command: RobotCommand) -> DecisionEnvelope:
        payload = command_payload(command)
        return DecisionEnvelope.create(
            payload, ttl_seconds=APPROVAL_TTL_S
        ).approve(self.robot_id, payload=payload)


class AutonomousRunner:
    """One robot working through a queue under a robot supervisor.
    ``on_wait(reason)`` is where real code sleeps before retrying."""

    def __init__(self, controller: RobotController,
                 supervisor: RobotSupervisor, on_wait=None):
        policy = supervisor.policy
        if controller.supervisor != policy.owner:
            raise ValueError("controller and policy have different owners")
        if not getattr(controller.adapter, "simulation", False):
            if supervisor.sensor is None:
                raise ValueError("a real robot needs a supervisor with "
                                 "its own sensor")
            if len(policy.geofence) < 3:
                raise ValueError("a real robot needs a geofence")
        if policy.geofence:
            fence = [tuple(point) for point in policy.geofence]
            if controller.geofence not in (None, fence):
                raise ValueError("controller and policy geofences differ")
            controller.geofence = fence
        self.controller, self.supervisor = controller, supervisor
        self.on_wait = on_wait or (lambda reason: None)

    def start(self) -> dict:
        """The owner's one action: motion on, supervision delegated."""
        owner = self.supervisor.policy.owner
        if self.supervisor.policy.signed():
            self.controller.responsible_professional = \
                self.supervisor.policy.professional
        result = self.controller.enable_motion(owner)
        if not result["ok"]:
            return result
        return self.controller.delegate_to(self.supervisor.robot_id, owner)

    @property
    def family(self) -> str:
        try:
            return self.controller.adapter.telemetry().get("family", "")
        except Exception:
            return ""

    def healthy(self) -> bool:
        controller = self.controller
        try:
            stopped = controller.adapter.telemetry().get("estop")
        except Exception:
            return False
        return not (stopped or controller.estop_latched
                    or controller._unknown_outcome)

    def _send(self, command: RobotCommand) -> dict:
        try:
            approval = self.supervisor.approve(command)
        except (TypeError, ValueError) as exc:
            return {"executed": False, "reasons": [str(exc)]}
        return self.controller.execute_delegated(command, approval)

    def run(self, commands: list) -> dict:
        report = {key: [] for key in ("done", "refused", "waiting",
                                      "needs_person", "blocked", "alerts")}
        queue = deque((command, 0) for command in commands)
        while queue:
            command, waits = queue.popleft()
            if not self.healthy():
                # Never sent, so another robot can safely take it.
                report["blocked"].append((command, "robot is stopped"))
                continue
            verdict, detail = self.supervisor.review(command, self.controller)
            if verdict == "emergency":
                self.controller.execute(RobotCommand("pause"))
                for hazard in detail:
                    alert = (hazard, ALERT_NUMBERS.get(hazard, "owner"))
                    if alert not in report["alerts"]:
                        report["alerts"].append(alert)
                verdict, detail = "wait", "hazard: " + ", ".join(detail)
            elif verdict == "charge":
                # The charge order is reviewed like any other.
                verdict, order = self.supervisor.review(
                    RobotCommand("charge"), self.controller)
                if verdict == "approve":
                    verdict = "wait" if self._send(order).get("executed") \
                        else "refuse"
            if verdict == "approve":
                result = self._send(detail)
                if result.get("executed"):
                    report["done"].append((command, "done"))
                    continue
                detail = "; ".join(result.get("reasons", [])) \
                    or result.get("note", "not executed")
                if self.controller._unknown_outcome:
                    # It may have happened: never retry or hand over.
                    verdict = "person"
                elif any(text in detail for text in _TRANSIENT):
                    verdict = "wait"
                else:
                    verdict = "refuse"
            if verdict == "wait" and waits < self.supervisor.policy.max_waits:
                self.on_wait(detail)
                queue.append((command, waits + 1))
                continue
            key = {"wait": "waiting", "refuse": "refused",
                   "person": "needs_person"}[verdict]
            report[key].append((command, detail))
        report["autonomy_pct"] = round(
            100 * len(report["done"]) / len(commands), 1) if commands else 100.0
        return report


def run_fleet(runners: list, jobs: list) -> dict:
    """``jobs`` is [(family, command)]. When a robot stops, the jobs it
    never sent go to the next healthy robot of the same family."""
    total = {key: [] for key in ("done", "refused", "waiting",
                                 "needs_person", "blocked", "alerts")}
    total["handovers"] = 0
    queues: dict[str, list] = {}
    for family, command in jobs:
        queues.setdefault(family, []).append(command)
    for family, pending in queues.items():
        handed = False
        for runner in (r for r in runners if r.family == family):
            if not pending:
                break
            if not runner.healthy():
                continue
            total["handovers"] += len(pending) if handed else 0
            report = runner.run(pending)
            for key in ("done", "refused", "waiting", "needs_person"):
                total[key] += report[key]
            total["alerts"] += [a for a in report["alerts"]
                                if a not in total["alerts"]]
            pending = [command for command, _ in report["blocked"]]
            handed = True
        total["blocked"] += [(c, f"no healthy {family}") for c in pending]
    total["autonomy_pct"] = round(
        100 * len(total["done"]) / len(jobs), 1) if jobs else 100.0
    return total


def simulate_shift() -> dict:
    """A simulated street-sweeping shift with no person involved: a
    passer-by, a flat battery and one robot stopped by someone."""
    policy = AutonomyPolicy(owner="demo-owner",
                            geofence=((0, 0), (50, 0), (50, 50), (0, 50)))

    class Sweeper(SimulatedRobotAdapter):
        stop_after = None

        def execute(self, command):
            result = super().execute(command)
            if len(self.executed) == self.stop_after:
                self.state.estop = True  # someone presses the button
            return result

    events = []
    robots = [Sweeper(f"gari-{n}", "street_sweeper_robot") for n in (1, 2)]
    robots[0].stop_after = 3
    robots[0].state.people_nearby = True

    def on_wait(reason):
        events.append(reason)
        for robot in robots:
            robot.state.people_nearby = False

    runners = []
    for number, robot in enumerate(robots, start=1):
        controller = RobotController(robot, policy.owner,
                                     mode="autonomous_by_exception")
        runner = AutonomousRunner(
            controller, RobotSupervisor(f"fiscal-{number}", policy), on_wait)
        runner.start()
        runners.append(runner)
    robots[1].state.battery_pct = 10.0
    report = run_fleet(runners, [
        ("street_sweeper_robot", RobotCommand("move_to", {"x": x, "y": 5}))
        for x in (5, 10, 15, 20, 25, 30)])
    return {"simulation": True, "jobs": 6, "done": len(report["done"]),
            "autonomy_pct": report["autonomy_pct"],
            "handovers": report["handovers"],
            "needs_person": len(report["needs_person"]),
            "waits": sorted(set(events)),
            "recharges": sum(c["kind"] == "charge"
                             for r in robots for c in r.executed),
            "estop_still_latched": robots[0].state.estop}
