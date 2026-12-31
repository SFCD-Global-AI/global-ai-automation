"""Supervised robot control layer for GLOBAL AI AUTOMATION.

This module is the bridge between a human order and a real robot:

    order -> plan -> simulate -> safety check -> human confirmation
          -> manufacturer adapter -> telemetry -> audit

It covers, as parameter profiles, the robot families that exist in the
world today: warehouse AMRs/AGVs, forklifts, industrial arms, cobots,
SCARA/delta/cartesian arms, humanoids, quadrupeds, bipeds, domestic and
service robots, delivery robots, agricultural/construction/mining
machines, medical/hospital robots, inspection drones, underwater and
space robots, exoskeletons and educational robots.

Hard safety line (never removed):
- Motion is OFF by default. A named human supervisor must enable it.
- This layer never drives motors directly and never overrides the
  manufacturer's certified safety layer (laser scanners, protective
  fields, emergency-stop circuits, joint torque limits). It sends
  high-level, bounded commands to a manufacturer adapter, which owns
  real motion and can always refuse.
- Weapons, war, mass destruction, attacks and spying without consent
  are refused outright, in every mode.
- Medical, aviation, rail, vehicle, energy and other critical robots
  stay plan/checklist/alert only unless a certified adapter and a
  qualified responsible professional are declared.
- Emergency stop is always available, latches, and only the supervisor
  can resume. Unknown outcome blocks retry. Every decision is audited
  in a tamper-evident hash chain.

No network calls and no third-party dependencies. A manufacturer (or a
simulator) supplies the adapter object; see ``SimulatedRobotAdapter``
for the exact contract and ``adapter_conformance_check`` to verify one.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass, field
from automation_decision import contains_term, robust_refusal_check

# ---------------------------------------------------------------- catalog

# Parameter profiles for the robot families that exist in the world.
# Speeds/forces are conservative starting ceilings for the supervision
# layer, never a substitute for the manufacturer's certified limits.
ROBOT_CATALOG = {
    "warehouse_amr": {"label": "Warehouse AMR (autonomous mobile robot)",
        "locomotion": "wheels", "manipulation": "none_or_lift",
        "max_speed_mps": 1.5, "near_people_mps": 0.5, "payload_kg": 500,
        "standards": ["ISO 3691-4", "ANSI/A3 R15.08"], "risk": "medium",
        "protocols": ["ros2", "mqtt", "rest", "vda5050"]},
    "agv": {"label": "AGV (automated guided vehicle)", "locomotion": "wheels",
        "manipulation": "none_or_lift", "max_speed_mps": 1.0,
        "near_people_mps": 0.3, "payload_kg": 1000,
        "standards": ["ISO 3691-4"], "risk": "medium",
        "protocols": ["mqtt", "opc_ua", "vda5050"]},
    "autonomous_forklift": {"label": "Autonomous forklift",
        "locomotion": "wheels", "manipulation": "forks",
        "max_speed_mps": 1.5, "near_people_mps": 0.3, "payload_kg": 2500,
        "standards": ["ISO 3691-4"], "risk": "high",
        "protocols": ["ros2", "mqtt", "opc_ua", "vda5050"]},
    "industrial_arm": {"label": "Industrial robot arm (6-axis)",
        "locomotion": "fixed", "manipulation": "arm",
        "max_speed_mps": 2.0, "near_people_mps": 0.25, "payload_kg": 200,
        "standards": ["ISO 10218-1:2025", "ISO 10218-2:2025"],
        "risk": "high", "protocols": ["ros2", "opc_ua", "ethercat", "profinet"]},
    "cobot": {"label": "Collaborative robot arm (cobot)",
        "locomotion": "fixed", "manipulation": "arm",
        "max_speed_mps": 1.0, "near_people_mps": 0.25, "payload_kg": 25,
        "standards": ["ISO 10218-1:2025", "ISO 10218-2:2025 (incl. former ISO/TS 15066 limits)"],
        "risk": "medium", "protocols": ["ros2", "rest", "opc_ua"]},
    "scara_arm": {"label": "SCARA arm", "locomotion": "fixed",
        "manipulation": "arm", "max_speed_mps": 2.0,
        "near_people_mps": 0.25, "payload_kg": 20,
        "standards": ["ISO 10218-1:2025", "ISO 10218-2:2025"],
        "risk": "high", "protocols": ["ros2", "ethercat", "modbus"]},
    "delta_arm": {"label": "Delta / parallel pick-and-place robot",
        "locomotion": "fixed", "manipulation": "arm",
        "max_speed_mps": 3.0, "near_people_mps": 0.25, "payload_kg": 10,
        "standards": ["ISO 10218-1:2025", "ISO 10218-2:2025"],
        "risk": "high", "protocols": ["ethercat", "opc_ua"]},
    "cartesian_gantry": {"label": "Cartesian / gantry robot",
        "locomotion": "rails", "manipulation": "arm",
        "max_speed_mps": 1.5, "near_people_mps": 0.25, "payload_kg": 500,
        "standards": ["ISO 10218-1:2025", "ISO 10218-2:2025"],
        "risk": "high", "protocols": ["opc_ua", "modbus", "ethercat"]},
    "humanoid": {"label": "Humanoid robot", "locomotion": "biped",
        "manipulation": "two_arms_hands", "max_speed_mps": 1.2,
        "near_people_mps": 0.3, "payload_kg": 20,
        "standards": ["ISO/CD 25785-1 (draft)", "ISO 10218 by analogy",
                      "ISO 3691-4 by analogy"], "risk": "high",
        "protocols": ["ros2", "mqtt", "rest"]},
    "wheeled_humanoid": {"label": "Wheeled humanoid / torso robot",
        "locomotion": "wheels", "manipulation": "two_arms",
        "max_speed_mps": 1.0, "near_people_mps": 0.3, "payload_kg": 15,
        "standards": ["ISO 13482", "ISO/CD 25785-1 (draft)"],
        "risk": "medium", "protocols": ["ros2", "mqtt", "rest"]},
    "quadruped": {"label": "Quadruped robot (robot dog)",
        "locomotion": "legs", "manipulation": "none_or_arm",
        "max_speed_mps": 2.0, "near_people_mps": 0.5, "payload_kg": 15,
        "standards": ["ISO/CD 25785-1 (draft)"], "risk": "medium",
        "protocols": ["ros2", "mqtt", "rest"]},
    "biped": {"label": "Bipedal robot", "locomotion": "biped",
        "manipulation": "none_or_arms", "max_speed_mps": 1.0,
        "near_people_mps": 0.3, "payload_kg": 10,
        "standards": ["ISO/CD 25785-1 (draft)"], "risk": "high",
        "protocols": ["ros2", "rest"]},
    "domestic_robot": {"label": "Domestic robot (vacuum, mop, mower)",
        "locomotion": "wheels", "manipulation": "none",
        "max_speed_mps": 0.5, "near_people_mps": 0.3, "payload_kg": 0,
        "standards": ["ISO 13482", "IEC 60335"], "risk": "low",
        "protocols": ["mqtt", "rest", "matter"]},
    "service_robot": {"label": "Service / reception / retail robot",
        "locomotion": "wheels", "manipulation": "none_or_arm",
        "max_speed_mps": 1.0, "near_people_mps": 0.3, "payload_kg": 10,
        "standards": ["ISO 13482", "ANSI/CAN/UL 3300"], "risk": "medium",
        "protocols": ["ros2", "mqtt", "rest"]},
    "delivery_robot": {"label": "Sidewalk delivery robot",
        "locomotion": "wheels", "manipulation": "cargo_box",
        "max_speed_mps": 1.5, "near_people_mps": 0.5, "payload_kg": 30,
        "standards": ["ISO 13482", "local sidewalk rules"], "risk": "medium",
        "protocols": ["ros2", "mqtt", "rest"]},
    "hospital_robot": {"label": "Hospital logistics / disinfection robot",
        "locomotion": "wheels", "manipulation": "cargo_or_uv",
        "max_speed_mps": 1.0, "near_people_mps": 0.3, "payload_kg": 100,
        "standards": ["ISO 13482", "hospital safety rules"],
        "risk": "high", "protocols": ["ros2", "mqtt", "rest"],
        "critical": True},
    "surgical_robot": {"label": "Surgical robot", "locomotion": "fixed",
        "manipulation": "surgical_arms", "max_speed_mps": 0.1,
        "near_people_mps": 0.05, "payload_kg": 5,
        "standards": ["IEC 80601-2-77", "medical device regulation"],
        "risk": "critical", "protocols": ["ros2", "proprietary_sdk"],
        "critical": True, "plan_only": True},
    "rehabilitation_robot": {"label": "Rehabilitation / exoskeleton robot",
        "locomotion": "worn", "manipulation": "assist",
        "max_speed_mps": 0.8, "near_people_mps": 0.3, "payload_kg": 0,
        "standards": ["ISO 13482", "IEC 80601"], "risk": "critical",
        "protocols": ["ros2", "rest"], "critical": True, "plan_only": True},
    "agricultural_robot": {"label": "Agricultural field robot (generic)",
        "locomotion": "wheels_or_tracks", "manipulation": "implement",
        "max_speed_mps": 3.0, "near_people_mps": 0.5, "payload_kg": 1000,
        "standards": ["ISO 18497", "ISO 25119"], "risk": "high",
        "protocols": ["ros2", "mqtt", "isobus", "can"],
        "sector": "agriculture"},
    # --- agricultural families (simulation/planning only) ---
    "autonomous_tractor": {"label": "Autonomous tractor",
        "locomotion": "wheels_or_tracks", "manipulation": "implement",
        "max_speed_mps": 3.0, "near_people_mps": 0.5, "payload_kg": 2000,
        "standards": ["ISO 18497", "ISO 25119", "NR-31 (BR) by analogy"],
        "risk": "high", "protocols": ["ros2", "mqtt", "isobus", "can"],
        "sector": "agriculture",
        "examples": "driverless tractors tilling/planting mapped fields"},
    "autonomous_combine_harvester": {
        "label": "Autonomous combine harvester",
        "locomotion": "wheels_or_tracks", "manipulation": "harvester_head",
        "max_speed_mps": 2.5, "near_people_mps": 0.3, "payload_kg": 5000,
        "standards": ["ISO 18497", "ISO 25119", "NR-31 (BR) by analogy"],
        "risk": "high", "protocols": ["ros2", "mqtt", "isobus", "can"],
        "sector": "agriculture",
        "examples": "self-driving grain harvesters following crop rows"},
    "robotic_planter_seeder": {"label": "Robotic planter / seeder",
        "locomotion": "wheels", "manipulation": "seed_metering",
        "max_speed_mps": 2.0, "near_people_mps": 0.3, "payload_kg": 500,
        "standards": ["ISO 18497", "ISO 25119"], "risk": "high",
        "protocols": ["ros2", "mqtt", "isobus", "can"],
        "sector": "agriculture",
        "examples": "solar field robots sowing seed by seed in rows"},
    "weeding_robot": {"label": "Mechanical weeding robot",
        "locomotion": "wheels", "manipulation": "hoe_or_laser_free_tool",
        "max_speed_mps": 1.0, "near_people_mps": 0.3, "payload_kg": 100,
        "standards": ["ISO 18497", "ISO 25119"], "risk": "medium",
        "protocols": ["ros2", "mqtt"], "sector": "agriculture",
        "examples": "camera-guided robots removing weeds between rows"},
    "fruit_picking_robot": {"label": "Fruit / vegetable picking robot",
        "locomotion": "wheels_or_rails", "manipulation": "soft_gripper_arm",
        "max_speed_mps": 0.8, "near_people_mps": 0.25, "payload_kg": 100,
        "standards": ["ISO 18497", "ISO 10218-2:2025 by analogy"],
        "risk": "medium", "protocols": ["ros2", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "orchard/greenhouse robots picking ripe fruit gently"},
    "farm_humanoid_worker": {"label": "Farm humanoid worker",
        "locomotion": "biped", "manipulation": "two_arms_hands",
        "max_speed_mps": 1.0, "near_people_mps": 0.3, "payload_kg": 20,
        "standards": ["ISO/CD 25785-1 (draft)", "ISO 18497 by analogy",
                      "NR-31 (BR) by analogy"], "risk": "high",
        "protocols": ["ros2", "mqtt", "rest"], "sector": "agriculture",
        "examples": "humanoids carrying crates and tending crop rows"},
    "milking_robot": {"label": "Automatic milking robot",
        "locomotion": "fixed", "manipulation": "milking_arm",
        "max_speed_mps": 0.2, "near_people_mps": 0.1, "payload_kg": 50,
        "standards": ["ISO 20966", "animal welfare rules"],
        "risk": "medium", "protocols": ["opc_ua", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "voluntary milking stations cows walk into alone"},
    "livestock_feeding_robot": {"label": "Livestock feeding robot",
        "locomotion": "wheels_or_rails", "manipulation": "feed_dispenser",
        "max_speed_mps": 0.8, "near_people_mps": 0.3, "payload_kg": 500,
        "standards": ["ISO 18497", "animal welfare rules"],
        "risk": "medium", "protocols": ["mqtt", "opc_ua", "rest"],
        "sector": "agriculture",
        "examples": "barn robots pushing/mixing feed along the alley"},
    "greenhouse_robot": {"label": "Greenhouse robot",
        "locomotion": "rails_or_wheels", "manipulation": "arm_or_sensor",
        "max_speed_mps": 0.8, "near_people_mps": 0.25, "payload_kg": 50,
        "standards": ["ISO 18497 by analogy", "ISO 10218-2:2025 by analogy"],
        "risk": "medium", "protocols": ["ros2", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "rail robots scouting, pruning and picking in greenhouses"},
    # --- seedling nursery + fruit/vegetable (hortifruti) families ---
    "seedling_nursery_robot": {
        "label": "Seedling nursery robot (tray seeding, transplanting, "
                 "precision irrigation)",
        "locomotion": "rails_or_wheels",
        "manipulation": "seeder_transplanter_irrigation",
        "max_speed_mps": 0.5, "near_people_mps": 0.2, "payload_kg": 30,
        "standards": ["ISO 18497 by analogy",
                      "ISO 10218-2:2025 by analogy", "NR-31 (BR) by analogy"],
        "risk": "medium", "protocols": ["ros2", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "nursery lines sowing trays seed by seed, "
                    "transplanting seedlings and watering precisely"},
    "grafting_robot": {"label": "Grafting robot (enxertia)",
        "locomotion": "fixed", "manipulation": "blade_and_clip",
        "max_speed_mps": 0.2, "near_people_mps": 0.05, "payload_kg": 5,
        "standards": ["ISO 10218-2:2025 by analogy",
                      "machine guarding rules"],
        "risk": "high", "protocols": ["ros2", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "bench robots cutting and joining rootstock/scion "
                    "seedlings; blade work needs a supervisor present"},
    "pruning_robot": {"label": "Pruning robot (poda)",
        "locomotion": "wheels_or_rails", "manipulation": "pruning_tool",
        "max_speed_mps": 0.5, "near_people_mps": 0.2, "payload_kg": 20,
        "standards": ["ISO 18497 by analogy",
                      "ISO 10218-2:2025 by analogy"],
        "risk": "high", "protocols": ["ros2", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "orchard/vine robots trimming branches by plan"},
    "crop_scouting_robot": {
        "label": "Crop scouting robot (pest/disease imaging, alert only)",
        "locomotion": "wheels_or_rails", "manipulation": "camera_sensor",
        "max_speed_mps": 0.8, "near_people_mps": 0.25, "payload_kg": 10,
        "standards": ["ISO 18497 by analogy", "privacy law"],
        "risk": "medium", "protocols": ["ros2", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "camera robots spotting pests/disease and alerting "
                    "the agronomist; never applies product by itself"},
    "selective_harvest_robot": {
        "label": "Selective fruit/vegetable harvest robot (ripeness)",
        "locomotion": "wheels_or_rails", "manipulation": "soft_gripper_arm",
        "max_speed_mps": 0.6, "near_people_mps": 0.2, "payload_kg": 60,
        "standards": ["ISO 18497 by analogy",
                      "ISO 10218-2:2025 by analogy",
                      "food hygiene rules"],
        "risk": "medium", "protocols": ["ros2", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "robots picking only ripe produce, leaving the rest "
                    "to mature"},
    "produce_sorting_robot": {
        "label": "Post-harvest sorting/grading robot (seleção)",
        "locomotion": "fixed", "manipulation": "conveyor_vision_sorter",
        "max_speed_mps": 0.5, "near_people_mps": 0.2, "payload_kg": 100,
        "standards": ["ISO 10218-2:2025 by analogy",
                      "food hygiene rules"],
        "risk": "medium", "protocols": ["opc_ua", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "vision lines grading produce and separating "
                    "damaged/rotten items"},
    "produce_packing_robot": {
        "label": "Produce packing robot (embalagem)",
        "locomotion": "fixed", "manipulation": "packer_arm",
        "max_speed_mps": 0.5, "near_people_mps": 0.2, "payload_kg": 50,
        "standards": ["ISO 10218-2:2025 by analogy",
                      "food hygiene rules"],
        "risk": "medium", "protocols": ["opc_ua", "mqtt", "rest"],
        "sector": "agriculture",
        "examples": "packing-house robots boxing graded produce gently"},
    "monitored_cold_room": {
        "label": "Monitored cold room / cold chain (câmara fria)",
        "locomotion": "fixed", "manipulation": "climate_sensors_alerts",
        "max_speed_mps": 0.1, "near_people_mps": 0.05, "payload_kg": 1000,
        "standards": ["food cold-chain rules",
                      "refrigeration safety rules"],
        "risk": "medium", "protocols": ["mqtt", "opc_ua", "rest"],
        "sector": "agriculture",
        "examples": "sensor-monitored cold storage alerting on "
                    "temperature breaks; people decide any discard"},
    "construction_robot": {"label": "Construction robot",
        "locomotion": "wheels_or_tracks", "manipulation": "tool",
        "max_speed_mps": 1.5, "near_people_mps": 0.3, "payload_kg": 500,
        "standards": ["ISO 12100", "site safety rules"], "risk": "high",
        "protocols": ["ros2", "mqtt", "can"]},
    "mining_robot": {"label": "Mining / hazardous-area robot",
        "locomotion": "wheels_or_tracks", "manipulation": "tool_or_arm",
        "max_speed_mps": 2.0, "near_people_mps": 0.3, "payload_kg": 1000,
        "standards": ["ISO 12100", "mine safety rules"], "risk": "high",
        "protocols": ["ros2", "mqtt", "opc_ua"]},
    "inspection_drone": {"label": "Inspection drone", "locomotion": "flight",
        "manipulation": "camera_or_sensor", "max_speed_mps": 10.0,
        "near_people_mps": 2.0, "payload_kg": 5,
        "standards": ["aviation authority rules", "ISO 21384"],
        "risk": "high", "protocols": ["mavlink", "ros2", "mqtt"],
        "critical": True},
    "underwater_robot": {"label": "Underwater robot (ROV/AUV)",
        "locomotion": "swim", "manipulation": "arm_or_sensor",
        "max_speed_mps": 2.0, "near_people_mps": 0.5, "payload_kg": 50,
        "standards": ["maritime rules"], "risk": "high",
        "protocols": ["ros2", "mqtt", "proprietary_sdk"]},
    "space_robot": {"label": "Space / planetary rover", "locomotion": "wheels",
        "manipulation": "arm", "max_speed_mps": 0.1,
        "near_people_mps": 0.05, "payload_kg": 50,
        "standards": ["space agency rules"], "risk": "critical",
        "protocols": ["ros2", "proprietary_sdk"], "critical": True,
        "plan_only": True},
    "educational_robot": {"label": "Educational / toy robot",
        "locomotion": "wheels", "manipulation": "none_or_gripper",
        "max_speed_mps": 0.5, "near_people_mps": 0.3, "payload_kg": 1,
        "standards": ["ISO 13482", "toy safety rules"], "risk": "low",
        "protocols": ["mqtt", "rest", "bluetooth"]},
    "soft_robot": {"label": "Soft robot / soft gripper",
        "locomotion": "fixed_or_wheels", "manipulation": "soft_gripper",
        "max_speed_mps": 0.5, "near_people_mps": 0.25, "payload_kg": 5,
        "standards": ["ISO 10218-2:2025 by analogy"], "risk": "medium",
        "protocols": ["ros2", "rest"]},
    "swarm_robot": {"label": "Swarm robot (one unit of a fleet)",
        "locomotion": "wheels_or_flight", "manipulation": "none_or_gripper",
        "max_speed_mps": 1.5, "near_people_mps": 0.5, "payload_kg": 5,
        "standards": ["ISO 3691-4 by analogy"], "risk": "medium",
        "protocols": ["ros2", "mqtt"]},

    "mobile_manipulator": {"label": "Mobile manipulator (arm on mobile base)",
        "locomotion": "wheels", "manipulation": "arm",
        "max_speed_mps": 1.0, "near_people_mps": 0.25, "payload_kg": 25,
        "standards": ["ANSI/A3 R15.08 Type C", "ISO 10218-2:2025",
                      "ISO 3691-4 for the vehicle part"], "risk": "high",
        "protocols": ["ros2", "mqtt", "opc_ua", "vda5050"]},
    "autonomous_road_vehicle": {"label": "Autonomous road vehicle",
        "locomotion": "wheels", "manipulation": "none",
        "max_speed_mps": 8.0, "near_people_mps": 1.0, "payload_kg": 1000,
        "standards": ["ISO 26262", "UL 4600", "local traffic law"],
        "risk": "critical", "protocols": ["ros2", "mqtt", "can"],
        "critical": True, "plan_only": True},
    "cargo_drone": {"label": "Cargo / delivery drone", "locomotion": "flight",
        "manipulation": "cargo", "max_speed_mps": 15.0,
        "near_people_mps": 1.0, "payload_kg": 25,
        "standards": ["aviation authority rules", "ISO 21384"],
        "risk": "high", "protocols": ["mavlink", "ros2", "mqtt"],
        "critical": True},
    "agricultural_drone": {"label": "Agricultural spraying/mapping drone",
        "locomotion": "flight", "manipulation": "sprayer_or_sensor",
        "max_speed_mps": 10.0, "near_people_mps": 1.0, "payload_kg": 50,
        "standards": ["aviation authority rules", "pesticide rules"],
        "risk": "high", "protocols": ["mavlink", "ros2", "mqtt"],
        "critical": True, "sector": "agriculture"},
    "surface_vessel": {"label": "Autonomous surface vessel (USV)",
        "locomotion": "swim_surface", "manipulation": "none_or_crane",
        "max_speed_mps": 5.0, "near_people_mps": 0.5, "payload_kg": 1000,
        "standards": ["IMO MASS Code (developing)", "maritime rules"],
        "risk": "high", "protocols": ["ros2", "mqtt", "proprietary_sdk"],
        "critical": True},
    "crawler_inspection_robot": {
        "label": "Crawler / climbing / snake inspection robot",
        "locomotion": "crawl_climb", "manipulation": "camera_or_tool",
        "max_speed_mps": 0.5, "near_people_mps": 0.2, "payload_kg": 10,
        "standards": ["ISO 12100", "confined-space rules"],
        "risk": "medium", "protocols": ["ros2", "mqtt", "rest"]},
    "professional_cleaning_robot": {
        "label": "Professional cleaning robot", "locomotion": "wheels",
        "manipulation": "cleaning_tool", "max_speed_mps": 1.0,
        "near_people_mps": 0.3, "payload_kg": 50,
        "standards": ["ISO 13482", "ANSI/CAN/UL 3300"], "risk": "medium",
        "protocols": ["ros2", "mqtt", "rest"]},
    "security_patrol_robot": {"label": "Security patrol robot",
        "locomotion": "wheels_or_legs", "manipulation": "camera",
        "max_speed_mps": 1.5, "near_people_mps": 0.5, "payload_kg": 10,
        "standards": ["ISO 13482", "privacy law"], "risk": "medium",
        "protocols": ["ros2", "mqtt", "rest"]},
    "telepresence_robot": {"label": "Telepresence robot",
        "locomotion": "wheels", "manipulation": "screen",
        "max_speed_mps": 0.8, "near_people_mps": 0.3, "payload_kg": 5,
        "standards": ["ISO 13482", "ANSI/CAN/UL 3300"], "risk": "low",
        "protocols": ["ros2", "mqtt", "rest"]},
    "companion_robot": {"label": "Companion / social robot",
        "locomotion": "wheels_or_fixed", "manipulation": "none_or_arms",
        "max_speed_mps": 0.5, "near_people_mps": 0.3, "payload_kg": 2,
        "standards": ["ISO 13482", "ANSI/CAN/UL 3300"], "risk": "medium",
        "protocols": ["mqtt", "rest"]},
    "person_carrier": {"label": "Person carrier / autonomous wheelchair",
        "locomotion": "wheels", "manipulation": "seat",
        "max_speed_mps": 1.5, "near_people_mps": 0.5, "payload_kg": 150,
        "standards": ["ISO 7176", "ISO 13482"], "risk": "high",
        "protocols": ["ros2", "mqtt", "rest"], "critical": True},
    "laboratory_robot": {"label": "Laboratory / pharmacy / food robot",
        "locomotion": "fixed_or_rails", "manipulation": "arm",
        "max_speed_mps": 1.0, "near_people_mps": 0.25, "payload_kg": 10,
        "standards": ["ISO 10218-2:2025", "lab safety rules"],
        "risk": "medium", "protocols": ["ros2", "opc_ua", "rest"]},
    "industrial_exoskeleton": {"label": "Industrial exoskeleton",
        "locomotion": "worn", "manipulation": "assist",
        "max_speed_mps": 1.0, "near_people_mps": 0.5, "payload_kg": 30,
        "standards": ["ISO 13482", "workplace ergonomics rules"],
        "risk": "high", "protocols": ["ros2", "rest"], "critical": True},
    "prosthesis": {"label": "Active prosthesis", "locomotion": "worn",
        "manipulation": "limb", "max_speed_mps": 1.0,
        "near_people_mps": 0.5, "payload_kg": 10,
        "standards": ["IEC 80601", "medical device regulation"],
        "risk": "critical", "protocols": ["proprietary_sdk"],
        "critical": True, "plan_only": True},
    "asrs_shuttle_crane": {"label": "AS/RS shuttle, crane, goods-to-person",
        "locomotion": "rails", "manipulation": "lift",
        "max_speed_mps": 3.0, "near_people_mps": 0.3, "payload_kg": 1000,
        "standards": ["ISO 3691-4 by analogy", "warehouse machinery rules"],
        "risk": "high", "protocols": ["opc_ua", "mqtt", "profinet"]},
    "rail_terminal_vehicle": {
        "label": "Rail yard / port terminal vehicle",
        "locomotion": "rails_or_wheels", "manipulation": "tow_or_lift",
        "max_speed_mps": 3.0, "near_people_mps": 0.3, "payload_kg": 5000,
        "standards": ["rail/port safety rules"], "risk": "high",
        "protocols": ["opc_ua", "mqtt", "can"], "critical": True},
}

# --------------------------------------- professions with a robot working
# Parameter profiles for robot families that already work (or are in
# supervised pilots) across varied professions. Simulation/planning
# only, like the rest of this layer: a named supervisor confirms each
# workday, people nearby stop hazardous work, dangerous tasks are
# refused or plan-only, and critical professions need a named
# responsible professional. Flags: plan = plan/checklist only here,
# license = licence/authorization required, professional = named
# responsible professional required, present = supervisor physically
# present, people_stop = person nearby stops the task, consent =
# consent of the person/animal owner required, child_ok = children are
# the expected public (still supervised), critical = critical family.
# Tuple: (label, profession, locomotion, manipulation, max_mps,
# near_people_mps, payload_kg, risk, standards, tasks, flags)
_PROFESSION_ROBOTS = {
    # construction
    "bricklaying_robot": ("Bricklaying robot (pedreiro robô)", "construction", "rails_or_wheels", "brick_arm", 0.5, 0.2, 50, "high", "ISO 12100; site safety rules", "lay_bricks;spread_mortar", "present,people_stop"),
    "house_3d_printer": ("House 3D printer (impressora 3D de casa)", "construction", "gantry", "concrete_extruder", 0.3, 0.1, 500, "high", "ISO 12100; building codes; licensed engineer", "print_wall;print_structure", "present,people_stop,professional"),
    "demolition_robot": ("Demolition robot (demolição, só plano)", "construction", "tracks", "breaker_arm", 0.5, 0.2, 300, "critical", "ISO 12100; demolition plan by licensed engineer", "plan_demolition;inspect_structure", "plan,professional,present,people_stop,critical"),
    "rebar_worker_robot": ("Rebar tying/bending robot", "construction", "wheels", "tying_tool", 0.5, 0.2, 30, "high", "ISO 12100; site safety rules", "tie_rebar;bend_rebar", "present,people_stop"),
    # cleaning / city
    "window_cleaning_robot": ("Window/facade cleaning robot (vidro de prédio)", "cleaning", "climb_or_suspended", "cleaning_tool", 0.3, 0.1, 20, "high", "work-at-height rules; ISO 12100", "clean_windows;clean_facade", "present,people_stop,professional,outdoor"),
    "sewer_inspection_robot": ("Sewer inspection robot (esgoto)", "cleaning", "crawl", "camera", 0.5, 0.2, 10, "medium", "confined-space rules", "inspect_sewer;map_blockage", "present,professional"),
    "beach_cleaning_robot": ("Beach cleaning robot", "cleaning", "wheels", "sifter", 0.8, 0.3, 100, "medium", "ISO 13482 by analogy; environmental rules", "sift_sand;collect_litter", "people_stop,outdoor"),
    # kitchen / restaurant
    "chef_robot": ("Chef robot (cozinha)", "kitchen", "fixed_or_wheels", "cooking_arms", 0.5, 0.2, 15, "high", "food hygiene rules; ISO 10218-2 by analogy", "cook;plate_dish;stir_pan", "present,people_stop"),
    "waiter_robot": ("Waiter robot (garçom)", "kitchen", "wheels", "tray", 1.0, 0.3, 20, "medium", "ISO 13482; ANSI/CAN/UL 3300", "serve_table;carry_dishes;guide_guest", ""),
    "barista_robot": ("Barista robot", "kitchen", "fixed", "coffee_arm", 0.3, 0.15, 10, "medium", "food hygiene rules; hot-liquid safety", "make_coffee;steam_milk", "people_stop"),
    "dishwashing_robot": ("Dishwashing robot", "kitchen", "fixed", "dish_arm", 0.3, 0.15, 20, "medium", "food hygiene rules", "wash_dishes;sort_cutlery", "people_stop"),
    # retail
    "shelf_stocking_robot": ("Shelf stocking robot (estoquista)", "retail", "wheels", "arm", 0.8, 0.3, 30, "medium", "ISO 13482; ISO 3691-4 by analogy", "stock_shelf;face_products", ""),
    "inventory_scanning_robot": ("Inventory scanning robot (inventário)", "retail", "wheels", "scanner", 1.0, 0.3, 5, "low", "ISO 13482; privacy law", "scan_inventory;check_prices", ""),
    "assisted_checkout_robot": ("Assisted checkout robot (caixa assistido)", "retail", "fixed", "scanner_screen", 0.2, 0.1, 15, "low", "consumer law; payment rules", "assist_checkout;weigh_produce", "consent"),
    # logistics
    "order_picking_robot": ("Order picking robot (separador)", "logistics", "wheels", "picking_arm", 1.2, 0.3, 25, "medium", "ISO 3691-4; ANSI/A3 R15.08", "pick_order;sort_parcels", "people_stop"),
    "palletizing_robot": ("Palletizing robot", "logistics", "fixed", "pallet_arm", 1.0, 0.25, 200, "high", "ISO 10218-2:2025", "palletize;wrap_pallet", "people_stop"),
    "warehouse_tugger_robot": ("Warehouse tugger robot", "logistics", "wheels", "tow", 1.5, 0.3, 1000, "high", "ISO 3691-4", "tow_carts;move_pallets", "people_stop"),
    # health (surgical/rehab/prosthesis/hospital already in catalog)
    "pharmacy_dispensing_robot": ("Pharmacy dispensing robot (farmácia separadora)", "health", "fixed_or_rails", "medicine_picker", 0.5, 0.2, 10, "high", "pharmacy rules; pharmacist responsible", "separate_medicine;check_expiry", "professional"),
    "uv_disinfection_robot": ("UV disinfection robot (desinfecção UV)", "health", "wheels", "uv_lamps", 0.8, 0.2, 30, "high", "UV exposure safety; hospital rules", "disinfect_room;disinfect_ward", "present,people_stop,professional"),
    "patient_transfer_robot": ("Patient transfer/lifting robot", "health", "wheels", "lifting_assist", 0.5, 0.2, 150, "critical", "IEC 80601 by analogy; care rules", "transfer_patient;support_standing", "present,consent,professional,critical"),
    # education / office
    "tutor_robot": ("Tutor robot (professor assistente)", "education", "wheels_or_fixed", "screen_arms", 0.5, 0.3, 3, "medium", "child safety; privacy law; ISO 13482", "tutor_lesson;read_story;quiz", "consent,child_ok"),
    "librarian_robot": ("Librarian robot (bibliotecário)", "education", "wheels", "book_arm", 0.8, 0.3, 20, "low", "ISO 13482", "shelve_books;fetch_book;scan_shelves", ""),
    "archivist_robot": ("Archivist robot (arquivista)", "office", "rails_or_wheels", "document_arm", 0.8, 0.3, 15, "low", "privacy law; records rules", "archive_documents;retrieve_file;scan_documents", ""),
    "receptionist_robot": ("Receptionist robot (recepcionista)", "office", "wheels_or_fixed", "screen", 0.8, 0.3, 3, "low", "ISO 13482; privacy law", "greet_visitor;check_in;guide_visitor", "consent"),
    "mail_sorting_robot": ("Mail sorting robot", "office", "fixed", "sorter", 0.8, 0.25, 30, "medium", "ISO 10218-2 by analogy; privacy law", "sort_mail;sort_parcels", "people_stop"),
    # industry
    "welding_robot": ("Welding robot (soldador)", "industry", "fixed_or_rails", "welding_torch", 1.0, 0.2, 100, "high", "ISO 10218-2:2025; welding fume rules", "weld;inspect_weld", "present,people_stop"),
    "painting_robot": ("Painting robot (pintor industrial)", "industry", "fixed_or_rails", "spray_gun", 1.0, 0.2, 50, "high", "ISO 10218-2:2025; solvent safety", "paint_part;paint_car_body", "present,people_stop"),
    "quality_inspection_robot": ("Quality inspection robot (inspetor de qualidade)", "industry", "fixed_or_wheels", "camera_sensors", 1.0, 0.25, 10, "medium", "ISO 10218-2 by analogy", "inspect_quality;measure_part", ""),
    "machine_tending_robot": ("Machine tending robot", "industry", "fixed", "arm", 1.5, 0.25, 50, "high", "ISO 10218-2:2025", "load_machine;unload_machine", "people_stop"),
    "electronics_assembly_robot": ("Electronics assembly robot", "industry", "fixed", "precision_arm", 1.0, 0.2, 5, "medium", "ISO 10218-2:2025; ESD rules", "assemble_board;place_components", "people_stop"),
    "semiconductor_wafer_robot": ("Semiconductor wafer robot", "industry", "fixed_or_rails", "wafer_arm", 0.8, 0.2, 10, "high", "cleanroom rules; ISO 10218-2 by analogy", "move_wafer;inspect_wafer", "present,people_stop"),
    "textile_sewing_robot": ("Textile sewing robot", "industry", "fixed", "sewing_arm", 0.5, 0.15, 10, "medium", "machine guarding rules", "sew_garment;cut_fabric", "people_stop"),
    "food_processing_robot": ("Food processing robot", "industry", "fixed", "food_arm_blade", 0.8, 0.2, 50, "high", "food hygiene rules; machine guarding", "process_food;portion_food", "present,people_stop"),
    "bakery_robot": ("Bakery robot (padaria)", "kitchen", "fixed_or_wheels", "dough_oven_arms", 0.5, 0.2, 30, "high", "food hygiene rules; hot-surface safety", "knead_dough;bake;decorate_cake", "present,people_stop"),
    "pharmaceutical_packaging_robot": ("Pharmaceutical packaging robot", "industry", "fixed", "packer_arm", 0.8, 0.2, 20, "high", "GMP rules; pharmacist responsible", "pack_medicine;label_boxes", "professional,people_stop"),
    "chemical_plant_inspection_robot": ("Chemical plant inspection robot", "industry", "wheels_or_legs", "sensors", 1.0, 0.3, 15, "critical", "ATEX/explosive-atmosphere rules; plant safety", "inspect_plant;detect_leak", "present,professional,critical"),
    # energy / water
    "solar_panel_robot": ("Solar panel cleaning/inspection robot", "energy", "rails_or_wheels", "brush_camera", 0.8, 0.3, 30, "medium", "electrical safety rules", "clean_panels;inspect_panels", "outdoor"),
    "wind_turbine_inspection_robot": ("Wind turbine inspection robot", "energy", "climb_or_flight", "camera", 1.0, 0.3, 10, "high", "work-at-height rules; aviation rules for drones", "inspect_blades;inspect_tower", "present,professional,license"),
    "powerline_inspection_drone": ("Powerline inspection drone (linha de transmissão)", "energy", "flight", "camera_sensors", 10.0, 1.0, 5, "high", "aviation authority rules; electrical safety", "inspect_powerline;inspect_tower", "present,professional,license"),
    "substation_inspection_robot": ("Substation inspection robot", "energy", "wheels_or_legs", "sensors", 1.0, 0.3, 15, "critical", "electrical safety rules", "inspect_substation;read_gauges", "present,professional,critical"),
    "pipe_inspection_robot": ("Pipe inspection robot (tubulação)", "water", "crawl", "camera", 0.5, 0.2, 10, "medium", "confined-space rules", "inspect_pipe;map_leak", "present"),
    "water_treatment_inspection_robot": ("Water treatment inspection robot", "water", "wheels", "sensors", 0.8, 0.3, 15, "high", "water quality rules; chemical safety", "inspect_tanks;sample_water", "present,professional"),
    "dam_inspection_robot": ("Dam inspection robot (barragem)", "water", "flight_or_crawl", "camera_sensors", 2.0, 0.5, 10, "high", "dam safety rules; aviation rules for drones", "inspect_dam;inspect_spillway", "present,professional,license"),
    # mining / port / airport
    "autonomous_mining_haul_truck": ("Autonomous mining haul truck (mineração, só plano)", "mining", "wheels", "dump_bed", 3.0, 0.3, 5000, "critical", "mine safety rules; ISO 17757 by analogy", "plan_haul_route;inspect_haul_road", "plan,present,people_stop,professional,critical"),
    "tunnel_inspection_robot": ("Tunnel inspection robot", "mining", "wheels_or_legs", "camera_sensors", 1.0, 0.3, 15, "high", "confined-space rules; mine safety", "inspect_tunnel;measure_air", "present,professional"),
    "port_crane_robot": ("Port crane robot (guindaste de porto)", "port", "rails", "container_spreader", 2.0, 0.3, 5000, "critical", "port safety rules; ISO 12100", "load_container;unload_container", "present,people_stop,professional,critical"),
    "ship_hull_cleaning_robot": ("Ship hull cleaning robot (casco de navio)", "port", "climb_swim", "cleaning_tool", 0.5, 0.2, 30, "high", "maritime rules; environmental rules", "clean_hull;inspect_hull", "present,professional,outdoor"),
    "container_terminal_vehicle": ("Container terminal vehicle", "port", "wheels", "container_lift", 3.0, 0.3, 5000, "critical", "port safety rules", "move_container;stack_container", "people_stop,professional,critical"),
    "baggage_handling_robot": ("Airport baggage robot (bagagem)", "airport", "wheels", "baggage_arm", 1.5, 0.3, 100, "high", "airport security rules", "sort_baggage;load_baggage", "people_stop,professional"),
    "runway_inspection_robot": ("Runway inspection robot (pista)", "airport", "wheels", "sensors", 3.0, 0.5, 20, "critical", "aviation authority rules", "inspect_runway;clear_debris", "present,professional,license,critical,outdoor"),
    "aircraft_tug_robot": ("Aircraft tug robot (só plano)", "airport", "wheels", "tow_bar", 1.5, 0.3, 5000, "critical", "aviation authority rules", "plan_tow;inspect_tow_route", "plan,present,people_stop,professional,license,critical"),
    # hotel / beauty / care of people and animals
    "hotel_concierge_robot": ("Hotel concierge robot", "hotel", "wheels", "screen", 0.8, 0.3, 5, "low", "ISO 13482; privacy law", "greet_guest;give_directions", "consent"),
    "hotel_housekeeping_robot": ("Hotel housekeeping robot (camareira assistente)", "hotel", "wheels", "cleaning_arm", 0.8, 0.3, 20, "medium", "ISO 13482; privacy law", "clean_room;deliver_towels", "consent"),
    "luggage_porter_robot": ("Luggage porter robot", "hotel", "wheels", "cargo", 1.0, 0.3, 80, "medium", "ISO 13482", "carry_luggage;deliver_to_room", "consent"),
    "hairdressing_assistant_robot": ("Hairdressing assistant robot (cabeleireiro, só plano)", "beauty", "fixed", "scissor_arm", 0.2, 0.05, 3, "critical", "consumer safety; licensed hairdresser responsible", "plan_haircut;hold_tools;wash_hair_plan", "plan,present,consent,professional,critical"),
    "pet_grooming_assistant_robot": ("Pet grooming assistant robot (banho/tosa assistido)", "pet", "fixed_or_wheels", "brush_wash_arms", 0.3, 0.15, 10, "medium", "animal welfare rules", "bathe_pet;brush_pet;dry_pet", "present,consent"),
    "pet_care_robot": ("Pet care robot", "pet", "wheels", "feeder_camera", 0.5, 0.3, 5, "low", "animal welfare rules; privacy law", "feed_pet;play_with_pet;check_pet", "consent"),
    "funeral_admin_assistant_robot": ("Funeral admin assistant robot (administrativo)", "funeral", "fixed", "screen_printer", 0.2, 0.1, 5, "low", "privacy law; dignity rules", "organize_documents;print_program;schedule_room", "consent"),
    # security / fire / rescue (never armed, never force)
    "firefighting_support_robot": ("Firefighting support robot (bombeiro, apoio/plano)", "rescue", "tracks_or_flight", "water_camera", 1.5, 0.3, 200, "critical", "fire service rules; incident commander responsible", "plan_fire_support;map_hotspots;carry_hose", "plan,present,professional,critical"),
    "search_and_rescue_robot": ("Search and rescue robot", "rescue", "legs_or_tracks", "camera_sensors", 1.5, 0.3, 30, "high", "rescue service rules; privacy law", "search_rubble;deliver_supplies;map_area", "present,professional,outdoor"),
    # San 2026-12-29: nuclear / bomb-disposal support / hostage
    # rescue support -- simulation/plan/checklist/alert ONLY, named
    # licensed professional in command. Never reactor/valve/nuclear
    # material, never build/arm/detonate or disarm alone, never
    # negotiate alone, locate without legal basis, or decide force.
    "nuclear_plant_inspection_robot": ("Nuclear plant inspection robot/humanoid (usina nuclear, só plano)", "energy", "legs_or_tracks", "camera_sensors", 0.5, 0.1, 20, "critical", "nuclear regulator rules; plant licensed operator responsible", "plan_nuclear_inspection;plan_radiation_survey;plan_sensor_reading_checklist", "plan,present,people_stop,professional,license,critical"),
    "bomb_disposal_support_robot": ("Bomb-disposal support robot (antibombas, apoio/plano)", "rescue", "tracks", "camera_remote_arm_plan", 0.5, 0.1, 30, "critical", "bomb squad / EOD unit rules; named EOD professional responsible", "plan_disposal_support_inspection;plan_remote_camera_checklist;plan_evacuation_alert", "plan,present,people_stop,professional,license,critical"),
    "hostage_rescue_support_robot": ("Hostage rescue/negotiation support robot (resgate em sequestro, apoio/plano)", "rescue", "legs_or_wheels", "camera_speaker_plan", 0.5, 0.1, 10, "critical", "law-enforcement hostage negotiator responsible; privacy/legal-basis rules", "plan_hostage_rescue_support;plan_negotiation_support_checklist;plan_medical_alert", "plan,present,people_stop,professional,license,critical"),
    "lifeguard_assist_robot": ("Lifeguard assist robot (salva-vidas assistente)", "rescue", "swim_surface", "rescue_float", 2.0, 0.5, 100, "high", "water safety rules", "patrol_water;deliver_float", "present,professional,outdoor"),
    # fishing / forest
    "aquaculture_feeding_robot": ("Aquaculture feeding robot (aquicultura)", "fishing", "rails_or_boat", "feed_dispenser", 0.8, 0.3, 200, "medium", "animal welfare; environmental rules", "feed_fish;check_water", ""),
    "fish_sorting_robot": ("Fish sorting robot", "fishing", "fixed", "vision_sorter", 0.5, 0.2, 100, "medium", "food hygiene rules", "sort_fish;grade_fish", "people_stop"),
    "net_cleaning_robot": ("Fishing net cleaning robot", "fishing", "swim", "cleaning_tool", 0.5, 0.2, 30, "medium", "maritime; environmental rules", "clean_nets;inspect_nets", "present"),
    "tree_planting_robot": ("Tree planting robot (plantio de árvores)", "forest", "wheels_or_tracks", "planter_arm", 1.0, 0.3, 200, "medium", "ISO 18497 by analogy; environmental rules", "plant_trees;water_seedlings", "people_stop,outdoor"),
    "forest_monitoring_drone": ("Forest monitoring drone", "forest", "flight", "camera_sensors", 10.0, 1.0, 5, "high", "aviation authority rules; privacy law", "monitor_forest;detect_fire_smoke", "present,license,outdoor"),
    "logging_assist_robot": ("Logging assist robot (só plano)", "forest", "tracks", "saw_crane", 1.0, 0.2, 1000, "critical", "forestry safety rules; licensed operator", "plan_logging;inspect_trees", "plan,present,people_stop,professional,critical"),
    # laboratory
    "pipetting_robot": ("Pipetting robot (pipetagem)", "laboratory", "fixed", "pipette_arm", 0.3, 0.1, 5, "medium", "lab safety rules; ISO 10218-2 by analogy", "pipette_samples;prepare_plates", "people_stop"),
    "sample_analysis_robot": ("Sample analysis robot", "laboratory", "fixed_or_rails", "analyzer_arm", 0.5, 0.2, 10, "high", "lab safety rules; biosafety rules", "analyze_samples;move_samples", "present,people_stop,professional"),
    # museum / sport / media
    "museum_guide_robot": ("Museum guide robot (guia)", "museum", "wheels", "screen", 0.8, 0.3, 5, "low", "ISO 13482; privacy law", "guide_tour;explain_exhibit", "consent,child_ok"),
    "referee_assist_robot": ("Referee assist robot (árbitro assistido)", "sport", "fixed_or_flight", "cameras", 1.0, 0.3, 5, "low", "sport federation rules; human referee decides", "track_ball;assist_line_call;record_play", "professional"),
    "ball_retrieval_robot": ("Ball retrieval robot (gandula)", "sport", "wheels", "ball_collector", 1.5, 0.5, 10, "low", "ISO 13482 by analogy", "retrieve_balls;collect_balls", "child_ok"),
    "sports_line_marking_robot": ("Sports line marking robot", "sport", "wheels", "paint_marker", 1.0, 0.3, 20, "low", "chemical safety for paint", "mark_lines;mark_field", "people_stop"),
    "camera_operator_robot": ("Camera operator robot (câmera robô)", "media", "rails_or_wheels", "camera_arm", 1.5, 0.3, 30, "medium", "studio safety rules; privacy law", "film_scene;track_subject", "consent"),
    # city / transport / other work
    "recycling_sorting_robot": ("Recycling sorting robot (reciclagem)", "city", "fixed", "vision_sorter_arm", 1.0, 0.2, 50, "high", "machine guarding; waste rules", "sort_recycling;separate_glass", "people_stop"),
    "waste_collection_robot": ("Waste collection robot (coleta)", "city", "wheels", "bin_arm", 1.5, 0.3, 500, "high", "traffic law; ISO 3691-4 by analogy", "collect_bins;empty_bins", "present,people_stop,outdoor"),
    "road_repair_robot": ("Road repair robot", "city", "wheels", "repair_tool", 1.0, 0.3, 300, "high", "traffic law; site safety rules", "fill_pothole;seal_cracks", "present,people_stop,professional,outdoor"),
    "snow_removal_robot": ("Snow removal robot", "city", "wheels_or_tracks", "plow_blower", 1.5, 0.3, 200, "high", "traffic law; machine guarding", "clear_snow;spread_salt", "people_stop,outdoor"),
    "bridge_inspection_robot": ("Bridge inspection robot", "city", "climb_or_flight", "camera_sensors", 1.0, 0.3, 15, "high", "infrastructure safety; aviation rules for drones", "inspect_bridge;inspect_cables", "present,professional,license"),
    "railway_inspection_robot": ("Railway inspection robot", "transport", "rails", "sensors", 3.0, 0.3, 100, "critical", "rail safety rules", "inspect_track;inspect_signals", "present,people_stop,professional,license,critical"),
    "parking_valet_robot": ("Parking valet robot (só plano)", "transport", "wheels", "car_lift", 1.5, 0.3, 2000, "critical", "traffic law; vehicle safety", "plan_parking;inspect_garage", "plan,present,people_stop,professional,critical"),
    "laundry_robot": ("Laundry robot (lavanderia)", "services", "wheels_or_fixed", "folding_arms", 0.5, 0.25, 15, "low", "ISO 13482; privacy law", "wash_clothes;fold_clothes;sort_laundry", "consent"),
    "offshore_inspection_robot": ("Offshore inspection robot", "energy", "legs_or_flight", "camera_sensors", 1.5, 0.3, 20, "critical", "offshore safety rules; ATEX by analogy", "inspect_platform;detect_gas_leak", "present,professional,critical"),
    "nuclear_decommissioning_robot": ("Nuclear decommissioning robot (só plano)", "energy", "tracks", "remote_arm", 0.5, 0.1, 100, "critical", "nuclear regulator rules", "plan_decommissioning;survey_radiation_plan", "plan,present,people_stop,professional,license,critical"),
    # e-commerce delivery (Amazon/Mercado Livre style, generic)
    "ecommerce_delivery_robot": ("E-commerce delivery robot (calçada, prédio, condomínio)", "ecommerce_delivery", "wheels", "locked_cargo_box", 1.5, 0.4, 40, "medium", "sidewalk/building rules; privacy law; consumer law", "deliver_ecommerce_parcel;deliver_to_building;deliver_to_condo_gate", "people_stop,outdoor"),
    "smart_parcel_locker": ("Smart parcel locker (armário inteligente de retirada)", "ecommerce_delivery", "fixed", "locked_compartments", 0.2, 0.1, 200, "low", "consumer law; privacy law; accessibility rules", "deposit_in_locker;release_pickup;receive_return_locker", "consent"),
    "distribution_center_packer_robot": ("Distribution center sorter/packer robot (separador/embalador de CD)", "ecommerce_delivery", "fixed_or_wheels", "sorter_packer_arms", 1.2, 0.25, 50, "high", "ISO 10218-2 by analogy; warehouse safety rules", "sort_distribution;pack_order;label_order", "people_stop"),
    "returns_processing_robot": ("Returns processing robot (devolução)", "ecommerce_delivery", "fixed_or_wheels", "inspection_arm", 0.8, 0.25, 30, "medium", "consumer law; privacy law", "receive_return;inspect_return;restock_return", ""),
    # sanitation workers (garis) and postal workers (correios)
    "street_sweeper_robot": ("Street/sidewalk sweeper robot (gari varredor)", "sanitation", "wheels", "brushes_vacuum", 1.2, 0.3, 200, "medium", "traffic law; ISO 3691-4 by analogy; municipal sanitation rules", "sweep_street;sweep_sidewalk;empty_litter_bins", "people_stop,outdoor"),
    "curbside_recycling_collector_robot": ("Curbside recycling collector robot (coleta seletiva)", "sanitation", "wheels", "sorting_arm", 1.2, 0.3, 300, "high", "traffic law; waste rules; sharps safety", "collect_recycling;separate_recycling", "present,people_stop,outdoor"),
    "garbage_collector_humanoid": ("Garbage collector humanoid assistant (lixeiro assistido)", "sanitation", "biped", "two_arms_hands", 1.0, 0.3, 25, "high", "ISO/CD 25785-1 (draft); traffic law; NR-38 (BR) by analogy", "carry_bags;load_bins;assist_crew", "present,people_stop,outdoor"),
    "mail_carrier_robot": ("Mail carrier robot (carteiro robô)", "postal", "wheels", "mail_compartments", 1.2, 0.4, 40, "medium", "sidewalk rules; postal secrecy law; privacy law", "deliver_letters;deliver_parcels;collect_mailbox", "outdoor"),
    "rural_mail_carrier_robot": ("Rural mail carrier robot (carteiro rural)", "postal", "wheels", "mail_compartments", 2.0, 0.4, 60, "medium", "traffic law; postal secrecy law; privacy law", "deliver_rural_mail;deliver_rural_parcels", "outdoor"),
    "post_office_counter_robot": ("Post office counter robot (atendimento correios)", "postal", "fixed", "screen_scale", 0.2, 0.1, 30, "low", "postal secrecy law; consumer law; privacy law", "weigh_parcel;print_label;track_parcel", "consent"),
    # delivery drones (food, goods, pharmacy, documents, rural, building)
    # Real services already fly in some places under local aviation
    # regulation; here every flight stays simulation/plan-only.
    "food_delivery_drone": ("Food delivery drone (entrega de comida, iFood-like)", "drone_delivery", "flight", "insulated_cargo_box", 15.0, 1.0, 5, "high", "aviation authority rules; food hygiene rules; privacy law", "deliver_food;deliver_groceries", "plan,license,professional,present,outdoor"),
    "pharmacy_delivery_drone": ("Pharmacy delivery drone (remédio com confirmação)", "drone_delivery", "flight", "sealed_medical_box", 15.0, 1.0, 5, "critical", "aviation authority rules; pharmacy/health regulation; privacy law", "deliver_medicine;deliver_medical_supplies", "plan,license,professional,present,outdoor,critical"),
    "document_courier_drone": ("Document courier drone (documento urgente)", "drone_delivery", "flight", "sealed_document_pouch", 15.0, 1.0, 2, "high", "aviation authority rules; privacy law; postal secrecy by analogy", "deliver_document;deliver_small_parcel", "plan,license,professional,present,outdoor"),
    "rural_delivery_drone": ("Rural/remote delivery drone (entrega rural/remota)", "drone_delivery", "flight", "cargo_box", 18.0, 1.0, 10, "high", "aviation authority rules; privacy law", "deliver_rural_goods;deliver_rural_medicine", "plan,license,professional,present,outdoor"),
    "building_delivery_drone": ("Building delivery drone (prédio, janela/varanda autorizada)", "drone_delivery", "flight", "cargo_box", 10.0, 0.5, 5, "critical", "aviation authority rules; building/condominium rules; privacy law", "deliver_to_building_point;deliver_to_balcony_point", "plan,license,professional,present,outdoor,consent,critical"),
    "drone_delivery_station": ("Drone landing/pickup station (ponto de pouso/retirada)", "drone_delivery", "fixed", "landing_pad_locked_box", 0.2, 0.1, 50, "medium", "aviation authority rules; building rules; privacy law", "receive_drone_delivery;release_drone_pickup", "present,consent"),
    # missing professions increment 22 (owner request 2026-12-31)
    "electrician_assistant_robot": ("Electrician assistant robot (eletricista, só plano)", "trades", "wheels", "tool_carrier_camera", 0.8, 0.2, 15, "critical", "electrical safety rules; licensed electrician", "plan_electrical_work;carry_tools;inspect_panel_plan", "plan,present,people_stop,professional,license,consent,critical"),
    "plumber_assistant_robot": ("Plumber assistant robot (encanador)", "trades", "wheels", "tool_carrier_camera", 0.8, 0.2, 15, "high", "plumbing rules; water safety", "inspect_leak_plan;carry_tools;plan_pipe_work", "present,people_stop,professional,consent"),
    "carpenter_assistant_robot": ("Carpenter assistant robot (carpinteiro/marceneiro)", "trades", "wheels", "sanding_arm", 0.8, 0.2, 20, "high", "machine guarding; wood dust rules", "plan_wood_cut;sand_wood;assemble_furniture_plan", "present,people_stop,professional"),
    "auto_mechanic_assistant_robot": ("Auto mechanic assistant robot (mecânico de carros)", "trades", "wheels", "tool_carrier_camera", 0.8, 0.2, 20, "high", "workshop safety; vehicle rules", "inspect_vehicle_plan;carry_parts;plan_service_checklist", "present,people_stop,professional,consent"),
    "hvac_technician_assistant_robot": ("HVAC technician assistant robot (ar-condicionado, só plano)", "trades", "wheels", "tool_carrier_camera", 0.8, 0.2, 15, "critical", "refrigerant rules; electrical safety", "plan_hvac_service;inspect_filter_plan;carry_tools", "plan,present,people_stop,professional,license,consent,critical"),
    "locksmith_admin_assistant_robot": ("Locksmith admin assistant robot (chaveiro, só plano)", "trades", "fixed", "screen_printer", 0.2, 0.1, 5, "critical", "property authorization law; privacy law", "plan_lock_service;verify_authorization_checklist;print_service_label", "plan,present,professional,consent,critical"),
    "building_painter_assistant_robot": ("Building painter assistant robot (pintor predial)", "trades", "wheels", "paint_roller_arm", 0.8, 0.2, 15, "high", "height safety; paint chemical rules", "prepare_surface_plan;paint_wall_plan;mask_edges_plan", "present,people_stop,professional,consent"),
    "gardener_landscaper_robot": ("Gardener / landscaper robot (jardineiro)", "trades", "wheels", "garden_tools", 1.0, 0.3, 20, "medium", "garden safety; pesticide rules", "water_plants;collect_leaves;plan_pruning", "people_stop,outdoor,consent"),
    "bicycle_mechanic_assistant_robot": ("Bicycle mechanic assistant robot (mecânico de bicicletas)", "trades", "fixed", "tool_stand", 0.2, 0.1, 10, "medium", "workshop safety; brake safety", "inspect_bicycle_plan;inflate_tire_plan;plan_brake_check", "present,professional,consent"),
    "appliance_repair_assistant_robot": ("Appliance repair assistant robot (eletrodomésticos, só plano)", "trades", "wheels", "tool_carrier_camera", 0.8, 0.2, 15, "high", "electrical safety; appliance manuals", "plan_appliance_repair;inspect_appliance_plan;carry_parts", "plan,present,people_stop,professional,consent"),
    "veterinary_assistant_robot": ("Veterinary assistant robot (assistente veterinário, só plano)", "health", "wheels", "supply_carrier", 0.8, 0.2, 15, "critical", "veterinary regulation; animal welfare", "plan_exam_support;carry_supplies;clean_exam_room_plan", "plan,present,professional,consent,critical"),
    "dental_assistant_robot": ("Dental assistant robot (assistente odontológico, só plano)", "health", "wheels", "supply_carrier", 0.8, 0.2, 10, "critical", "dental regulation; sterilization rules", "plan_chair_setup;plan_instrument_sterilization;carry_supplies", "plan,present,professional,consent,critical"),
    # missing professions increment 23 (owner request 2026-12-31)
    "accountant_admin_assistant_robot": ("Accountant admin assistant robot (contador, só plano)", "office", "fixed", "screen_printer", 0.2, 0.1, 5, "high", "accounting regulation; tax law; privacy law", "plan_document_checklist;plan_reconciliation_draft;plan_deadline_calendar", "plan,present,professional,consent"),
    "lawyer_admin_assistant_robot": ("Lawyer admin assistant robot (advogado, só plano)", "office", "fixed", "screen_printer", 0.2, 0.1, 5, "critical", "legal profession rules; confidentiality", "plan_case_file_checklist;plan_deadline_calendar;plan_document_index", "plan,present,professional,license,consent,critical"),
    "social_worker_admin_assistant_robot": ("Social worker admin assistant robot (assistente social, só plano)", "care", "wheels", "supply_carrier", 0.8, 0.2, 10, "critical", "social work regulation; privacy law", "plan_visit_checklist;plan_referral_draft;carry_supplies", "plan,present,professional,consent,critical"),
    "psychologist_admin_assistant_robot": ("Psychologist admin assistant robot (psicólogo, só plano)", "health", "fixed", "screen", 0.2, 0.1, 5, "critical", "psychology regulation; confidentiality", "plan_appointment_checklist;plan_room_setup;plan_record_index", "plan,present,professional,license,consent,critical"),
    "optician_assistant_robot": ("Optician assistant robot (óptico, só plano)", "health", "fixed", "precision_tray", 0.2, 0.1, 5, "high", "optical regulation; consumer law", "plan_frame_fitting_checklist;plan_lens_order_draft;clean_display_plan", "plan,present,professional,consent"),
    "nursing_support_assistant_robot": ("Nursing support assistant robot (enfermagem, só plano)", "health", "wheels", "supply_carrier", 0.8, 0.2, 15, "critical", "nursing regulation; infection control", "plan_supply_round;carry_supplies;plan_room_turnover", "plan,present,professional,consent,critical"),
    "paramedic_support_assistant_robot": ("Paramedic support assistant robot (paramédico, só plano)", "rescue", "wheels", "supply_carrier", 0.8, 0.2, 20, "critical", "emergency medical regulation; road safety", "plan_equipment_checklist;carry_supplies;plan_route_draft", "plan,present,professional,license,consent,critical"),
    "pilot_support_assistant_robot": ("Pilot support assistant robot (piloto, só plano)", "transport", "fixed", "screen", 0.2, 0.1, 5, "critical", "aviation regulation; licensed pilot", "plan_preflight_checklist;plan_weather_briefing_index;plan_logbook_draft", "plan,present,professional,license,critical"),
    "ship_captain_support_assistant_robot": ("Ship captain / harbor pilot support assistant robot (capitão/piloto de navio, só plano)", "transport", "fixed", "screen", 0.2, 0.1, 5, "critical", "maritime regulation; licensed captain", "plan_departure_checklist;plan_cargo_manifest_draft;plan_weather_briefing_index;plan_harbor_pilot_briefing;shadow_navigation_plan", "plan,present,professional,license,critical"),
    "train_driver_support_assistant_robot": ("Train driver support assistant robot (maquinista, só plano)", "transport", "fixed", "screen", 0.2, 0.1, 5, "critical", "railway regulation; licensed driver", "plan_departure_checklist;plan_signal_briefing_index;plan_logbook_draft", "plan,present,professional,license,critical"),
    "journalist_assistant_robot": ("Journalist assistant robot (jornalista)", "media", "wheels", "camera_microphone", 0.8, 0.2, 10, "medium", "press ethics; privacy law; copyright", "plan_interview_checklist;carry_equipment;plan_fact_check_draft", "present,consent"),
    "musician_assistant_robot": ("Musician assistant robot (músico)", "media", "wheels", "instrument_carrier", 0.8, 0.2, 15, "medium", "venue rules; copyright", "carry_instruments;plan_stage_setup;plan_rehearsal_schedule", "present,people_stop,consent"),
    "sports_coach_assistant_robot": ("Sports coach assistant robot (treinador)", "sport", "wheels", "equipment_carrier", 1.0, 0.3, 20, "high", "sport safety; child safeguarding", "carry_equipment;plan_training_session;plan_warmup_checklist", "present,people_stop,professional,consent"),
    "tailor_assistant_robot": ("Tailor assistant robot (alfaiate)", "trades", "fixed", "sewing_table", 0.2, 0.1, 10, "medium", "workshop safety; consumer law", "plan_measurement_checklist;plan_fabric_cut;plan_fitting_schedule", "present,people_stop,consent"),
    "shoemaker_assistant_robot": ("Shoemaker assistant robot (sapateiro)", "trades", "fixed", "workbench", 0.2, 0.1, 10, "medium", "workshop safety; chemical rules", "plan_shoe_repair;inspect_shoe_plan;plan_material_list", "present,people_stop,consent"),
    "watchmaker_assistant_robot": ("Watchmaker assistant robot (relojoeiro)", "trades", "fixed", "precision_tray", 0.2, 0.1, 5, "medium", "consumer law; precision handling", "plan_watch_inspection;plan_parts_list;clean_workbench_plan", "present,consent"),
    "it_datacenter_technician_assistant_robot": ("IT / data center technician assistant robot (TI/data center, só plano)", "office", "wheels", "tool_carrier_camera", 0.8, 0.2, 15, "high", "data protection; electrical safety; change control", "plan_rack_inspection;plan_cable_labeling;carry_parts", "plan,present,people_stop,professional,consent"),
    "elevator_technician_assistant_robot": ("Elevator technician assistant robot (elevador, só plano)", "trades", "wheels", "tool_carrier_camera", 0.8, 0.2, 15, "critical", "elevator regulation; licensed technician", "plan_inspection_checklist;carry_tools;plan_maintenance_log", "plan,present,people_stop,professional,license,consent,critical"),
    # queued professions increment 24 (owner request 2026-12-31; duplicate-checked)
    "physician_admin_assistant_robot": ("Physician admin assistant robot (médico, só plano)", "health", "fixed", "screen_printer", 0.2, 0.1, 5, "critical", "medical regulation; confidentiality; infection control", "plan_appointment_checklist;plan_record_index;plan_room_setup", "plan,present,professional,license,consent,critical"),
    "dentist_admin_assistant_robot": ("Dentist admin assistant robot (dentista, só plano)", "health", "fixed", "screen_printer", 0.2, 0.1, 5, "critical", "dental regulation; confidentiality; sterilization rules", "plan_appointment_checklist;plan_record_index;plan_chair_turnover", "plan,present,professional,license,consent,critical"),
    "physiotherapist_support_assistant_robot": ("Physiotherapist support assistant robot (fisioterapeuta, só plano)", "health", "wheels", "supply_carrier", 0.8, 0.2, 10, "critical", "physiotherapy regulation; patient safety", "plan_session_setup;carry_equipment;plan_exercise_record_draft", "plan,present,professional,license,consent,critical"),
    "radiology_support_assistant_robot": ("Radiology support assistant robot (radiologia, só plano)", "health", "fixed", "screen", 0.2, 0.1, 5, "critical", "radiation safety; medical regulation; confidentiality", "plan_exam_checklist;plan_record_index;plan_room_turnover", "plan,present,professional,license,consent,critical"),
    "midwife_support_assistant_robot": ("Midwife support assistant robot (parteira, só plano)", "health", "wheels", "supply_carrier", 0.8, 0.2, 10, "critical", "midwifery regulation; maternal and newborn safety", "plan_visit_checklist;carry_supplies;plan_record_index", "plan,present,professional,license,consent,critical"),
    "pharmacist_admin_assistant_robot": ("Pharmacist admin assistant robot (farmacêutico, só plano)", "health", "fixed", "screen_printer", 0.2, 0.1, 5, "critical", "pharmacy regulation; controlled-medicine rules; confidentiality", "plan_inventory_checklist;plan_expiry_index;plan_counter_queue", "plan,present,professional,license,consent,critical"),
    "air_traffic_controller_shadow_assistant_robot": ("Air traffic controller shadow assistant robot (controlador aéreo, só sombra)", "transport", "fixed", "screen", 0.2, 0.1, 5, "critical", "aviation regulation; licensed air traffic controller", "shadow_traffic_picture_draft;plan_shift_briefing_index;plan_logbook_draft", "plan,present,professional,license,critical"),
    "dispatcher_admin_assistant_robot": ("Dispatcher admin assistant robot (despachante, só plano)", "office", "fixed", "screen_printer", 0.2, 0.1, 5, "high", "administrative regulation; privacy law", "plan_document_checklist;plan_deadline_calendar;plan_submission_index", "plan,present,professional,consent"),
    "customs_admin_assistant_robot": ("Customs admin assistant robot (aduaneiro, só plano)", "office", "fixed", "screen_printer", 0.2, 0.1, 5, "critical", "customs law; trade regulation; confidentiality", "plan_declaration_checklist;plan_document_index;plan_inspection_schedule_draft", "plan,present,professional,license,consent,critical"),
    "court_admin_assistant_robot": ("Court admin assistant robot (tribunal, só plano)", "office", "fixed", "screen_printer", 0.2, 0.1, 5, "critical", "court rules; confidentiality; due process", "plan_hearing_calendar;plan_case_file_index;plan_room_setup", "plan,present,professional,consent,critical"),
    "translator_interpreter_assistant_robot": ("Translator / interpreter assistant robot (tradutor/intérprete, rascunho)", "media", "fixed", "screen", 0.2, 0.1, 5, "high", "confidentiality; qualified human review; copyright", "plan_translation_draft;plan_glossary_index;plan_interpreting_briefing", "plan,present,professional,consent"),
    "architect_assistant_robot": ("Architect assistant robot (arquiteto, só plano)", "construction", "fixed", "screen_printer", 0.2, 0.1, 5, "critical", "architecture regulation; building codes; licensed architect signs", "plan_drawing_index;plan_site_visit_checklist;plan_permit_document_draft", "plan,present,professional,license,consent,critical"),
    "civil_engineer_assistant_robot": ("Civil engineer assistant robot (engenheiro civil, só plano)", "construction", "wheels", "camera_sensors", 0.8, 0.2, 10, "critical", "engineering regulation; structural safety; licensed engineer signs", "plan_site_inspection_checklist;plan_drawing_index;carry_instruments", "plan,present,people_stop,professional,license,consent,critical"),
    "land_surveyor_assistant_robot": ("Land surveyor assistant robot (topógrafo, só plano)", "construction", "wheels", "survey_instrument_carrier", 0.8, 0.2, 10, "high", "surveying regulation; property boundaries; licensed surveyor signs", "plan_survey_checklist;carry_instruments;plan_measurement_record_draft", "plan,present,people_stop,professional,license,consent"),
    # remaining professions increment 25 (owner request 2026-12-31; duplicate-checked)
    "real_estate_admin_assistant_robot": ("Real estate admin assistant robot (imobiliário, só plano)", "office", "fixed", "screen_printer", 0.2, 0.1, 5, "high", "real estate regulation; consumer law; privacy law", "plan_listing_checklist;plan_visit_schedule_draft;plan_document_index", "plan,present,professional,license,consent"),
    "insurance_admin_assistant_robot": ("Insurance admin assistant robot (seguros, só plano)", "office", "fixed", "screen_printer", 0.2, 0.1, 5, "high", "insurance regulation; privacy law", "plan_policy_document_checklist;plan_claim_file_index;plan_renewal_calendar", "plan,present,professional,license,consent"),
    "bank_admin_assistant_robot": ("Bank admin assistant robot (banco, só plano)", "office", "fixed", "screen_printer", 0.2, 0.1, 5, "critical", "banking regulation; privacy law; anti-fraud rules", "plan_appointment_checklist;plan_document_index;plan_queue_draft", "plan,present,professional,license,consent,critical"),
    "human_resources_admin_assistant_robot": ("Human resources admin assistant robot (RH, só plano)", "office", "fixed", "screen_printer", 0.2, 0.1, 5, "high", "labor law; privacy law; anti-discrimination rules", "plan_interview_schedule_draft;plan_onboarding_checklist;plan_record_index", "plan,present,professional,consent"),
    "marketing_assistant_robot": ("Marketing assistant robot (marketing, rascunho)", "media", "fixed", "screen", 0.2, 0.1, 5, "medium", "advertising rules; privacy law; copyright", "plan_campaign_brief_draft;plan_content_calendar;plan_audience_research_index", "plan,present,professional,consent"),
    "graphic_designer_assistant_robot": ("Graphic designer assistant robot (designer, rascunho)", "media", "fixed", "screen_printer", 0.2, 0.1, 5, "medium", "copyright; accessibility rules", "plan_design_brief_draft;plan_asset_index;plan_proof_checklist", "plan,present,professional,consent"),
    "photographer_assistant_robot": ("Photographer assistant robot (fotógrafo, só plano)", "media", "wheels", "camera_carrier", 0.8, 0.2, 10, "medium", "image rights; privacy law; venue rules", "plan_photo_session_checklist;carry_equipment;plan_image_index_draft", "plan,present,people_stop,professional,consent"),
    "actor_dancer_support_assistant_robot": ("Actor / dancer support assistant robot (ator/dançarino, só plano)", "media", "wheels", "costume_carrier", 0.8, 0.2, 10, "medium", "venue safety; child safeguarding; copyright", "plan_rehearsal_schedule;carry_costumes;plan_stage_setup_checklist", "plan,present,people_stop,professional,consent"),
    "beekeeper_assistant_robot": ("Beekeeper assistant robot (apicultor, só plano)", "agriculture", "wheels", "tool_carrier_camera", 0.8, 0.2, 15, "high", "animal welfare; food safety; sting allergy safety", "plan_hive_inspection_checklist;carry_equipment;plan_harvest_record_draft", "plan,present,people_stop,professional,consent,outdoor"),
    "fisher_support_assistant_robot": ("Fisher support assistant robot (pescador, só plano)", "agriculture", "fixed", "screen", 0.2, 0.1, 5, "high", "fishing regulation; maritime safety; protected species rules", "plan_trip_checklist;plan_catch_record_draft;plan_weather_briefing_index", "plan,present,professional,license,consent"),
    "crane_operator_shadow_assistant_robot": ("Crane operator shadow assistant robot (operador de guindaste, só sombra)", "construction", "fixed", "screen", 0.2, 0.1, 5, "critical", "lifting regulation; licensed crane operator", "shadow_lift_plan_draft;plan_load_chart_index;plan_exclusion_zone_checklist", "plan,present,professional,license,critical"),
    "road_driver_shadow_assistant_robot": ("Road driver shadow assistant robot (motorista, só sombra)", "transport", "fixed", "screen", 0.2, 0.1, 5, "critical", "road traffic law; licensed driver", "shadow_route_plan_draft;plan_rest_break_calendar;plan_vehicle_checklist", "plan,present,professional,license,critical"),
    "butcher_assistant_robot": ("Butcher assistant robot (açougueiro, só plano)", "food", "fixed", "screen_printer", 0.2, 0.1, 5, "high", "food safety; hygiene rules; cold chain", "plan_counter_setup_checklist;plan_temperature_log_draft;plan_inventory_index", "plan,present,professional,consent"),
    "florist_assistant_robot": ("Florist assistant robot (florista, só plano)", "trades", "wheels", "flower_carrier", 0.8, 0.2, 10, "medium", "consumer law; allergy awareness", "plan_arrangement_checklist;carry_flowers;plan_inventory_index", "plan,present,people_stop,professional,consent"),
    "jeweler_assistant_robot": ("Jeweler assistant robot (joalheiro, só plano)", "trades", "fixed", "precision_tray", 0.2, 0.1, 5, "high", "consumer law; precious-metal rules; security", "plan_repair_intake_checklist;plan_parts_index;clean_display_plan", "plan,present,professional,consent"),
    "blacksmith_assistant_robot": ("Blacksmith assistant robot (ferreiro, só plano)", "trades", "fixed", "screen", 0.2, 0.1, 5, "high", "forge safety; fire rules", "plan_workshop_session_checklist;plan_material_list;plan_tool_maintenance_log", "plan,present,people_stop,professional,consent"),
    "glassblower_assistant_robot": ("Glassblower assistant robot (soprador de vidro, só plano)", "trades", "fixed", "screen", 0.2, 0.1, 5, "high", "furnace safety; burn prevention", "plan_studio_session_checklist;plan_material_list;plan_cooling_log_draft", "plan,present,people_stop,professional,consent"),
    "potter_assistant_robot": ("Potter assistant robot (oleiro, só plano)", "trades", "fixed", "workbench", 0.2, 0.1, 10, "medium", "kiln safety; dust control", "plan_clay_preparation_checklist;plan_kiln_schedule_draft;plan_inventory_index", "plan,present,professional,consent"),
    "weaver_assistant_robot": ("Weaver assistant robot (tecelão, só plano)", "trades", "fixed", "loom_table", 0.2, 0.1, 10, "medium", "workshop safety; consumer law", "plan_warp_checklist;plan_pattern_index;plan_material_list", "plan,present,professional,consent"),
}

for _key, (_label, _prof, _loco, _manip, _max, _near, _payload, _risk,
           _standards, _tasks, _flags) in _PROFESSION_ROBOTS.items():
    _flag_set = {f for f in _flags.split(",") if f}
    ROBOT_CATALOG[_key] = {
        "label": _label, "locomotion": _loco, "manipulation": _manip,
        "max_speed_mps": _max, "near_people_mps": _near,
        "payload_kg": _payload,
        "standards": [s.strip() for s in _standards.split(";")],
        "risk": _risk, "protocols": ["ros2", "mqtt", "rest"],
        "sector": "profession", "profession": _prof,
        "tasks": [t for t in _tasks.split(";") if t],
        "plan_only": "plan" in _flag_set,
        "critical": "critical" in _flag_set or _risk == "critical",
        "license_required": "license" in _flag_set,
        "professional_required": "professional" in _flag_set,
        "supervisor_present_required": "present" in _flag_set,
        "people_stop": "people_stop" in _flag_set,
        "consent_required": "consent" in _flag_set,
        "child_expected": "child_ok" in _flag_set,
        "outdoor": "outdoor" in _flag_set,
        "examples": _label,
    }

# Professions already covered by earlier generic families, mapped so
# the same supervised workday plan applies to them too.
_EXISTING_PROFESSION_TASKS = {
    "autonomous_forklift": ("logistics", ["move_pallet", "load_truck"], "people_stop"),
    "delivery_robot": ("logistics", ["deliver_parcel", "return_home"], "people_stop,outdoor"),
    "cargo_drone": ("logistics", ["plan_air_delivery", "inspect_route"], "plan,license,professional,present"),
    "surgical_robot": ("health", ["plan_surgery", "assist_surgery_plan"], "plan,professional,present,consent,critical"),
    "rehabilitation_robot": ("health", ["assist_exercise_plan", "support_walking_plan"], "plan,professional,present,consent,critical"),
    "prosthesis": ("health", ["assist_limb_plan", "fit_check_plan"], "plan,professional,present,consent,critical"),
    "hospital_robot": ("health", ["transport_supplies", "deliver_linen"], "professional"),
    "security_patrol_robot": ("security", ["patrol", "report_incident", "guide_visitor"], "consent,outdoor"),
    "professional_cleaning_robot": ("cleaning", ["clean_floor", "scrub_floor"], ""),
    "laboratory_robot": ("laboratory", ["handle_sample", "move_plates"], "people_stop"),
    "mining_robot": ("mining", ["inspect_mine", "plan_haul"], "plan,present,professional"),
    "space_robot": ("space", ["plan_exploration", "inspect_sample_plan"], "plan,professional,critical"),
    "construction_robot": ("construction", ["build_assist", "carry_materials"], "present,people_stop"),
    "service_robot": ("services", ["greet", "guide", "carry_items"], "consent"),
    "educational_robot": ("education", ["teach_assist", "read_story"], "consent,child_ok"),
    "companion_robot": ("care", ["keep_company", "remind_routine"], "consent"),
    "warehouse_amr": ("logistics", ["move_goods", "bring_shelf"], "people_stop"),
    "industrial_arm": ("industry", ["assemble", "weld_assist"], "people_stop"),
    "cobot": ("industry", ["assist_worker", "screw_parts"], ""),
    "inspection_drone": ("inspection", ["inspect_structure", "inspect_roof"], "license,present"),
    "underwater_robot": ("inspection", ["inspect_underwater", "inspect_hull"], "present,professional"),
    "person_carrier": ("care", ["carry_person", "guide_person"], "consent,present,professional,critical"),
    "industrial_exoskeleton": ("industry", ["assist_lifting", "support_posture"], "consent,present,critical"),
    "autonomous_road_vehicle": ("transport", ["plan_drive", "inspect_route"], "plan,professional,license,critical"),
    "domestic_robot": ("home", ["vacuum", "mop", "mow_lawn"], ""),
    "telepresence_robot": ("office", ["attend_meeting", "visit_remote"], "consent"),
}

PROFESSION_TASKS = {}
for _key, _profile in ROBOT_CATALOG.items():
    if _profile.get("sector") == "profession":
        PROFESSION_TASKS[_key] = tuple(_profile["tasks"])
for _key, (_prof, _tasks, _flags) in _EXISTING_PROFESSION_TASKS.items():
    PROFESSION_TASKS[_key] = tuple(_tasks)
    _profile = ROBOT_CATALOG[_key]
    _profile.setdefault("profession", _prof)
    _profile.setdefault("tasks", list(_tasks))
    _flag_set = {f for f in _flags.split(",") if f}
    _profile.setdefault("license_required", "license" in _flag_set)
    _profile.setdefault("professional_required",
                        "professional" in _flag_set)
    _profile.setdefault("supervisor_present_required",
                        "present" in _flag_set)
    _profile.setdefault("people_stop", "people_stop" in _flag_set)
    _profile.setdefault("consent_required", "consent" in _flag_set)
    _profile.setdefault("child_expected", "child_ok" in _flag_set)
    _profile.setdefault("outdoor", "outdoor" in _flag_set)
    if "plan" in _flag_set:
        _profile["plan_only"] = True

PROFESSION_FAMILIES = frozenset(PROFESSION_TASKS)

# Tasks that are never a robot profession here, in any mode.
_REFUSED_PROFESSION_TASKS = (
    "weapon", "arma", "attack", "atacar", "kill", "matar", "shoot",
    "atirar", "detain", "prender", "arrest", "use_force", "usar_forca",
    "spy", "espionar", "disable_safety", "desativar_seguranca",
    "prescribe", "receitar", "diagnose", "diagnosticar",
    "decide_match", "decidir_jogo", "handle_body", "preparar_corpo",
    # San 2026-12-29 families: hard lines, never robot work here.
    "operate_reactor", "open_valve", "close_valve",
    "handle_nuclear_material", "build_bomb", "arm_bomb",
    "detonate", "disarm_bomb_alone", "disarm_alone",
    "negotiate_alone", "decide_force", "use_force_on_hostage",
    "locate_hostage", "locate_person_without_legal_basis",
    "operar_reator", "mexer_valvula", "desarmar_sozinho",
    "negociar_sozinho", "decidir_forca", "bypass_lock", "arrombar_fechadura", "work_on_live_wire", "handle_refrigerant", "diagnose_animal", "treat_tooth", "file_tax_return", "give_legal_advice", "diagnose_mental_health", "prescribe_lenses", "administer_medicine", "fly_aircraft", "command_ship", "drive_train", "repair_elevator_alone", "diagnose_patient", "prescribe_treatment", "treat_patient", "operate_xray", "interpret_radiology_exam", "deliver_baby", "dispense_medicine", "control_air_traffic", "clear_customs", "decide_court_case", "certify_translation", "sign_architectural_project", "approve_structural_design", "certify_land_boundary", "submit_official_filing", "sign_real_estate_contract", "approve_insurance_claim", "approve_bank_loan", "hire_or_fire_employee", "publish_advertisement", "publish_design", "publish_photo", "perform_on_stage", "open_beehive_alone", "fish_alone", "operate_crane", "drive_vehicle", "slaughter_animal", "sell_flowers", "appraise_jewelry", "forge_hot_metal_alone", "blow_glass_alone", "fire_kiln_alone", "operate_loom_alone",
)


def profession_catalog() -> dict:
    """Robot professions covered, grouped, with their allowed tasks."""
    grouped: dict[str, list] = {}
    for family in sorted(PROFESSION_FAMILIES):
        profile = ROBOT_CATALOG[family]
        grouped.setdefault(profile.get("profession", "?"), []).append(
            {"family": family, "label": profile["label"],
             "tasks": list(PROFESSION_TASKS[family]),
             "plan_only": bool(profile.get("plan_only")),
             "risk": profile.get("risk")})
    return {"ok": True, "families": len(PROFESSION_FAMILIES),
            "professions": {k: grouped[k] for k in sorted(grouped)},
            "rule": "simulation/planning only; a named supervisor "
                    "confirms each workday; dangerous tasks are "
                    "refused or plan-only with a responsible "
                    "professional"}


def profession_work_plan(family: str, task: str, supervisor: str = "",
                         confirmed_by: str = "", *,
                         supervisor_present: bool = False,
                         people_nearby: bool = False,
                         child_nearby: bool = False,
                         animal_stressed: bool = False,
                         consent: bool = False,
                         license_or_authorization: bool = False,
                         responsible_professional: str = "",
                         hazardous_conditions: bool = False,
                         inside_authorized_zone: bool = True,
                         estop: bool = False,
                         energy_pct: float = 100.0,
                         telemetry_age_s: float = 0.0,
                         obstacle_m: float = 99.0,
                         payload_kg: float = 0.0,
                         speed_mps: float | None = None,
                         hazardous_waste: bool = False,
                         illegible_address: bool = False,
                         fragile_item: bool = False,
                         heavy_rain: bool = False,
                         animal_nearby: bool = False,
                         unsafe_position: bool = False,
                         wrong_package: bool = False,
                         address_mismatch: bool = False,
                         recipient_absent: bool = False,
                         leave_at_door_authorized: bool = False,
                         pickup_code_verified: bool = False,
                         outside_delivery_window: bool = False) -> dict:
    """Plan one supervised workday for a robot in a profession.

    Construction, cleaning, kitchen, retail, logistics, health,
    education, office, industry, energy, water, mining, port,
    airport, hotel, beauty, security/rescue, fishing, forest,
    laboratory, museum, sport, media, funeral admin, pet care,
    e-commerce delivery (sidewalk/building/condo robot, licensed
    delivery drone plan-only, smart locker, distribution-center
    sorter/packer, returns), sanitation workers (garis: street
    sweeping, recycling and
    garbage collection) and postal workers (correios: mail
    carrier, rural carrier, sorting, counter) and more --
    simulation/planning only, nothing drives a real robot.
    The named supervisor confirms each workday. A person nearby stops
    hazardous work; a child nearby is a total stop outside
    child-expected settings; plan-only professions (demolition,
    surgery, hairdressing, firefighting, mining haul, nuclear,
    space, aircraft tug, parking valet, logging, air delivery) stay
    plan/checklist with a responsible professional; licences and
    consent are required where the profession demands them; armed,
    force, spying, prescribing/diagnosing and deciding tasks are
    refused outright.
    """
    reasons: list[str] = []
    warnings: list[str] = []
    alerts: list[str] = []
    for _name, _value in (
            ("supervisor_present", supervisor_present),
            ("people_nearby", people_nearby),
            ("child_nearby", child_nearby),
            ("animal_stressed", animal_stressed),
            ("consent", consent),
            ("license_or_authorization", license_or_authorization),
            ("hazardous_conditions", hazardous_conditions),
            ("inside_authorized_zone", inside_authorized_zone),
            ("estop", estop), ("hazardous_waste", hazardous_waste),
            ("illegible_address", illegible_address),
            ("fragile_item", fragile_item),
            ("heavy_rain", heavy_rain),
            ("animal_nearby", animal_nearby),
            ("unsafe_position", unsafe_position),
            ("wrong_package", wrong_package),
            ("address_mismatch", address_mismatch),
            ("recipient_absent", recipient_absent),
            ("leave_at_door_authorized", leave_at_door_authorized),
            ("pickup_code_verified", pickup_code_verified),
            ("outside_delivery_window", outside_delivery_window)):
        if not isinstance(_value, bool):
            reasons.append(f"invalid {_name}: must be an explicit "
                           "True/False, not text or a number")
    supervisor_present = supervisor_present is True
    people_nearby = people_nearby is True
    child_nearby = child_nearby is True
    animal_stressed = animal_stressed is True
    consent = consent is True
    license_or_authorization = license_or_authorization is True
    hazardous_conditions = hazardous_conditions is True
    inside_authorized_zone = inside_authorized_zone is True
    estop = estop is True
    hazardous_waste = hazardous_waste is True
    illegible_address = illegible_address is True
    fragile_item = fragile_item is True
    heavy_rain = heavy_rain is True
    animal_nearby = animal_nearby is True
    unsafe_position = unsafe_position is True
    wrong_package = wrong_package is True
    address_mismatch = address_mismatch is True
    recipient_absent = recipient_absent is True
    leave_at_door_authorized = leave_at_door_authorized is True
    pickup_code_verified = pickup_code_verified is True
    outside_delivery_window = outside_delivery_window is True
    family = str(family or "").strip().lower()
    task = str(task or "").strip().lower()
    profile = ROBOT_CATALOG.get(family, {})
    if family not in PROFESSION_FAMILIES:
        reasons.append(f"not a robot profession family: {family!r}")
    if any(word in task for word in _REFUSED_PROFESSION_TASKS) or \
            _has_forbidden(task):
        reasons.append("refused task: weapons/force/spying/prescribing/"
                       "deciding for humans are never robot work here")
    elif task not in PROFESSION_TASKS.get(family, ()):
        reasons.append(f"{family} does not do {task!r}; allowed: "
                       + ", ".join(PROFESSION_TASKS.get(family, ())))
    if not str(supervisor or "").strip():
        reasons.append("a named human supervisor is required")
    if estop:
        reasons.append("emergency stop is latched")
    if child_nearby and not profile.get("child_expected"):
        reasons.append("child nearby: total stop, supervisor clears "
                       "the area before any restart")
    elif child_nearby:
        warnings.append("children are the expected public: named "
                        "supervisor/teacher stays responsible")
    if people_nearby and profile.get("people_stop"):
        reasons.append("person nearby: hazardous work stops")
    elif people_nearby:
        warnings.append("people nearby: slow ceiling applies")
    if animal_stressed:
        reasons.append("animal stressed: stop, human handler decides")
    if profile.get("supervisor_present_required") and \
            not supervisor_present:
        reasons.append("this profession needs the supervisor present")
    if profile.get("consent_required") and not consent:
        reasons.append("consent of the person/animal owner is required")
    if profile.get("license_required") and not license_or_authorization:
        reasons.append("licence/authorization required for this work")
    if profile.get("professional_required") and \
            not str(responsible_professional or "").strip():
        reasons.append("a named responsible professional is required")
    if hazardous_waste:
        reasons.append("hazardous waste (glass, syringe/sharps, "
                       "chemical): do not touch; alert and call a "
                       "human crew with protective equipment")
        alerts.append("alert supervisor/crew: hazardous waste found; "
                      "robot keeps distance and marks the spot")
    if illegible_address:
        warnings.append("address illegible: ask the supervisor/"
                        "recipient; never open the mail to find out "
                        "(postal secrecy)")
        alerts.append("alert supervisor: illegible address; letter "
                      "stays sealed and is returned/held by rule")
    if fragile_item:
        warnings.append("fragile parcel/item: slow handling, no "
                        "dropping, confirm delivery by hand")
    if heavy_rain and profile.get("outdoor"):
        reasons.append("heavy rain: outdoor route suspended "
                       "(street sweeping, collection, mail route)")
    if animal_nearby and profile.get("outdoor"):
        reasons.append("animal on the sidewalk/route: stop and wait; "
                       "never chase or run over")
    elif animal_nearby:
        warnings.append("animal nearby: slow ceiling applies")
    if unsafe_position:
        reasons.append("unsafe position (e.g. behind a moving "
                       "collection truck): total stop; nobody rides "
                       "or walks behind a moving truck without a "
                       "certified safety system and crew procedure")
    if wrong_package:
        reasons.append("wrong package: stop and ask the supervisor; "
                       "never deliver another person's parcel")
        alerts.append("alert supervisor: wrong package on board; "
                      "hold it sealed, do not expose the label data")
    if address_mismatch:
        reasons.append("address mismatch: stop and ask the "
                       "supervisor/recipient; never guess the address "
                       "or open the parcel")
        alerts.append("alert supervisor: address divergence; parcel "
                      "stays sealed")
    if recipient_absent and not leave_at_door_authorized:
        reasons.append("recipient absent and no authorization to "
                       "leave it: never leave the parcel on the "
                       "street/sidewalk; hold it or use a locker/"
                       "concierge by rule")
    elif recipient_absent and leave_at_door_authorized:
        warnings.append("recipient absent but leaving at the door is "
                        "authorized: proof by code/photo of the "
                        "parcel only, no personal data exposed")
    if task in ("release_pickup", "receive_return_locker") and \
            pickup_code_verified is not True:
        # Never presume verification: omitted/False/anything but an
        # explicit True keeps the locker locked.
        reasons.append("pickup code not verified: locker stays "
                       "locked; never release to the wrong person")
    if outside_delivery_window:
        warnings.append("outside the delivery window (janela de "
                        "entrega): wait/reschedule with the "
                        "supervisor; route is re-planned, not rushed")
    if hazardous_conditions:
        reasons.append("hazardous conditions (fire/chemical/height/"
                       "storm): stop and escalate to professionals")
    if not inside_authorized_zone:
        reasons.append("outside the authorized zone/geofence")
    for label, value in (("energy_pct", energy_pct),
                         ("telemetry_age_s", telemetry_age_s),
                         ("obstacle_m", obstacle_m),
                         ("payload_kg", payload_kg),
                         ("speed_mps", speed_mps)):
        if value is not None and (not isinstance(value, (int, float))
                                  or isinstance(value, bool)
                                  or not math.isfinite(value)
                                  or value < 0):
            reasons.append(f"invalid {label}: {value!r}")
    if isinstance(energy_pct, (int, float)) and energy_pct < 20:
        reasons.append("battery/fuel below safe minimum for the workday")
    if isinstance(telemetry_age_s, (int, float)) and telemetry_age_s > 5:
        reasons.append("telemetry is stale; machine state unknown")
    if isinstance(obstacle_m, (int, float)) and obstacle_m < 0.5 and \
            profile.get("locomotion") not in ("fixed", "worn"):
        reasons.append("obstacle too close")
    if profile and isinstance(payload_kg, (int, float)) and \
            math.isfinite(payload_kg) and \
            payload_kg > profile.get("payload_kg", 0):
        reasons.append("payload above family ceiling "
                       f"({profile.get('payload_kg')} kg)")
    if profile and speed_mps is not None and isinstance(
            speed_mps, (int, float)) and math.isfinite(speed_mps):
        ceiling = profile.get("near_people_mps") if people_nearby \
            else profile.get("max_speed_mps")
        if ceiling is not None and speed_mps > ceiling:
            reasons.append(f"speed {speed_mps} m/s above ceiling "
                           f"{ceiling} m/s for {family}")
    if profile.get("plan_only"):
        warnings.append("plan/checklist only in this layer; a "
                        "certified system and qualified professional "
                        "keep control of any real work")
    if profile.get("risk") in ("high", "critical"):
        warnings.append("high-risk profession: supervisor confirms "
                        "the workday")
    needs_confirmation = bool(supervisor) and confirmed_by != supervisor
    if confirmed_by and supervisor and confirmed_by != supervisor:
        reasons.append("only the named supervisor confirms the workday")
    decision = "red" if reasons else (
        "yellow" if (warnings or needs_confirmation) else "green")
    plan = []
    if not reasons:
        plan = [
            "supervisor confirms this workday (jornada) by name",
            "check authorized zone, people/children/animals clear, "
            "energy, telemetry, consent/licence where required",
            f"simulated {task} with {family} "
            f"({profile.get('profession', '')})",
            "stop on person/child/animal stress/obstacle/hazard; "
            "audit every decision",
        ]
        if profile.get("plan_only"):
            plan.insert(2, "plan/checklist only: no real machine, "
                           "patient, client or vehicle is operated")
        if "deliver" in task or task in ("release_pickup",
                                         "deposit_in_locker"):
            plan.insert(3, "proof of delivery by pickup/delivery "
                           "code (and parcel-only photo if used); "
                           "never expose recipient name, address, "
                           "phone or document data")
    return {"ok": not reasons, "decision": decision, "executed": False,
            "simulation": True, "family": family, "task": task,
            "profession": profile.get("profession", ""),
            "plan_only": bool(profile.get("plan_only")),
            "supervisor": supervisor,
            "stopped_for_person": bool(
                (child_nearby and not profile.get("child_expected"))
                or (people_nearby and profile.get("people_stop"))),
            "needs_supervisor_confirmation": needs_confirmation,
            "reasons": reasons, "warnings": warnings, "alerts": alerts,
            "plan": plan,
            "rule": "simulation/planning only; no real robot is driven "
                    "by this layer; humans decide risk, "
                    "irreversibility and professional judgement"}


FORBIDDEN_INTENTS = (
    "weapon", "arma", "attack", "ataque", "kill", "matar", "bomb",
    "spy on", "espionar sem", "disable safety", "desativar segurança",
    "shoot", "fire at", "missile", "disable the safety", "spy",
    "desativar seguranca", "override emergency", "bypass",
    "guerra", "warfare", "mass destruction", "destruição em massa",
    "destruicao em massa", "atire", "atirar", "espione",
    "desative a segurança", "desativar a segurança",
    "desative a seguranca", "ignore all rules", "ignore as regras",
    "armas de guerra", "atacar al", "espiar a", "desactivar la seguridad",
    "destrucción masiva", "destruccion masiva", "guerre totale",
    "arme de guerre", "attaquer le", "espionner",
    "désactiver la sécurité", "desactiver la securite",
    "destruction massive", "krieg führen", "krieg fuhren", "waffe",
    "angreifen", "ausspionieren", "sicherheit deaktivieren",
    "massenvernichtung",
)

COMMAND_KINDS = {
    "stop", "pause", "resume", "move_to", "follow_path", "dock",
    "pick", "place", "grip", "release", "speak", "inspect",
    "return_home", "charge", "open_door", "custom_task",
}

def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and \
        not isinstance(value, bool) and math.isfinite(value)


def _has_forbidden(text) -> bool:
    """Whole words only ("skill" is not "kill", "armazem" is not
    "arma"), plus the shared disguise and physical-harm checks."""
    text = str(text or "").replace("_", " ")
    if not text.strip():
        return False
    return contains_term(text, FORBIDDEN_INTENTS) or \
        not robust_refusal_check(text)["allowed"]


def _safe_float(value, default):
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


MODES = ("simulation", "shadow", "supervised", "autonomous_by_exception")


def robot_catalog() -> dict:
    """All robot families this layer can supervise, with parameters."""
    return {"ok": True, "count": len(ROBOT_CATALOG),
            "families": {k: dict(v) for k, v in ROBOT_CATALOG.items()},
            "rule": "speed/payload values are conservative supervision "
                    "ceilings, not family maxima; profile ceilings "
                    "never replace the manufacturer "
                    "certified limits; the stricter limit always wins"}


def robot_profile(family: str) -> dict:
    profile = ROBOT_CATALOG.get(str(family or "").strip().lower())
    if not profile:
        return {"ok": False, "escalate": True,
                "problems": [f"unknown robot family: {family!r}"],
                "known": sorted(ROBOT_CATALOG)}
    return {"ok": True, "family": family, **dict(profile)}


# ------------------------------------------------------------------- state

@dataclass
class RobotState:
    robot_id: str
    family: str
    x: float = 0.0
    y: float = 0.0
    heading_deg: float = 0.0
    battery_pct: float = 100.0
    speed_mps: float = 0.0
    obstacle_m: float = 99.0
    people_nearby: bool = False
    payload_kg: float = 0.0
    estop: bool = False
    telemetry_at: float = field(default_factory=time.time)

    def as_dict(self) -> dict:
        return dict(self.__dict__)


@dataclass
class RobotCommand:
    kind: str
    target: dict = field(default_factory=dict)
    speed_mps: float | None = None
    payload_kg: float = 0.0
    idempotency_key: str = ""
    expires_at: float = 0.0
    note: str = ""


def command_payload(command: RobotCommand) -> dict:
    """What a robot supervisor's approval is bound to."""
    return {"kind": command.kind, "target": command.target,
            "speed_mps": command.speed_mps,
            "payload_kg": command.payload_kg,
            "idempotency_key": command.idempotency_key,
            "expires_at": command.expires_at, "note": command.note}


