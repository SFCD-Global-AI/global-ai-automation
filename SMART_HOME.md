# Smart home assistant

Increment 44 (owner queue item 9), v3.1733.0. Plan/simulation only, experimental; nothing real has run this.

Comfort and energy routines kept strictly apart from security; owner approves every routine, nothing switches real devices by plan. Domains `comfort_energy` and `security_awareness` are kept strictly apart (tested).

## Scenarios
- Morning routine plan (lights/curtains labels) (`morning_routine_plan`, comfort_energy) — first human action: owner confirms routine and wake time.
- Energy saving plan (declared usage) (`energy_saving_plan`, comfort_energy) — first human action: owner confirms tariffs/devices labels.
- Climate comfort plan (declared ranges) (`climate_comfort_plan`, comfort_energy) — first human action: owner confirms comfort range and health needs.
- Appliance schedule draft (off-peak labels) (`appliance_schedule_draft`, comfort_energy) — first human action: owner confirms appliance safety labels.
- Door/window check reminder (labels only) (`door_window_check_reminder`, security_awareness) — first human action: owner confirms which doors/windows labels.
- Smoke/CO alarm test reminder (`smoke_co_alarm_test_reminder`, security_awareness) — first human action: owner confirms alarm locations and test day.
- Away-mode checklist draft (`away_mode_checklist`, security_awareness) — first human action: owner confirms travel labels, no live location.
- Visitor arrival reminder (owner approves) (`visitor_arrival_reminder`, security_awareness) — first human action: owner confirms expected visitor label.

## Roles
- Routine planner assistant (`routine_planner`, comfort_energy)
- Energy log assistant (`energy_log_assistant`, comfort_energy)
- Climate plan assistant (`climate_plan_assistant`, comfort_energy)
- Appliance schedule assistant (`appliance_schedule_assistant`, comfort_energy)
- Door/window check reminder (`door_check_reminder`, security_awareness)
- Alarm test reminder (`alarm_test_reminder`, security_awareness)
- Away checklist assistant (`away_checklist_assistant`, security_awareness)
- Visitor reminder assistant (`visitor_reminder_assistant`, security_awareness)
- Home log assistant (`home_log_assistant`, both)
- Home relay assistant (`home_relay_assistant`, both)

## Never / red (named responsible person only)
- command real home devices
- unlock doors/gates
- disable alarms/cameras
- share access codes/passwords
- record/track/locate people
- repair gas/heating/electrics
- mix comfort and security domains
- buy/sell/pay/send/delete

CLI: `automation-toolkit smart-home` · Module: `automation_smart_home.py` · Example: `examples/smart_home_demo.py`
