# Community transport testable categories

Grand queue increment 104, v3.1793.0. Plan/simulation only, experimental; nothing real has run this.

Trip-request, pickup-area, accessibility-need and reminder labels apart from admin labels, consent first; never drives passengers, decides route safety or tracks people.

Domains `transport_booking` and `transport_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: drive_passengers, decide_route_safety, repair_vehicle_brakes, track_passengers.

CLI: `automation-toolkit community-transport` · Module: `automation_community_transport.py` · Example: `examples/community_transport_demo.py`