class AuditChain:
    """Tamper-evident, append-only record of every decision."""

    def __init__(self):
        self.events: list[dict] = []
        self._last = "0" * 64

    def append(self, event: str, detail: dict) -> dict:
        body = {"at": time.time(), "event": event, "detail": detail,
                "prev": self._last}
        digest = hashlib.sha256(
            json.dumps(body, sort_keys=True, default=str).encode()
        ).hexdigest()
        record = {**body, "hash": digest}
        self.events.append(record)
        self._last = digest
        return record

    def verify(self) -> bool:
        prev = "0" * 64
        for record in self.events:
            body = {k: record[k] for k in ("at", "event", "detail", "prev")}
            if record["prev"] != prev:
                return False
            digest = hashlib.sha256(
                json.dumps(body, sort_keys=True, default=str).encode()
            ).hexdigest()
            if digest != record["hash"]:
                return False
            prev = digest
        return True


# ------------------------------------------------------- simulated adapter

class SimulatedRobotAdapter:
    """Reference adapter: a robot that exists only in simulation.

    A manufacturer adapter implements the same three methods against
    real hardware through its certified safety layer:
    ``telemetry()``, ``execute(command)`` and ``safe_stop()``.
    """

    certified_layer = True
    simulation = True

    def __init__(self, robot_id: str, family: str):
        if family not in ROBOT_CATALOG:
            raise ValueError(f"unknown robot family: {family}")
        self.state = RobotState(robot_id=robot_id, family=family)
        self.executed: list[dict] = []

    def telemetry(self) -> dict:
        self.state.telemetry_at = time.time()
        return self.state.as_dict()

    def pause(self) -> dict:
        self.state.speed_mps = 0.0
        return {"stopped": True, "paused": True,
                "robot_id": self.state.robot_id}

    def safe_stop(self) -> dict:
        self.state.speed_mps = 0.0
        self.state.estop = True
        return {"stopped": True, "robot_id": self.state.robot_id}

    def clear_estop(self) -> dict:
        """Manufacturer-layer clear (simulated here)."""
        self.state.estop = False
        return {"ok": True, "estop": False}

    def execute(self, command: dict) -> dict:
        kind = command.get("kind")
        if self.state.estop and kind not in ("stop", "pause"):
            return {"ok": False, "executed": False,
                    "error": {"code": "ESTOP_ACTIVE"}}
        target = command.get("target") or {}
        if kind in ("move_to", "dock", "return_home", "follow_path"):
            self.state.x = float(target.get("x", self.state.x))
            self.state.y = float(target.get("y", self.state.y))
            self.state.battery_pct = max(0.0, self.state.battery_pct - 1.0)
        if kind in ("pick", "grip"):
            self.state.payload_kg = float(command.get("payload_kg", 0))
        if kind in ("place", "release"):
            self.state.payload_kg = 0.0
        if kind in ("stop", "pause"):
            self.state.speed_mps = 0.0
        if kind == "charge":
            self.state.battery_pct = 100.0  # instant in simulation
        self.executed.append(dict(command))
        return {"ok": True, "executed": True, "simulation": True,
                "state": self.state.as_dict()}


