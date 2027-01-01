# Bike kitchens testable categories

Grand queue increment 103, v3.1792.0. Plan/simulation only, experimental; nothing real has run this.

Bike intake, fault-note, parts and workstand-queue labels apart from admin labels; never certifies brake safety, repairs e-bike batteries or welds frames.

Domains `bike_workshop` and `bike_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: certify_brake_safety, repair_e_bike_battery, weld_frames, test_ride_in_traffic.

CLI: `automation-toolkit bike-kitchens` · Module: `automation_bike_kitchens.py` · Example: `examples/bike_kitchens_demo.py`
