"""ROS 2 / MQTT shadow adapters demo (simulation only).

Run: python3 examples/ros2_mqtt_shadow_demo.py
Nothing connects to a robot or a broker; every output is a plan.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from automation_ros2_mqtt_shadow import (  # noqa: E402
    MqttShadowAdapter, Ros2ShadowAdapter, ros2_mqtt_conformance,
)


def main() -> None:
    telemetry = {"age_seconds": 1.0, "battery_percent": 80,
                 "person_nearby": False}
    ros = Ros2ShadowAdapter(supervisor_name="Maria Supervisora")
    print("ROS 2 subscribe plan:",
          ros.plan_subscribe("battery",
                             "sensor_msgs/msg/BatteryState")["plan"])
    print("ROS 2 velocity plan (never sent):",
          ros.plan_publish("cmd_vel", "geometry_msgs/msg/Twist",
                           {"linear_x": 0.3},
                           telemetry=telemetry)["decision"])
    print("ROS 2 over-cap velocity refused:",
          ros.plan_publish("cmd_vel", "geometry_msgs/msg/Twist",
                           {"linear_x": 9.9},
                           telemetry=telemetry)["reason"])

    mqtt = MqttShadowAdapter(broker="mqtts://broker.example:8883",
                             supervisor_name="Maria Supervisora")
    print("MQTT subscribe plan:",
          mqtt.plan_subscribe("home/+/temperature")["plan"])
    print("MQTT retained command refused:",
          mqtt.plan_publish("robot/command", {"move": "forward"},
                            kind="command", retain=True,
                            telemetry=telemetry)["reason"])
    report = ros2_mqtt_conformance()
    print(f"Conformance: {report['passed']}/{report['total']} checks OK")


if __name__ == "__main__":
    main()