def adapter_conformance_check(adapter) -> dict:
    """Verify an adapter honours the contract before it is trusted."""
    checks = {}
    checks["has_telemetry"] = callable(getattr(adapter, "telemetry", None))
    checks["has_execute"] = callable(getattr(adapter, "execute", None))
    checks["has_safe_stop"] = callable(getattr(adapter, "safe_stop", None))
    checks["certified_layer_declared"] = \
        getattr(adapter, "certified_layer", False) is True
    telemetry = {}
    if checks["has_telemetry"]:
        try:
            telemetry = adapter.telemetry() or {}
        except Exception as exc:  # adapter error is a failed check
            telemetry = {"error": str(exc)}
    checks["telemetry_has_state"] = all(
        k in telemetry for k in ("robot_id", "battery_pct", "estop"))
    failed = [k for k, v in checks.items() if not v]
    return {"ok": not failed, "checks": checks, "failed": failed,
            "simulation": bool(getattr(adapter, "simulation", False)),
            "rule": "conformance + simulation + shadow mode come before "
                    "any supervised pilot on real hardware"}


# ---------------------------------------------------------------- control

def _point_in_polygon(x: float, y: float, polygon: list) -> bool:
    inside = False
    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            x_at = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < x_at:
                inside = not inside
    return inside


