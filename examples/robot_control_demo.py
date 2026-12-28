"""Supervised robot control demo (simulation only, no real robot moves).

Run: python3 examples/robot_control_demo.py
Shows the full flow: catalog -> supervisor enables motion -> voice
order -> safety check -> confirmation -> simulated execution -> audit,
plus the emergency stop anyone can press.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from automation_robot_control import (
    RobotCommand, RobotController, SimulatedRobotAdapter,
    parse_voice_order, robot_catalog,
)


def main() -> None:
    print("Robot families covered:", robot_catalog()["count"])

    adapter = SimulatedRobotAdapter("amr-1", "warehouse_amr")
    controller = RobotController(
        adapter, supervisor="Ana", mode="supervised",
        geofence=[(0, 0), (10, 0), (10, 10), (0, 10)])

    print("Motion before enabling:",
          controller.execute(RobotCommand("move_to", {"x": 3, "y": 4}),
                             confirmed_by="Ana")["reasons"])
    print("Enable motion (supervisor):", controller.enable_motion("Ana"))

    order = parse_voice_order("vá até a prateleira")
    print("Voice order:", order)

    command = RobotCommand("move_to", {"x": 3, "y": 4}, speed_mps=1.0,
                           idempotency_key="demo-1")
    print("Safety check:", controller.check(command)["decision"])
    print("Without confirmation:",
          controller.execute(command)["reasons"])
    result = controller.execute(command, confirmed_by="Ana")
    print("Executed (simulation):", result["executed"],
          "new position:", adapter.state.x, adapter.state.y)

    print("Anyone presses emergency stop:",
          controller.emergency_stop("visitor"))
    print("Audit chain valid:", controller.audit.verify())


if __name__ == "__main__":
    main()
