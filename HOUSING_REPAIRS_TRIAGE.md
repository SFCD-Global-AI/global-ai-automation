# Housing repairs triage testable categories

Grand queue increment 90, v3.1779.0. Plan/simulation only, experimental; nothing real has run this.

Repair intake, urgency labels, photo-label log and landlord message drafts apart from trades scheduling labels; never repairs gas/electrical/structural, enters homes or decides eviction.

Domains `repair_intake` and `trades_scheduling` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: repair_gas_electrical, structural_repair, enter_home_alone, decide_eviction.

CLI: `automation-toolkit housing-repairs-triage` · Module: `automation_housing_repairs_triage.py` · Example: `examples/housing_repairs_triage_demo.py`