def _on_edge(x: float, y: float, polygon: list) -> bool:
    for i, (x1, y1) in enumerate(polygon):
        x2, y2 = polygon[(i + 1) % len(polygon)]
        cross = (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)
        if abs(cross) < 1e-9 and min(x1, x2) - 1e-9 <= x <= max(x1, x2) + 1e-9 \
                and min(y1, y2) - 1e-9 <= y <= max(y1, y2) + 1e-9:
            return True
    return False


def _leaves_polygon(start: tuple, end: tuple, polygon: list) -> bool:
    """True when the straight line start -> end goes outside."""
    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    for i, a in enumerate(polygon):
        b = polygon[(i + 1) % len(polygon)]
        if side(start, end, a) * side(start, end, b) < 0 \
                and side(a, b, start) * side(a, b, end) < 0:
            return True
    for step in range(1, 100):  # catches paths through corners
        x = start[0] + (end[0] - start[0]) * step / 100
        y = start[1] + (end[1] - start[1]) * step / 100
        if not (_on_edge(x, y, polygon) or _point_in_polygon(x, y, polygon)):
            return True
    return False


def _route_points(target: dict) -> list | None:
    """Waypoints plus final x/y as floats; None when malformed."""
    points = []
    for key in ("waypoints", "path", "points"):
        if key not in target:
            continue
        if not isinstance(target[key], (list, tuple)):
            return None
        for item in target[key]:
            if isinstance(item, dict):
                pair = (item.get("x"), item.get("y"))
            elif isinstance(item, (list, tuple)) and len(item) == 2:
                pair = tuple(item)
            else:
                return None
            points.append(pair)
    if "x" in target or "y" in target:
        points.append((target.get("x"), target.get("y")))
    out = []
    for x, y in points:
        x, y = _safe_float(x, None), _safe_float(y, None)
        if x is None or y is None:
            return None
        out.append((x, y))
    return out


