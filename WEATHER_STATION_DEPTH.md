# Weather station depth (plan/simulation)

Grand queue increment 408, v3.2097.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `weather_station_depth_work` and `weather_station_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_weather_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real weather station system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never issue official warnings, climb masts or repair electrical systems.

CLI: `automation-toolkit weather-station-depth`. Example: `examples/weather_station_depth_demo.py`.

Scenarios:
- Weather station Intake Labels (weather_station_depth_work)
- Weather station Wayfinding Labels (weather_station_depth_work)
- Weather station Queue Labels (weather_station_depth_work)
- Weather station Stock Labels (weather_station_depth_work)
- Weather station Accessibility Labels (weather_station_depth_work)
- Weather station Activity Labels (weather_station_depth_work)
- Weather station Maintenance Labels (weather_station_depth_admin)
- Weather station Lost Property Labels (weather_station_depth_admin)
- Weather station Incident Labels (weather_station_depth_admin)
- Weather station Event Labels (weather_station_depth_admin)
- Weather station Volunteer Labels (weather_station_depth_admin)
- Weather station Handover Labels (weather_station_depth_admin)
