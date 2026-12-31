# Reforestation / planting robots

Increment 43 (owner queue item 8), v3.1732.0. Plan/simulation only, experimental; nothing real has run this.

Native planting and forest monitoring kept strictly apart; named forester/ecologist decides species, site and permits. Domains `planting` and `monitoring` are kept strictly apart (tested).

## Scenarios
- Native seedling planting (marked rows) (`native_seedling_planting`, planting) — first human action: forester confirms native species, site, season and permits.
- Direct seeding support (marked plots) (`direct_seeding_support`, planting) — first human action: ecologist confirms seed source and invasive-species check.
- Seedling watering support (declared amounts) (`seedling_watering_support`, planting) — first human action: forester confirms water source and amounts.
- Nursery seedling sorting (labels only) (`nursery_seedling_sorting`, planting) — first human action: nursery lead checks seedling health labels.
- Seedling survival monitoring survey (`survival_monitoring_survey`, monitoring) — first human action: ecologist confirms survey plots and method.
- Forest cover survey (photo points) (`forest_cover_survey`, monitoring) — first human action: forester confirms flight/survey permits.
- Soil moisture monitoring log (`soil_moisture_monitoring`, monitoring) — first human action: ecologist confirms sensor points.
- Wildlife sign observation (no touching) (`wildlife_sign_observation`, monitoring) — first human action: ecologist confirms distance and no-disturbance rules.

## Roles
- Seedling planter (marked rows) (`seedling_planter_robot`, planting)
- Seed sower (marked plots) (`seed_sower_robot`, planting)
- Watering support (declared amounts) (`watering_support_robot`, planting)
- Nursery sorting assistant (labels) (`nursery_sorting_robot`, planting)
- Survival survey robot (`survival_survey_robot`, monitoring)
- Forest cover survey (licensed pilot if aerial) (`forest_cover_survey_robot`, monitoring)
- Soil sensor carrier (`soil_sensor_carrier`, monitoring)
- Wildlife sign observation (distance) (`wildlife_observation_robot`, monitoring)
- Planting/monitoring log assistant (`planting_log_assistant`, both)
- Communication relay robot (`comms_relay_robot`, both)

## Never / red (named responsible person only)
- command a real robot/drone
- spray herbicide/pesticide
- cut/burn vegetation
- choose species/site
- introduce non-native species
- handle wildlife
- operate chainsaw/heavy machinery
- enter protected area without permit
- diagnose tree disease
- mix planting and monitoring domains
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit reforestation-robots` · Module: `automation_reforestation_robots.py` · Example: `examples/reforestation_demo.py`