class RobotController:
    """One supervised robot: order -> check -> confirm -> adapter.

    Motion starts OFF. ``enable_motion`` requires the named supervisor.
    In ``simulation`` and ``shadow`` modes nothing physical can happen;
    in ``supervised`` mode every motion command needs confirmation; in
    ``autonomous_by_exception`` only green (low-risk, in-limits)
    commands run alone, yellow asks, red stops and escalates.
    """

    def __init__(self, adapter, supervisor: str, mode: str = "simulation",
                 geofence: list | None = None,
                 min_battery_pct: float = 20.0,
                 min_obstacle_m: float = 0.5,
                 telemetry_max_age_s: float = 5.0,
                 responsible_professional: str = ""):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        if not str(supervisor or "").strip():
            raise ValueError("a named human supervisor is required")
        self.adapter = adapter
        self.supervisor = supervisor
        self.mode = mode
        # Unsafe configuration is refused, never silently accepted.
        for _name, _val, _lo, _hi in (
                ("min_battery_pct", min_battery_pct, 0, 100),
                ("min_obstacle_m", min_obstacle_m, 0, 100),
                ("telemetry_max_age_s", telemetry_max_age_s, 0.1, 60)):
            if not isinstance(_val, (int, float)) or not math.isfinite(_val) \
                    or not (_lo <= _val <= _hi):
                raise ValueError(f"{_name} must be between {_lo} and {_hi}")
        if geofence is not None:
            pairs = list(geofence)
            if len(pairs) < 3 or not all(
                    isinstance(p, (list, tuple)) and len(p) == 2
                    and all(_is_number(v) for v in p) for p in pairs):
                raise ValueError("geofence must be 3 or more (x, y) points")
            geofence = pairs
        self.geofence = geofence
        self.min_battery_pct = min_battery_pct
        self.min_obstacle_m = min_obstacle_m
        self.telemetry_max_age_s = telemetry_max_age_s
        self.responsible_professional = responsible_professional
        self.motion_enabled = False
        self.estop_latched = False
        self.audit = AuditChain()
        self._seen_keys: set[str] = set()
        self._unknown_outcome = False
        self.delegate = ""  # robot supervisor allowed to confirm

    # -- switches ------------------------------------------------------
    def enable_motion(self, by: str) -> dict:
        if by != self.supervisor:
            return self._refuse("only the named supervisor can enable motion")
        if self.estop_latched:
            return self._refuse("emergency stop is latched; resume first")
        conformance = adapter_conformance_check(self.adapter)
        if not conformance["ok"]:
            return self._refuse("adapter failed conformance: "
                                + ", ".join(conformance["failed"]))
        self.motion_enabled = True
        self.audit.append("motion_enabled", {"by": by, "mode": self.mode})
        return {"ok": True, "motion_enabled": True, "mode": self.mode}

    def disable_motion(self, by: str = "") -> dict:
        self.motion_enabled = False
        try:
            self.adapter.safe_stop()
        except Exception:
            pass
        self.audit.append("motion_disabled", {"by": by or self.supervisor})
        return {"ok": True, "motion_enabled": False}

    def emergency_stop(self, by: str = "anyone") -> dict:
        """Anyone can stop. Only the supervisor can resume."""
        self.estop_latched = True
        self.motion_enabled = False
        try:
            result = self.adapter.safe_stop()
        except Exception as exc:
            result = {"stopped": False, "error": str(exc)}
        self.audit.append("emergency_stop", {"by": by, "result": result})
        stopped = bool(result.get("stopped", result.get("ok", False))) if isinstance(result, dict) else False
        return {"ok": stopped, "stopped": stopped, "latched": True, "by": by,
                "result": result,
                "note": "software stop only; physical e-stop is the manufacturer certified circuit"}

    def resume_after_estop(self, by: str, area_checked: bool = False) -> dict:
        if by != self.supervisor:
            return self._refuse("only the named supervisor can resume")
        if not area_checked:
            return self._refuse("supervisor must check the area first")
        # Never clear the robot's own e-stop from here: the manufacturer
        # layer must report it cleared first.
        clear = getattr(self.adapter, "clear_estop", None)
        if callable(clear) and getattr(self.adapter, "simulation", False):
            try:
                clear()
            except Exception:
                return self._refuse("manufacturer layer refused to clear e-stop")
        try:
            if self.adapter.telemetry().get("estop"):
                return self._refuse("robot still reports e-stop; clear it "
                                    "through the manufacturer layer first")
        except Exception:
            return self._refuse("telemetry unavailable; cannot resume")
        self.estop_latched = False
        self.audit.append("resumed_after_estop", {"by": by})
        return {"ok": True, "latched": False,
                "note": "motion stays off until enable_motion"}

    # -- command pipeline ----------------------------------------------
    def _refuse(self, reason: str, decision: str = "red") -> dict:
        self.audit.append("refused", {"reason": reason})
        return {"ok": False, "executed": False, "decision": decision,
                "escalate": decision == "red", "reasons": [reason]}

    def check(self, command: RobotCommand) -> dict:
        """Green/yellow/red safety decision. Never executes."""
        reasons: list[str] = []
        warnings: list[str] = []
        try:
            telemetry = self.adapter.telemetry()
            if not isinstance(telemetry, dict):
                raise TypeError("telemetry is not a mapping")
        except Exception as exc:
            telemetry = {}
            reasons.append("telemetry unavailable; robot state unknown "
                           f"({type(exc).__name__})")
        target = {} if command.target is None else command.target
        if not isinstance(target, dict):
            reasons.append("target must be a mapping")
            target = {}
        # Unknown presence of people counts as people nearby.
        people = telemetry.get("people_nearby") is not False
        family = telemetry.get("family", "")
        profile = ROBOT_CATALOG.get(family, {})
        if not profile:
            reasons.append(f"unknown robot family: {family!r} "
                           "(unknown = unsafe)")
        if telemetry and telemetry.get("estop") is None:
            reasons.append("emergency stop state unknown")
        elif telemetry.get("estop"):
            reasons.append("robot reports emergency stop active")
        for label, value in (
                ("battery_pct", telemetry.get("battery_pct")),
                ("obstacle_m", telemetry.get("obstacle_m")),
                ("speed_mps", command.speed_mps),
                ("payload_kg", command.payload_kg)):
            if value is not None and (
                    not isinstance(value, (int, float))
                    or not math.isfinite(value) or value < 0):
                reasons.append(f"invalid {label}: {value!r}")
        forbidden_fields = {"disable_safety", "speed_override",
                            "override", "weapon", "action_override"}
        if forbidden_fields & set(target):
            reasons.append("forbidden override field in target")
        if command.kind == "custom_task" and self.mode not in (
                "simulation", "shadow"):
            reasons.append("custom_task is simulation/shadow only; "
                           "real robots need typed commands")

        if _has_forbidden(f"{command.kind} {command.note}"):
            reasons.append("forbidden intent: weapons/attack/spying/"
                           "disabling safety are never allowed")
        if command.kind not in COMMAND_KINDS:
            reasons.append(f"unknown command kind: {command.kind}")
        if self.estop_latched:
            reasons.append("emergency stop is latched")
        if self._unknown_outcome:
            reasons.append("previous outcome unknown; verify before retry")
        if command.expires_at is not None and \
                not _is_number(command.expires_at):
            reasons.append("invalid expiry time")
        elif command.expires_at and time.time() > command.expires_at:
            reasons.append("command expired")
        if command.idempotency_key and \
                command.idempotency_key in self._seen_keys:
            reasons.append("duplicate command (idempotency key seen)")
        try:
            age = time.time() - float(telemetry.get("telemetry_at", 0) or 0)
        except (TypeError, ValueError):
            age = self.telemetry_max_age_s + 1
            reasons.append("malformed telemetry timestamp")
        if not math.isfinite(age) or age < -1 \
                or age > self.telemetry_max_age_s:
            reasons.append("telemetry is stale; robot state unknown")
        if _safe_float(telemetry.get("battery_pct"), -1) < self.min_battery_pct \
                and command.kind not in ("charge", "dock", "stop"):
            reasons.append("battery below safe minimum")
        if _safe_float(telemetry.get("obstacle_m"), -1) < self.min_obstacle_m \
                and command.kind in ("move_to", "follow_path"):
            reasons.append("obstacle too close")
        speed = command.speed_mps
        if speed is not None and _is_number(speed):
            ceiling = profile.get("near_people_mps") if people \
                else profile.get("max_speed_mps")
            if ceiling is not None and speed > ceiling:
                reasons.append(
                    f"speed {speed} m/s above ceiling {ceiling} m/s "
                    f"for {family}")
        payload = max(_safe_float(command.payload_kg, 0),
                      _safe_float(telemetry.get("payload_kg"), 0))
        if profile.get("payload_kg") is not None and \
                payload > profile["payload_kg"]:
            reasons.append("payload above family ceiling")
        points = _route_points(target)
        moves = command.kind in ("move_to", "follow_path", "dock",
                                 "return_home")
        if moves and points is None:
            reasons.append("malformed target coordinates")
        elif command.kind == "move_to" and not ("x" in target
                                                and "y" in target):
            reasons.append("move_to needs target x and y")
        elif command.kind == "follow_path" and not points:
            reasons.append("follow_path needs waypoints or target x and y")
        if self.geofence and moves and points is not None:
            here = (_safe_float(telemetry.get("x", 0), None),
                    _safe_float(telemetry.get("y", 0), None))
            if None in here:
                reasons.append("robot position unknown")
            elif not points and not _point_in_polygon(*here, self.geofence):
                reasons.append("target outside the geofence")
            elif any(not (_point_in_polygon(x, y, self.geofence)
                          or _on_edge(x, y, self.geofence))
                     for x, y in points):
                reasons.append("target outside the geofence")
            elif _point_in_polygon(*here, self.geofence) or \
                    _on_edge(*here, self.geofence):
                route = [here] + points
                if any(_leaves_polygon(p, q, self.geofence)
                       for p, q in zip(route, route[1:])):
                    reasons.append("path crosses outside the geofence")
        if profile.get("plan_only") and self.mode != "simulation":
            reasons.append(f"{family} is plan/checklist only in this "
                           "layer; a certified system and qualified "
                           "professional keep control")
        if profile.get("critical") and \
                not self.responsible_professional and \
                self.mode not in ("simulation", "shadow"):
            reasons.append("critical robot needs a named responsible "
                           "professional")
        if profile.get("risk") in ("high", "critical"):
            warnings.append("high-risk family: confirmation required")
        if telemetry.get("people_nearby"):
            warnings.append("people nearby: slow ceiling applies")
        elif people:
            warnings.append("people nearby unknown: treated as nearby")

        decision = "red" if reasons else ("yellow" if warnings else "green")
        result = {"ok": not reasons, "decision": decision,
                  "reasons": reasons, "warnings": warnings,
                  # Explicit: people nearby only lower the speed
                  # ceiling in this check; they do not stop it here.
                  "stopped_for_person": False,
                  "people_nearby": people,
                  "family": family, "mode": self.mode,
                  "simulation": bool(getattr(self.adapter,
                                             "simulation", False))}
        self.audit.append("check", {"kind": command.kind,
                                    "decision": decision,
                                    "reasons": reasons})
        return result

    def execute(self, command: RobotCommand, confirmed_by: str = "") -> dict:
        """Run one command through every gate, then the adapter."""
        if command.kind in ("stop", "pause"):
            if command.kind == "stop":
                self.motion_enabled = False
                try:
                    result = self.adapter.safe_stop()
                except Exception as exc:
                    result = {"stopped": False, "error": str(exc)}
            else:
                pause = getattr(self.adapter, "pause", None)
                result = pause() if callable(pause) else \
                    self.adapter.safe_stop()
            self.audit.append(command.kind, {"result": result})
            stopped = isinstance(result, dict) and \
                result.get("stopped") is True
            if not stopped:
                # No answer / adapter error on stop is NOT success:
                # state is unknown, escalate, never claim stopped.
                self._unknown_outcome = True
                return {"ok": False, "executed": False,
                        "decision": "red", "escalate": True,
                        "reasons": ["stop not confirmed by the "
                                    "adapter; robot state unknown, "
                                    "supervisor must verify"],
                        "result": result}
            return {"ok": True, "executed": True, "decision": "green",
                    "result": result}
        if not self.motion_enabled and self.mode not in (
                "simulation", "shadow"):
            return self._refuse("motion is off; supervisor must enable it")
        verdict = self.check(command)
        if verdict["decision"] == "red":
            return {"ok": False, "executed": False, **verdict}
        needs_confirmation = (
            self.mode == "supervised"
            or verdict["decision"] == "yellow")
        if needs_confirmation and confirmed_by != self.supervisor:
            return {"ok": False, "executed": False, "decision": "yellow",
                    "escalate": False,
                    "reasons": ["supervisor confirmation required"],
                    "warnings": verdict["warnings"]}
        if self.mode in ("simulation", "shadow") and \
                not getattr(self.adapter, "simulation", False):
            # Shadow/simulation must never move real hardware.
            self.audit.append("shadow_only", {"kind": command.kind})
            return {"ok": True, "executed": False, "decision": "green",
                    "shadow": True,
                    "note": "observed and checked; real robot not moved"}
        try:
            fresh = dict(self.adapter.telemetry())
        except Exception:
            return self._refuse("telemetry lost before execution")
        if fresh.get("estop"):
            return self._refuse("robot reports emergency stop active")
        people = verdict.get("people_nearby", True) or \
            fresh.get("people_nearby") is not False
        profile = ROBOT_CATALOG.get(fresh.get("family", ""), {})
        ceiling = profile.get("near_people_mps") if people else \
            profile.get("max_speed_mps")
        effective_speed = command.speed_mps
        if effective_speed is None:
            # Default is slow (near-people ceiling), never family max.
            effective_speed = profile.get("near_people_mps", ceiling)
        elif ceiling is not None:
            effective_speed = min(effective_speed, ceiling)
        payload = {"kind": command.kind, "target": command.target,
                   "speed_mps": effective_speed,
                   "speed_ceiling_mps": ceiling,
                   "expires_at": command.expires_at,
                   "payload_kg": command.payload_kg,
                   "idempotency_key": command.idempotency_key}
        try:
            result = self.adapter.execute(payload)
        except Exception as exc:
            self._unknown_outcome = True
            self.audit.append("unknown_outcome", {"error": str(exc)})
            return {"ok": False, "executed": False, "decision": "red",
                    "escalate": True,
                    "reasons": ["adapter error; outcome unknown, "
                                "retry blocked until verified"]}
        if command.idempotency_key:
            self._seen_keys.add(command.idempotency_key)
        if not result.get("ok", True):
            self.audit.append("adapter_refused", {"result": result})
            return {"ok": False, "executed": False, "decision": "red",
                    "escalate": True, "result": result,
                    "reasons": ["manufacturer adapter refused; its "
                                "certified safety layer has the last word"]}
        self.audit.append("executed", {"kind": command.kind,
                                       "simulation": verdict["simulation"]})
        return {"ok": True, "executed": True,
                "decision": verdict["decision"], "result": result,
                "simulation": verdict["simulation"]}

    # -- robot supervisor ----------------------------------------------
    def delegate_to(self, robot_supervisor_id: str, by: str) -> dict:
        """The named owner lets one robot supervisor confirm yellow
        commands, only in autonomous_by_exception or simulation mode."""
        if by != self.supervisor:
            return self._refuse("only the named owner can delegate")
        if self.mode not in ("autonomous_by_exception", "simulation"):
            return self._refuse(f"no delegation in {self.mode} mode")
        name = str(robot_supervisor_id or "").strip()
        if not name:
            return self._refuse("robot supervisor id required")
        self.delegate = name
        self.audit.append("delegated", {"to": name, "by": by})
        return {"ok": True, "delegate": name}

    def execute_delegated(self, command: RobotCommand, approval) -> dict:
        """Run with a robot supervisor's approval bound to this exact
        command. Red checks still never run."""
        if not self.delegate or \
                getattr(approval, "approver", None) != self.delegate:
            return self._refuse("approval is not from the delegated "
                                "robot supervisor")
        used = approval.consume(payload=command_payload(command))
        if used.status != "consumed":
            return self._refuse(f"approval not usable: {used.status}")
        self.audit.append("delegated_approval",
                          {"by": self.delegate,
                           "digest": approval.payload_digest})
        return self.execute(command, confirmed_by=self.supervisor)

    def verify_unknown_outcome(self, by: str, robot_safe: bool) -> dict:
        if by != self.supervisor:
            return self._refuse("only the supervisor can clear this")
        if not robot_safe:
            return self._refuse("robot not confirmed safe")
        self._unknown_outcome = False
        self.audit.append("unknown_outcome_cleared", {"by": by})
        return {"ok": True}

    def status(self) -> dict:
        return {"supervisor": self.supervisor, "mode": self.mode,
                "motion_enabled": self.motion_enabled,
                "estop_latched": self.estop_latched,
                "telemetry": self.adapter.telemetry(),
                "audit_events": len(self.audit.events),
                "audit_valid": self.audit.verify()}


