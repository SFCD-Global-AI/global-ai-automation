# Condominiums and street markets (plan/simulation)

Grand queue increment 111, v3.1800.0. Plan/simulation only, experimental; nothing real has run this.

Condominium service labels apart from street-market admin labels; never evicts, cuts utilities, decides licences or repairs gas/electrics.

Domains `condo_service` and `market_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: evict_resident, cut_utilities, decide_market_licence, repair_gas_electrics.

CLI: `automation-toolkit condominiums-street-markets` · Module: `automation_condominiums_street_markets.py` · Example: `examples/condominiums_street_markets_demo.py`
