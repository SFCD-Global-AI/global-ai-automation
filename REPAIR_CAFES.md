# Repair cafes testable categories

Grand queue increment 102, v3.1791.0. Plan/simulation only, experimental; nothing real has run this.

Item intake, fault-note, queue and parts labels apart from admin labels; never repairs mains-electrical or gas items, certifies safety or opens sealed batteries.

Domains `repair_intake` and `repair_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: repair_mains_electrical, repair_gas_appliances, certify_repair_safety, open_sealed_batteries.

CLI: `automation-toolkit repair-cafes` · Module: `automation_repair_cafes.py` · Example: `examples/repair_cafes_demo.py`