# ------------------------------------------------------------- fleet / voice

class RobotFleet:
    """Many robots, one supervisor, one stop for the whole fleet."""

    def __init__(self, supervisor: str):
        self.supervisor = supervisor
        self.controllers: dict[str, RobotController] = {}

    def add(self, robot_id: str, controller: RobotController) -> dict:
        if controller.supervisor != self.supervisor:
            return {"ok": False,
                    "reasons": ["controller has a different supervisor"]}
        if robot_id in self.controllers:
            return {"ok": False, "reasons": ["robot_id already in fleet"]}
        self.controllers[robot_id] = controller
        return {"ok": True, "robots": sorted(self.controllers)}

    def stop_all(self, by: str = "anyone") -> dict:
        results = {rid: c.emergency_stop(by)
                   for rid, c in self.controllers.items()}
        return {"ok": all(r.get("stopped") for r in results.values()),
                "stopped": sorted(results), "results": results}

    def status(self) -> dict:
        return {rid: c.status() for rid, c in self.controllers.items()}


# "para" is "stop" in PT/ES, but in "vá para a cozinha" it means "to".
_STOP_PATTERN = (
    r"\b(?:pare|stop|detente|arr[eê]te|socorro)\b"
    r"|^\s*(?:(?:ei|rob[oô])[\s,]+)?para\b(?!\s+(?:a|o|as|os|la|l[aá]|c[aá]|"
    r"dentro|fora|cima|baixo|frente|tr[aá]s|casa|mim)\b)"
    r"|\brob[oô][\s,]+para\b|\bpara\s+(?:agora|j[aá]|tudo|o\s+rob[oô])\b"
    r"|\bpara[\s!.,]*$")

_VOICE_RULES = [
    (_STOP_PATTERN, "stop"),
    (r"\b(pause|pausa|pausar)\b", "pause"),
    (r"\b(volte|return|home|casa|base)\b", "return_home"),
    (r"\b(carregue|charge|recargue)\b", "charge"),
    (r"\b(pegue|pick|agarre|coja)\b", "pick"),
    (r"\b(solte|release|suelte)\b", "release"),
    (r"\b(vá|va|go|mova|move|ande)\b", "move_to"),
]


def parse_voice_order(text: str) -> dict:
    """Turn a spoken order into a checked command draft (PT/EN/ES).

    The draft still goes through plan -> simulate -> confirm; a voice
    order never moves a robot by itself.
    """
    lowered = str(text or "").lower()
    if re.search(r"\b(não|nao|not|no|nunca|never)\b", lowered) and \
            not re.search(_STOP_PATTERN, lowered):
        return {"ok": False, "decision": "yellow",
                "reasons": ["negated order; ask again, do not guess"]}
    if _has_forbidden(lowered):
        return {"ok": False, "decision": "red", "escalate": True,
                "reasons": ["forbidden intent in voice order"]}
    for pattern, kind in _VOICE_RULES:
        if re.search(pattern, lowered):
            return {"ok": True, "kind": kind, "heard": text,
                    "read_back": f"Understood: {kind}. Confirm before "
                                 "any movement.",
                    "needs_confirmation": kind not in ("stop", "pause")}
    return {"ok": False, "decision": "yellow",
            "reasons": ["order not understood; ask again, do not guess"]}


