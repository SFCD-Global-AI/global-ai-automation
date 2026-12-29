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
        if callable(clear):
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
        telemetry = self.adapter.telemetry()
        family = telemetry.get("family", "")
        profile = ROBOT_CATALOG.get(family, {})
        if not profile:
            reasons.append(f"unknown robot family: {family!r} "
                           "(unknown = unsafe)")
        if telemetry.get("estop"):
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
        if forbidden_fields & set(command.target or {}):
            reasons.append("forbidden override field in target")
        if command.kind == "custom_task" and self.mode not in (
                "simulation", "shadow"):
            reasons.append("custom_task is simulation/shadow only; "
                           "real robots need typed commands")

        text = f"{command.kind} {command.note}".lower()
        if any(word in text for word in FORBIDDEN_INTENTS):
            reasons.append("forbidden intent: weapons/attack/spying/"
                           "disabling safety are never allowed")
        if command.kind not in COMMAND_KINDS:
            reasons.append(f"unknown command kind: {command.kind}")
        if self.estop_latched:
            reasons.append("emergency stop is latched")
        if self._unknown_outcome:
            reasons.append("previous outcome unknown; verify before retry")
        if command.expires_at and time.time() > command.expires_at:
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
        if speed is not None:
            ceiling = profile.get("near_people_mps") \
                if telemetry.get("people_nearby") \
                else profile.get("max_speed_mps")
            if ceiling is not None and speed > ceiling:
                reasons.append(
                    f"speed {speed} m/s above ceiling {ceiling} m/s "
                    f"for {family}")
        payload = max(command.payload_kg,
                      _safe_float(telemetry.get("payload_kg"), 0))
        if profile.get("payload_kg") is not None and \
                payload > profile["payload_kg"]:
            reasons.append("payload above family ceiling")
        if self.geofence and command.kind in (
                "move_to", "follow_path", "dock", "return_home"):
            tx = _safe_float(command.target.get("x", telemetry.get("x", 0)), None)
            ty = _safe_float(command.target.get("y", telemetry.get("y", 0)), None)
            if tx is None or ty is None:
                reasons.append("malformed target coordinates")
            elif not _point_in_polygon(tx, ty, self.geofence):
                reasons.append("target outside the geofence")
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

        decision = "red" if reasons else ("yellow" if warnings else "green")
        result = {"ok": not reasons, "decision": decision,
                  "reasons": reasons, "warnings": warnings,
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
        profile = ROBOT_CATALOG.get(
            self.adapter.telemetry().get("family", ""), {})
        ceiling = profile.get("near_people_mps") if \
            self.adapter.telemetry().get("people_nearby") else \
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


_VOICE_RULES = [
    (r"\b(pare|stop|para|detente|arrête)\b", "stop"),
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
            not re.search(r"\b(pare|stop|para)\b", lowered):
        return {"ok": False, "decision": "yellow",
                "reasons": ["negated order; ask again, do not guess"]}
    if any(word in lowered for word in FORBIDDEN_INTENTS):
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
            "needs_supervisor_confirmation": needs_confirmation,
            "reasons": reasons, "warnings": warnings, "alerts": alerts,
            "plan": plan,
            "rule": "simulation/planning only; no real nursery or "
                    "horticulture robot is driven by this layer; the "
                    "agronomist/technician decides product and crop "
                    "management"}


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
            "seedling nursery and fruit/vegetable robots (tray "
            "seeding/transplanting/precision irrigation, grafting, "
            "pruning, pest/disease scouting alert-only, selective "
            "harvest, sorting, packing, monitored cold room) with "
            "supervised workday plans; product decisions stay with "
            "the agronomist/technician",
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