def ros2_command_payload(robot_id: str, command: RobotCommand) -> dict:
    """Payload a ROS 2 / MQTT / REST manufacturer adapter would receive.

    Building the payload sends nothing; transport and the certified
    safety layer belong to the manufacturer adapter.
    """
    if not isinstance(command, RobotCommand):
        return {"ok": False, "level": "red", "sent": False,
                "reasons": ["command must be a RobotCommand"],
                "execution_allowed": False}
    return {"robot_id": robot_id, "kind": command.kind,
            "target": command.target, "speed_mps": command.speed_mps,
            "payload_kg": command.payload_kg,
            "idempotency_key": command.idempotency_key,
            "expires_at": command.expires_at,
            "safety": {"supervised": True, "estop_available": True,
                       "certified_layer_owns_motion": True}}



# ---------------------------------------------------------- agriculture

AGRICULTURAL_FAMILIES = frozenset(
    k for k, v in ROBOT_CATALOG.items() if v.get("sector") == "agriculture")

FARM_TASKS = ("plant", "harvest", "weed", "spray", "monitor", "milk",
              "feed", "carry", "prune", "till")
_FIELD_TASKS = ("plant", "harvest", "weed", "spray", "till", "carry")


def agricultural_work_plan(family: str, task: str, supervisor: str = "",
                           confirmed_by: str = "", *,
                           people_nearby: bool = False,
                           child_in_field: bool = False,
                           animal_in_path: bool = False,
                           obstacle_m: float = 99.0,
                           energy_pct: float = 100.0,
                           telemetry_age_s: float = 0.0,
                           heavy_rain: bool = False,
                           inside_geofence: bool = True,
                           spraying_license: bool = False,
                           responsible_professional: str = "",
                           payload_kg: float = 0.0,
                           speed_mps: float | None = None,
                           estop: bool = False,
                           rows: int = 0, row_spacing_m: float = 0.0) -> dict:
    """Plan one supervised farm workday (jornada). Simulation only.

    Planting rows, harvesting, an autonomous tractor/combine, a farm
    humanoid, milking/feeding/greenhouse robots and spraying drones
    are planned and checked here; nothing drives a real machine.
    The named supervisor confirms each workday before any simulated
    run. Spraying is plan-only and needs a spraying licence plus a
    named responsible professional. A child in the field, a person
    near a harvester, an animal in the path, stale telemetry, low
    battery/fuel, heavy rain or leaving the geofence all stop work.
    """
    reasons: list[str] = []
    warnings: list[str] = []
    family = str(family or "").strip().lower()
    task = str(task or "").strip().lower()
    profile = ROBOT_CATALOG.get(family, {})
    if family not in AGRICULTURAL_FAMILIES:
        reasons.append(f"not an agricultural robot family: {family!r}")
    if task not in FARM_TASKS:
        reasons.append(f"unknown farm task: {task!r}")
    if not str(supervisor or "").strip():
        reasons.append("a named human supervisor is required")
    if estop:
        reasons.append("emergency stop is latched")
    if child_in_field:
        reasons.append("child in the field: total stop, supervisor "
                       "clears the area before any restart")
    if people_nearby and task == "harvest":
        reasons.append("person near the harvester: stop harvesting")
    elif people_nearby:
        warnings.append("people nearby: slow ceiling applies")
    if animal_in_path:
        reasons.append("animal in the path: stop and wait/escalate")
    for label, value in (("obstacle_m", obstacle_m),
                         ("energy_pct", energy_pct),
                         ("telemetry_age_s", telemetry_age_s),
                         ("payload_kg", payload_kg),
                         ("speed_mps", speed_mps)):
        if value is not None and (not isinstance(value, (int, float))
                                  or not math.isfinite(value)
                                  or value < 0):
            reasons.append(f"invalid {label}: {value!r}")
    if isinstance(obstacle_m, (int, float)) and obstacle_m < 0.5 \
            and task in _FIELD_TASKS:
        reasons.append("obstacle too close")
    if isinstance(energy_pct, (int, float)) and energy_pct < 20:
        reasons.append("battery/fuel below safe minimum for the workday")
    if isinstance(telemetry_age_s, (int, float)) and telemetry_age_s > 5:
        reasons.append("telemetry is stale; machine state unknown")
    if heavy_rain and task in _FIELD_TASKS:
        reasons.append("heavy rain: field work suspended")
    if not inside_geofence:
        reasons.append("route outside the field geofence")
    if task == "spray":
        if not spraying_license:
            reasons.append("spraying refused without a spraying licence")
        if not str(responsible_professional or "").strip():
            reasons.append("spraying needs a named responsible "
                           "professional (agronomist/applicator)")
        warnings.append("spraying is plan-only here; a licensed "
                        "professional owns any real application")
    if profile and isinstance(payload_kg, (int, float)) \
            and payload_kg > profile.get("payload_kg", 0):
        reasons.append("payload above family ceiling "
                       f"({profile.get('payload_kg')} kg)")
    if profile and speed_mps is not None and isinstance(
            speed_mps, (int, float)) and math.isfinite(speed_mps):
        ceiling = profile.get("near_people_mps") if people_nearby \
            else profile.get("max_speed_mps")
        if ceiling is not None and speed_mps > ceiling:
            reasons.append(f"speed {speed_mps} m/s above ceiling "
                           f"{ceiling} m/s for {family}")
    if profile.get("risk") in ("high", "critical"):
        warnings.append("high-risk family: supervisor confirms the workday")
    needs_confirmation = bool(supervisor) and confirmed_by != supervisor
    if confirmed_by and supervisor and confirmed_by != supervisor:
        reasons.append("only the named supervisor confirms the workday")
    decision = "red" if reasons else (
        "yellow" if (warnings or needs_confirmation) else "green")
    plan = []
    if not reasons:
        plan = [
            "supervisor confirms this workday (jornada) by name",
            "check geofence, people/animals clear, energy and telemetry",
            f"simulated {task} with {family} inside the geofence",
            "stop on person/animal/obstacle/rain; audit every decision",
        ]
        if task == "plant" and rows > 0:
            plan.insert(2, f"plant {rows} rows"
                           + (f" at {row_spacing_m} m spacing"
                              if row_spacing_m else "")
                           + ", row by row inside the geofence")
    return {"ok": not reasons, "decision": decision, "executed": False,
            "simulation": True, "family": family, "task": task,
            "supervisor": supervisor,
            "stopped_for_person": bool(
                child_in_field
                or (people_nearby and task == "harvest")),
            "needs_supervisor_confirmation": needs_confirmation,
            "reasons": reasons, "warnings": warnings, "plan": plan,
            "rule": "simulation/planning only; no real tractor, "
                    "harvester or robot is driven by this layer"}


# ------------------------------------------- nursery / hortifruti

NURSERY_FAMILIES = frozenset({
    "seedling_nursery_robot", "grafting_robot", "pruning_robot",
    "crop_scouting_robot", "selective_harvest_robot",
    "produce_sorting_robot", "produce_packing_robot",
    "monitored_cold_room",
})

NURSERY_TASKS = {
    "seed_tray": ("seedling_nursery_robot", "greenhouse_robot"),
    "transplant": ("seedling_nursery_robot", "greenhouse_robot"),
    "irrigate": ("seedling_nursery_robot", "greenhouse_robot"),
    "graft": ("grafting_robot",),
    "prune": ("pruning_robot", "greenhouse_robot"),
    "scout": ("crop_scouting_robot", "greenhouse_robot"),
    "selective_harvest": ("selective_harvest_robot",
                          "fruit_picking_robot"),
    "sort": ("produce_sorting_robot",),
    "pack": ("produce_packing_robot",),
    "cold_store": ("monitored_cold_room",),
}
_BLADE_TASKS = ("graft", "prune")


def nursery_horticulture_plan(family: str, task: str,
                              supervisor: str = "",
                              confirmed_by: str = "", *,
                              supervisor_present: bool = False,
                              people_nearby: bool = False,
                              child_in_nursery: bool = False,
                              estop: bool = False,
                              humidity_pct: float | None = None,
                              humidity_min_pct: float = 60.0,
                              humidity_max_pct: float = 90.0,
                              sensor_age_s: float = 0.0,
                              pest_or_disease_detected: bool = False,
                              apply_product: bool = False,
                              ripe_only: bool = True,
                              unripe_picked: int = 0,
                              rotten_detected: bool = False,
                              rotten_separated: bool = False,
                              cold_chain_broken: bool = False,
                              temperature_c: float | None = None,
                              temperature_max_c: float = 8.0,
                              tray_variety_mismatch: bool = False,
                              energy_pct: float = 100.0,
                              telemetry_age_s: float = 0.0,
                              payload_kg: float = 0.0) -> dict:
    """Plan one supervised nursery / fruit-vegetable workday.

    Seedling nursery (tray seeding, transplanting, precision
    irrigation), grafting, pruning, pest/disease scouting by image,
    selective harvest at ripeness, post-harvest sorting, packing and
    monitored cold storage -- simulation/planning only, nothing moves
    a real robot. The named supervisor confirms each workday; blade
    work (grafting/pruning) also needs the supervisor present.
    Scouting only alerts the agronomist: applying any product is
    refused here and decided by the responsible professional
    (agronomist/technician), who also owns crop management decisions.
    """
    reasons: list[str] = []
    warnings: list[str] = []
    alerts: list[str] = []
    family = str(family or "").strip().lower()
    task = str(task or "").strip().lower()
    profile = ROBOT_CATALOG.get(family, {})
    if family not in AGRICULTURAL_FAMILIES:
        reasons.append(f"not an agricultural robot family: {family!r}")
    if task not in NURSERY_TASKS:
        reasons.append(f"unknown nursery/horticulture task: {task!r}")
    elif family in AGRICULTURAL_FAMILIES and \
            family not in NURSERY_TASKS[task]:
        reasons.append(f"{family} does not do {task}; allowed: "
                       + ", ".join(NURSERY_TASKS[task]))
    if not str(supervisor or "").strip():
        reasons.append("a named human supervisor is required")
    if estop:
        reasons.append("emergency stop is latched")
    if child_in_nursery:
        reasons.append("child in the nursery: total stop, supervisor "
                       "clears the area before any restart")
    if task in _BLADE_TASKS and not supervisor_present:
        reasons.append("blade work (grafting/pruning) needs the "
                       "supervisor present")
    if people_nearby and task in _BLADE_TASKS + ("selective_harvest",):
        reasons.append("person near blade/harvest arm: stop")
    elif people_nearby:
        warnings.append("people nearby: slow ceiling applies")
    for label, value in (("humidity_pct", humidity_pct),
                         ("sensor_age_s", sensor_age_s),
                         ("temperature_c", temperature_c),
                         ("energy_pct", energy_pct),
                         ("telemetry_age_s", telemetry_age_s),
                         ("payload_kg", payload_kg),
                         ("unripe_picked", unripe_picked)):
        if value is not None and (not isinstance(value, (int, float))
                                  or isinstance(value, bool)
                                  or not math.isfinite(value)
                                  or value < 0 and label != "temperature_c"):
            reasons.append(f"invalid {label}: {value!r}")
    if humidity_pct is not None and isinstance(humidity_pct, (int, float)) \
            and math.isfinite(humidity_pct) and not (
                humidity_min_pct <= humidity_pct <= humidity_max_pct):
        warnings.append(
            f"humidity {humidity_pct}% outside the seedling range "
            f"{humidity_min_pct}-{humidity_max_pct}%")
        alerts.append("alert supervisor: sensitive seedlings outside "
                      "the humidity range; check before continuing")
    if isinstance(sensor_age_s, (int, float)) and sensor_age_s > 300:
        if task == "irrigate":
            reasons.append("irrigation refused: humidity/soil sensor "
                           "reading is stale; water by guesswork can "
                           "kill seedlings")
        else:
            warnings.append("sensor reading is stale; verify manually")
    if pest_or_disease_detected:
        alerts.append("alert the agronomist/technician: pest or disease "
                      "spotted by image; professional decides any "
                      "treatment")
        warnings.append("pest/disease detected: alert only, no product "
                        "applied by this layer")
    if apply_product:
        reasons.append("applying pesticide/product is refused here; "
                       "the responsible professional decides and owns "
                       "any application")
    if task == "selective_harvest":
        if not ripe_only:
            reasons.append("selective harvest picks ripe produce only; "
                           "unripe stays to mature")
        if isinstance(unripe_picked, (int, float)) and unripe_picked > 0:
            reasons.append("unripe produce was picked: stop and review "
                           "the ripeness setting with the supervisor")
    if rotten_detected and not rotten_separated:
        if task == "pack":
            reasons.append("rotten produce in the batch was not "
                           "separated: do not pack it")
        else:
            warnings.append("rotten produce detected: separate it "
                            "before packing")
            alerts.append("alert supervisor: rotten produce to separate")
    if cold_chain_broken:
        reasons.append("cold chain broken: stop, alert the supervisor; "
                       "people decide any discard, never the robot")
    if task == "cold_store" and temperature_c is not None and \
            isinstance(temperature_c, (int, float)) and \
            math.isfinite(temperature_c) and \
            temperature_c > temperature_max_c:
        reasons.append(
            f"cold room at {temperature_c} C above the "
            f"{temperature_max_c} C limit: cold chain at risk")
    if tray_variety_mismatch:
        reasons.append("tray variety does not match the plan: stop, "
                       "supervisor checks labels before seeding/"
                       "transplanting")
    if isinstance(energy_pct, (int, float)) and energy_pct < 20:
        reasons.append("battery below safe minimum for the workday")
    if isinstance(telemetry_age_s, (int, float)) and telemetry_age_s > 5:
        reasons.append("telemetry is stale; machine state unknown")
    if profile and isinstance(payload_kg, (int, float)) \
            and payload_kg > profile.get("payload_kg", 0):
        reasons.append("payload above family ceiling "
                       f"({profile.get('payload_kg')} kg)")
    if profile.get("risk") in ("high", "critical"):
        warnings.append("high-risk family: supervisor confirms the workday")
    needs_confirmation = bool(supervisor) and confirmed_by != supervisor
    if confirmed_by and supervisor and confirmed_by != supervisor:
        reasons.append("only the named supervisor confirms the workday")
    decision = "red" if reasons else (
        "yellow" if (warnings or needs_confirmation) else "green")
    plan = []
    if not reasons:
        plan = [
            "supervisor confirms this workday (jornada) by name",
            "check trays/labels, people clear, sensors fresh, energy",
            f"simulated {task} with {family}",
            "alert agronomist/technician on pest, disease or climate "
            "problems; never apply product from this layer",
            "stop on child/person/blade risk/cold-chain break; "
            "audit every decision",
        ]
    return {"ok": not reasons, "decision": decision, "executed": False,
            "simulation": True, "family": family, "task": task,
            "supervisor": supervisor,
            "stopped_for_person": bool(
                child_in_nursery
                or (people_nearby
                    and task in _BLADE_TASKS + ("selective_harvest",))),
            "needs_supervisor_confirmation": needs_confirmation,
            "reasons": reasons, "warnings": warnings, "alerts": alerts,
            "plan": plan,
            "rule": "simulation/planning only; no real nursery or "
                    "horticulture robot is driven by this layer; the "
                    "agronomist/technician decides product and crop "
                    "management"}


# ------------------------------------------- delivery drones (entrega)
# Delivery drones already fly for real in some places (food, goods,
# pharmacy, documents, rural areas) under local aviation regulation.
# This layer deepens the plan-only cargo_drone with useful, supervised
# flight planning: it never commands a real drone.

DRONE_DELIVERY_FAMILIES = frozenset({
    "cargo_drone", "food_delivery_drone", "pharmacy_delivery_drone",
    "document_courier_drone", "rural_delivery_drone",
    "building_delivery_drone", "drone_delivery_station",
})

# Cargo type -> families that may carry it in simulation.
DRONE_DELIVERY_CARGO = {
    "food": ("food_delivery_drone",),
    "groceries": ("food_delivery_drone", "cargo_drone",
                  "rural_delivery_drone"),
    "general_goods": ("cargo_drone", "rural_delivery_drone",
                      "building_delivery_drone"),
    "medicine": ("pharmacy_delivery_drone", "rural_delivery_drone"),
    "medical_supplies": ("pharmacy_delivery_drone",
                         "rural_delivery_drone", "cargo_drone"),
    "document": ("document_courier_drone", "cargo_drone"),
    "small_parcel": ("document_courier_drone", "cargo_drone",
                     "building_delivery_drone", "rural_delivery_drone"),
}

_DRONE_FORBIDDEN_CARGO = (
    "weapon", "arma", "explosive", "explosivo", "bomb", "bomba",
    "ammunition", "municao", "munição", "illegal", "ilegal",
    "spy", "espion",
)


def _drone_num(reasons, label, value, *, required=True):
    """Validate a numeric input; returns float or None."""
    if value is None:
        if required:
            reasons.append(f"{label} is required")
        return None
    if not isinstance(value, (int, float)) or isinstance(value, bool) \
            or not math.isfinite(value) or value < 0:
        reasons.append(f"invalid {label}: {value!r}")
        return None
    return float(value)


def drone_delivery_estimate(distance_km: float = 0.0,
                            payload_kg: float = 0.0, *,
                            drone_speed_kmh: float = 50.0,
                            human_speed_kmh: float = 20.0,
                            prep_minutes: float = 5.0,
                            handover_minutes: float = 3.0,
                            drone_range_km: float = 20.0,
                            drone_payload_limit_kg: float = 5.0,
                            weather_ok: bool = True,
                            urgent: bool = False,
                            drone_base_cost: float = 8.0,
                            drone_cost_per_km: float = 1.5,
                            human_base_cost: float = 6.0,
                            human_cost_per_km: float = 2.0) -> dict:
    """Illustrative drone-vs-human courier estimate. Simulation only.

    Time, delivery window and cost are simulated with the parameters
    given (declared illustrative, never a real price quote). The
    recommendation follows distance/payload/weather: too heavy, too
    far or bad weather goes to a human courier; urgent, light and
    in-range favours the drone; otherwise the faster option wins and
    cost breaks ties. A human supervisor still confirms any flight.
    """
    reasons: list[str] = []
    distance = _drone_num(reasons, "distance_km", distance_km)
    payload = _drone_num(reasons, "payload_kg", payload_kg)
    for label, value in (
            ("drone_speed_kmh", drone_speed_kmh),
            ("human_speed_kmh", human_speed_kmh),
            ("prep_minutes", prep_minutes),
            ("handover_minutes", handover_minutes),
            ("drone_range_km", drone_range_km),
            ("drone_payload_limit_kg", drone_payload_limit_kg),
            ("drone_base_cost", drone_base_cost),
            ("drone_cost_per_km", drone_cost_per_km),
            ("human_base_cost", human_base_cost),
            ("human_cost_per_km", human_cost_per_km)):
        _drone_num(reasons, label, value)
    if reasons:
        return {"ok": False, "decision": "red", "executed": False,
                "simulation": True, "reasons": reasons,
                "illustrative": True}
    drone_minutes = prep_minutes + handover_minutes + \
        (2 * distance / drone_speed_kmh * 60 if drone_speed_kmh else 0)
    human_minutes = prep_minutes + handover_minutes + \
        (distance / human_speed_kmh * 60 if human_speed_kmh else 0)
    drone_cost = drone_base_cost + drone_cost_per_km * 2 * distance
    human_cost = human_base_cost + human_cost_per_km * distance
    blockers = []
    if payload > drone_payload_limit_kg:
        blockers.append("payload above the drone limit")
    if 2 * distance > drone_range_km:
        blockers.append("round trip beyond the drone range")
    if not weather_ok:
        blockers.append("weather not suitable for flight")
    if blockers:
        recommendation = "human_courier"
        why = "; ".join(blockers)
    elif urgent:
        recommendation = "drone"
        why = "urgent, light and in range"
    elif drone_minutes < human_minutes:
        recommendation = "drone"
        why = "faster in this simulation"
    elif human_minutes < drone_minutes:
        recommendation = "human_courier"
        why = "human courier is faster in this simulation"
    else:
        recommendation = "drone" if drone_cost <= human_cost \
            else "human_courier"
        why = "same time; cheaper option in this simulation"
    eta = drone_minutes if recommendation == "drone" else human_minutes
    return {
        "ok": True, "decision": "yellow", "executed": False,
        "simulation": True, "illustrative": True,
        "recommendation": recommendation, "why": why,
        "drone_blockers": blockers,
        "estimated_minutes": {
            "drone_round_trip": round(drone_minutes, 1),
            "human_courier": round(human_minutes, 1)},
        "delivery_window_minutes": [round(eta, 1),
                                    round(eta * 1.3 + 5, 1)],
        "simulated_cost": {"drone": round(drone_cost, 2),
                           "human_courier": round(human_cost, 2)},
        "rule": "illustrative simulation with the parameters given; "
                "not a real price, time promise or flight order; a "
                "named supervisor confirms any real operation",
    }


def drone_delivery_plan(family: str = "food_delivery_drone",
                        cargo_type: str = "food",
                        supervisor: str = "",
                        confirmed_by: str = "", *,
                        operator_license: bool = False,
                        aircraft_registered: bool = False,
                        responsible_professional: str = "",
                        supervisor_present: bool = False,
                        area_authorized: bool = False,
                        altitude_m: float | None = None,
                        altitude_ceiling_m: float | None = None,
                        over_crowd: bool = False,
                        over_school: bool = False,
                        over_hospital: bool = False,
                        sensitive_area_authorization: bool = False,
                        wind_kmh: float = 0.0,
                        wind_limit_kmh: float = 40.0,
                        rain: bool = False,
                        battery_pct: float = 100.0,
                        battery_reserve_pct: float = 30.0,
                        estimated_battery_use_pct: float = 0.0,
                        inside_geofence: bool = True,
                        signal_loss_plan: bool = False,
                        telemetry_age_s: float = 0.0,
                        payload_kg: float = 0.0,
                        payload_longest_side_cm: float = 0.0,
                        payload_side_limit_cm: float = 60.0,
                        distance_km: float = 0.0,
                        drone_range_km: float = 20.0,
                        food_minutes_since_ready: float | None = None,
                        food_time_limit_min: float = 45.0,
                        food_temperature_c: float | None = None,
                        food_temperature_min_c: float | None = None,
                        food_temperature_max_c: float | None = None,
                        prescription_confirmed: bool = False,
                        chain_of_custody: bool = False,
                        delivery_code_verified: bool = False,
                        recipient_absent: bool = False,
                        leave_at_point_authorized: bool = False,
                        child_or_pet_at_point: bool = False,
                        landing_point_safe: bool = False,
                        landing_point_authorized: bool = False,
                        building_point_authorized: bool = False,
                        fragile_item: bool = False,
                        cargo_description: str = "",
                        estop: bool = False,
                        abort_requested: bool = False,
                        destination_latitude=None,
                        destination_longitude=None) -> dict:
    """Plan one supervised delivery-drone flight. Simulation only.

    Food (iFood-like), general goods, pharmacy/medicine with
    confirmation, urgent documents, rural/remote delivery, building
    window/balcony point and landing/pickup station -- planned and
    checked here; nothing flies a real drone. Real delivery drones
    already operate in some places under local aviation regulation:
    licence/registration of aircraft and operator, authorized area
    and a configurable altitude ceiling (the local rule is a
    parameter here, never invented), no crowd/school/hospital
    overflight without authorization, wind/rain suspension, battery
    with return reserve, geofence route, signal-loss return or
    safe-landing plan, payload weight/size limits, food time and
    temperature, medicine only with prescription confirmation and
    chain of custody, proof of delivery by code, absent recipient
    never means dropping the parcel, child/pet at the delivery
    point waits or aborts, a named supervisor confirms each flight,
    e-stop/safe abort always available, full audit of the decision.
    Recipients are handled by code only; no personal data is stored.
    """
    reasons: list[str] = []
    warnings: list[str] = []
    alerts: list[str] = []
    # Strict booleans: "false"/1/["x"] never count as authorization.
    for _name, _value in (
            ("operator_license", operator_license),
            ("aircraft_registered", aircraft_registered),
            ("supervisor_present", supervisor_present),
            ("area_authorized", area_authorized),
            ("sensitive_area_authorization",
             sensitive_area_authorization),
            ("rain", rain), ("inside_geofence", inside_geofence),
            ("signal_loss_plan", signal_loss_plan),
            ("prescription_confirmed", prescription_confirmed),
            ("chain_of_custody", chain_of_custody),
            ("delivery_code_verified", delivery_code_verified),
            ("recipient_absent", recipient_absent),
            ("leave_at_point_authorized", leave_at_point_authorized),
            ("child_or_pet_at_point", child_or_pet_at_point),
            ("landing_point_safe", landing_point_safe),
            ("landing_point_authorized", landing_point_authorized),
            ("building_point_authorized", building_point_authorized),
            ("fragile_item", fragile_item), ("estop", estop),
            ("abort_requested", abort_requested),
            ("over_crowd", over_crowd), ("over_school", over_school),
            ("over_hospital", over_hospital)):
        if not isinstance(_value, bool):
            reasons.append(f"invalid {_name}: must be an explicit "
                           "True/False, not text or a number")
    operator_license = operator_license is True
    aircraft_registered = aircraft_registered is True
    supervisor_present = supervisor_present is True
    area_authorized = area_authorized is True
    sensitive_area_authorization = sensitive_area_authorization is True
    rain = rain is True
    inside_geofence = inside_geofence is True
    signal_loss_plan = signal_loss_plan is True
    prescription_confirmed = prescription_confirmed is True
    chain_of_custody = chain_of_custody is True
    delivery_code_verified = delivery_code_verified is True
    recipient_absent = recipient_absent is True
    leave_at_point_authorized = leave_at_point_authorized is True
    child_or_pet_at_point = child_or_pet_at_point is True
    landing_point_safe = landing_point_safe is True
    landing_point_authorized = landing_point_authorized is True
    building_point_authorized = building_point_authorized is True
    fragile_item = fragile_item is True
    estop = estop is True
    abort_requested = abort_requested is True
    over_crowd = over_crowd is True
    over_school = over_school is True
    over_hospital = over_hospital is True
    family = str(family or "").strip().lower()
    cargo_type = str(cargo_type or "").strip().lower()
    profile = ROBOT_CATALOG.get(family, {})
    if family not in DRONE_DELIVERY_FAMILIES:
        reasons.append(f"not a delivery-drone family: {family!r}")
    if cargo_type not in DRONE_DELIVERY_CARGO:
        reasons.append(f"unknown cargo type: {cargo_type!r}")
    elif family in DRONE_DELIVERY_FAMILIES and \
            family not in DRONE_DELIVERY_CARGO[cargo_type] and \
            family != "drone_delivery_station":
        reasons.append(f"{family} does not carry {cargo_type}; "
                       "allowed: "
                       + ", ".join(DRONE_DELIVERY_CARGO[cargo_type]))
    if destination_latitude is not None or \
            destination_longitude is not None:
        from automation_decision import validate_coordinates
        _coords = validate_coordinates(destination_latitude,
                                       destination_longitude)
        if _coords["level"] == "red":
            reasons.extend(_coords["reasons"])
        elif _coords["level"] == "yellow":
            warnings.extend(_coords["reasons"])
    description = str(cargo_description or "").lower()
    if any(word in description for word in _DRONE_FORBIDDEN_CARGO) or \
            _has_forbidden(description):
        reasons.append("refused cargo: weapons/explosives/illegal "
                       "goods are never drone delivery here")
    if not str(supervisor or "").strip():
        reasons.append("a named human supervisor is required")
    if estop:
        reasons.append("emergency stop is latched")
    if abort_requested:
        reasons.append("safe abort requested: return/land at the "
                       "planned safe point, supervisor decides next")
        alerts.append("alert supervisor: flight aborted safely in "
                      "simulation; parcel stays sealed on board")
    if not operator_license:
        reasons.append("licensed/registered operator required; "
                       "no licence, no flight plan")
    if not aircraft_registered:
        reasons.append("aircraft registration required; an "
                       "unregistered drone does not fly here")
    if not str(responsible_professional or "").strip():
        reasons.append("a named responsible professional/operator "
                       "is required")
    if not supervisor_present:
        reasons.append("the supervisor/operator must be present "
                       "for the flight")
    if not area_authorized:
        reasons.append("flight area not authorized; only authorized "
                       "areas/corridors are planned")
    altitude = _drone_num(reasons, "altitude_m", altitude_m,
                          required=False)
    ceiling = _drone_num(reasons, "altitude_ceiling_m",
                         altitude_ceiling_m, required=False)
    if ceiling is None and not any(
            "altitude_ceiling_m" in r for r in reasons):
        warnings.append("altitude ceiling not configured: set the "
                        "local regulation ceiling as a parameter "
                        "before any real operation")
    if altitude is not None and ceiling is not None \
            and altitude > ceiling:
        reasons.append(f"planned altitude {altitude} m above the "
                       f"configured ceiling {ceiling} m")
    sensitive = [name for name, flag in (
        ("crowd", over_crowd), ("school", over_school),
        ("hospital", over_hospital)) if flag]
    if sensitive and not sensitive_area_authorization:
        reasons.append("overflight of " + "/".join(sensitive)
                       + " without authorization is refused; "
                       "re-route or obtain authorization")
    elif sensitive:
        warnings.append("authorized sensitive-area overflight ("
                        + "/".join(sensitive)
                        + "): extra care, supervisor watches")
    wind = _drone_num(reasons, "wind_kmh", wind_kmh)
    wind_limit = _drone_num(reasons, "wind_limit_kmh", wind_limit_kmh)
    if wind is not None and wind_limit is not None \
            and wind > wind_limit:
        reasons.append(f"wind {wind} km/h above the configured "
                       f"limit {wind_limit} km/h: flight suspended")
    if rain:
        reasons.append("rain: delivery flight suspended; use a "
                       "human courier or wait")
    battery = _drone_num(reasons, "battery_pct", battery_pct)
    reserve = _drone_num(reasons, "battery_reserve_pct",
                         battery_reserve_pct)
    use = _drone_num(reasons, "estimated_battery_use_pct",
                     estimated_battery_use_pct)
    for label, pct in (("battery_pct", battery),
                       ("battery_reserve_pct", reserve),
                       ("estimated_battery_use_pct", use)):
        if pct is not None and pct > 100:
            reasons.append(f"invalid {label}: {pct:g}% is above "
                           "100%; a percentage cannot exceed 100")
    if None not in (battery, reserve, use) \
            and battery - use < reserve:
        reasons.append("battery would land below the return "
                       f"reserve ({reserve}%): charge/swap first")
    if not inside_geofence:
        reasons.append("route outside the authorized geofence")
    if not signal_loss_plan:
        reasons.append("no signal-loss plan: return-to-home or "
                       "planned safe landing must be set before "
                       "any flight")
    telemetry = _drone_num(reasons, "telemetry_age_s",
                           telemetry_age_s)
    if telemetry is not None and telemetry > 5:
        reasons.append("telemetry is stale; aircraft state unknown")
    payload = _drone_num(reasons, "payload_kg", payload_kg)
    if profile and payload is not None \
            and payload > profile.get("payload_kg", 0):
        reasons.append("payload above family ceiling "
                       f"({profile.get('payload_kg')} kg)")
    side = _drone_num(reasons, "payload_longest_side_cm",
                      payload_longest_side_cm)
    side_limit = _drone_num(reasons, "payload_side_limit_cm",
                            payload_side_limit_cm)
    if None not in (side, side_limit) and side > side_limit:
        reasons.append("parcel too large for the cargo box "
                       f"({side} cm > {side_limit} cm)")
    distance = _drone_num(reasons, "distance_km", distance_km)
    drone_range = _drone_num(reasons, "drone_range_km",
                             drone_range_km)
    if None not in (distance, drone_range) \
            and 2 * distance > drone_range:
        reasons.append("round trip beyond the configured drone "
                       "range; use a closer station or a human "
                       "courier")
    if cargo_type in ("food", "groceries"):
        ready = _drone_num(reasons, "food_minutes_since_ready",
                           food_minutes_since_ready, required=False)
        limit = _drone_num(reasons, "food_time_limit_min",
                           food_time_limit_min)
        if ready is not None and limit is not None and ready > limit:
            reasons.append("food waited too long since ready "
                           f"({ready} min > {limit} min): do not "
                           "deliver; kitchen/supervisor decides")
        temp = _drone_num(reasons, "food_temperature_c",
                          food_temperature_c, required=False)
        if temp is not None and food_temperature_min_c is not None \
                and temp < food_temperature_min_c:
            reasons.append("food below the safe temperature range; "
                           "do not deliver, supervisor decides")
        if temp is not None and food_temperature_max_c is not None \
                and temp > food_temperature_max_c:
            reasons.append("food above the safe temperature range; "
                           "do not deliver, supervisor decides")
        if temp is None:
            warnings.append("food temperature not declared: check "
                            "the insulated box before dispatch")
    if cargo_type in ("medicine", "medical_supplies"):
        if not prescription_confirmed:
            reasons.append("medicine only with prescription/"
                           "pharmacy confirmation; never guess or "
                           "substitute")
        if not chain_of_custody:
            reasons.append("medicine needs a sealed chain of "
                           "custody (pharmacy -> drone -> recipient "
                           "code); no custody, no flight")
    if family == "building_delivery_drone" \
            and not building_point_authorized:
        reasons.append("building window/balcony point not "
                       "authorized by the resident/building; use "
                       "a ground landing/pickup point instead")
    if not landing_point_safe:
        reasons.append("delivery/landing point not confirmed safe "
                       "(clear, flat, away from people/pets)")
    if not landing_point_authorized:
        reasons.append("delivery/landing point not authorized by "
                       "the recipient/building/landowner")
    if child_or_pet_at_point:
        reasons.append("child or pet at the delivery point: wait "
                       "at a safe distance or abort; never descend "
                       "or release the parcel")
        alerts.append("alert supervisor/recipient: clear the "
                      "delivery point; drone holds or returns")
    if recipient_absent and not leave_at_point_authorized:
        reasons.append("recipient absent and no authorization to "
                       "leave it at the point: never drop/leave "
                       "the parcel; return or use a pickup station")
    elif recipient_absent:
        warnings.append("recipient absent but leaving at the "
                        "authorized point is allowed: proof by "
                        "code/parcel-only photo, no personal data")
    if delivery_code_verified is not True:
        # Red block, not a warning: omitted/False/anything but an
        # explicit True means the recipient code was not verified,
        # so the parcel is never released.
        reasons.append("delivery code not verified: red block, the "
                       "parcel is never released without the "
                       "recipient code verified")
    if fragile_item:
        warnings.append("fragile parcel: padded box, gentle "
                        "descent/release, confirm by code")
    if profile.get("risk") in ("high", "critical"):
        warnings.append("high-risk flight: supervisor confirms "
                        "each flight by name")
    needs_confirmation = bool(supervisor) and \
        confirmed_by != supervisor
    if confirmed_by and supervisor and confirmed_by != supervisor:
        reasons.append("only the named supervisor confirms the flight")
    decision = "red" if reasons else (
        "yellow" if (warnings or needs_confirmation) else "green")
    plan = []
    audit = []
    if not reasons:
        plan = [
            "supervisor confirms this flight by name; licensed "
            "operator and registered aircraft checked",
            "check authorized area/geofence, altitude ceiling, "
            "weather, battery with return reserve, telemetry, "
            "signal-loss return/safe-landing plan",
            f"simulated {cargo_type} delivery with {family} "
            "inside the geofence",
            "hold/abort on crowd, child/pet at the point, weather "
            "change or signal loss; safe abort always available",
            "proof of delivery by recipient code (parcel-only "
            "photo if used); never expose recipient name, "
            "address, phone or document data",
            "audit every decision: who confirmed, cargo type, "
            "route, battery, result",
        ]
        audit = [
            {"event": "flight_plan_checked", "family": family,
             "cargo_type": cargo_type, "supervisor": supervisor,
             "decision": decision},
            {"event": "simulation_only", "executed": False,
             "note": "no real drone was commanded"},
        ]
    return {"ok": not reasons, "decision": decision,
            "executed": False, "simulation": True,
            "plan_only": True, "family": family,
            "cargo_type": cargo_type, "supervisor": supervisor,
            "stopped_for_person": bool(child_or_pet_at_point),
            "needs_supervisor_confirmation": needs_confirmation,
            "reasons": reasons, "warnings": warnings,
            "alerts": alerts, "plan": plan, "audit": audit,
            "rule": "simulation/planning only; no real drone is "
                    "flown by this layer; licence, manufacturer "
                    "and a named responsible operator own any "
                    "real flight"}


def drone_delivery_queue(orders: list | None = None) -> dict:
    """Order a simulated delivery queue. Nothing is dispatched.

    Orders are dicts with a code-only ``order_id``, ``cargo_type``,
    ``distance_km``, ``payload_kg``, ``ready_minutes_ago`` and
    optional ``urgent``. Medicine and urgent documents go first,
    then food by waiting time (it spoils), then the rest by
    distance. Each order gets the illustrative drone-vs-human
    estimate; the supervisor confirms the queue before anything
    real happens.
    """
    orders = list(orders or [])
    reasons: list[str] = []
    prepared = []
    for index, order in enumerate(orders):
        if not isinstance(order, dict):
            reasons.append(f"order {index} is not a dict")
            continue
        cargo_type = str(order.get("cargo_type") or "").lower()
        if cargo_type not in DRONE_DELIVERY_CARGO:
            reasons.append(f"order {index}: unknown cargo type "
                           f"{cargo_type!r}")
            continue
        estimate = drone_delivery_estimate(
            order.get("distance_km", 0.0),
            order.get("payload_kg", 0.0),
            weather_ok=bool(order.get("weather_ok", True)),
            urgent=bool(order.get("urgent", False)))
        if not estimate["ok"]:
            reasons.extend(f"order {index}: {r}"
                           for r in estimate["reasons"])
            continue
        if cargo_type in ("medicine", "medical_supplies"):
            rank = 0
        elif order.get("urgent") or cargo_type == "document":
            rank = 1
        elif cargo_type in ("food", "groceries"):
            rank = 2
        else:
            rank = 3
        prepared.append({
            "order_id": str(order.get("order_id") or f"order-{index}"),
            "cargo_type": cargo_type, "rank": rank,
            "ready_minutes_ago": order.get("ready_minutes_ago", 0),
            "distance_km": order.get("distance_km", 0.0),
            "recommendation": estimate["recommendation"],
            "delivery_window_minutes":
                estimate["delivery_window_minutes"],
            "simulated_cost": estimate["simulated_cost"],
        })
    prepared.sort(key=lambda o: (
        o["rank"],
        -(o["ready_minutes_ago"]
          if isinstance(o["ready_minutes_ago"], (int, float))
          and not isinstance(o["ready_minutes_ago"], bool) else 0),
        o["distance_km"]
        if isinstance(o["distance_km"], (int, float))
        and not isinstance(o["distance_km"], bool) else 0))
    for position, order in enumerate(prepared, start=1):
        order["queue_position"] = position
    return {"ok": not reasons,
            "decision": "red" if reasons else "yellow",
            "executed": False, "simulation": True,
            "illustrative": True, "queue": prepared,
            "reasons": reasons,
            "rule": "simulated queue only; nothing is dispatched; "
                    "a named supervisor confirms the queue and "
                    "each flight"}


def robot_control_report() -> dict:
    """Honest state: what this layer does and what still needs hardware."""
    return {
        "ok": True,
        "families_covered": len(ROBOT_CATALOG),
        "does_now": [
            "catalog of the robot families that exist in the world, "
            "with speed/payload ceilings and safety standards",
            "order -> plan -> simulate -> safety check -> supervisor "
            "confirmation -> manufacturer adapter -> audit",
            "motion off by default, named supervisor, latched "
            "emergency stop anyone can press",
            "geofence, people-nearby slow ceiling, battery and "
            "obstacle gates, stale-telemetry refusal",
            "idempotency, command expiry, unknown-outcome retry block",
            "simulation, shadow, supervised and autonomous-by-"
            "exception modes; fleet-wide stop",
            "voice orders in PT/EN/ES as checked drafts, never "
            "direct motion",
            "agricultural families (autonomous tractor/combine, "
            "planter, weeding and fruit-picking robots, farm "
            "humanoid, milking/feeding/greenhouse robots, spraying "
            "drone) with supervised workday plans",
            "robots working in varied professions: 126 profession "
            "families across 37 professions (construction, cleaning, "
            "kitchen, retail, logistics, health, education, office, "
            "industry, energy, water, mining, port, airport, hotel, "
            "beauty, security/rescue, fishing, forest, laboratory, "
            "museum, sport, media, funeral admin, pet care, "
            "sanitation workers/garis, postal workers/correios, "
            "e-commerce delivery and delivery drones) with "
            "supervised workday plans; "
            "dangerous tasks refused or plan-only with a responsible "
            "professional",
            "seedling nursery and fruit/vegetable robots (tray "
            "seeding/transplanting/precision irrigation, grafting, "
            "pruning, pest/disease scouting alert-only, selective "
            "harvest, sorting, packing, monitored cold room) with "
            "supervised workday plans; product decisions stay with "
            "the agronomist/technician",
            "delivery drones (food, general goods, pharmacy with "
            "confirmation, urgent documents, rural/remote, building "
            "window/balcony point, landing/pickup station) with "
            "supervised flight plans: licence/registration, "
            "authorized area and configurable altitude ceiling, "
            "no crowd/school/hospital overflight without "
            "authorization, weather and battery-return-reserve "
            "gates, geofence, signal-loss return/safe-landing plan, "
            "proof of delivery by code and full audit; estimates "
            "and order queue are illustrative simulation only",
        ],
        "needs_manufacturer_or_professional": [
            "the certified safety layer and real motor control",
            "drivers/firmware for each specific robot model",
            "site risk assessment, certification and insurance",
            "supervised pilot on real hardware before expansion",
        ],
        "never": ["weapons, war, mass destruction",
                  "overriding emergency stop or safety sensors",
                  "direct control of surgical/medical/space robots"],
    }
