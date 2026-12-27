"""Runnable examples per sector. Run: python examples/sector_examples.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import automation_toolkit as tk

print("HOME:", tk.home_robot_plan(["vacuum", "tidy"], "Owner")["tasks"])
print("LAUNDRY:", tk.laundry_robot_plan(
    [{"color": "white", "fabric": "cotton", "kg": 4}], "Owner")["total_kg"])
print("MARKET:", tk.expiry_triage(
    [{"name": "milk", "expires": "2026-12-26", "cold_chain_ok": True}]))
print("HOSPITAL:", tk.general_service_robot_plan(
    "hospital", ["deliver supplies"], "Nurse Ana")["guardrails"])
print("FACTORY:", tk.general_service_robot_plan(
    "factory", ["inspect line"], "Carlos")["guardrails"])
print("UTILITY:", tk.electrical_utility_robot_plan(
    "inspect feeder", "Ana", "Carlos")["human_only"])
print("CONSTRUCTION:", tk.bricklaying_robot_plan(50, "Ana")["bricks"])
print("BANK:", tk.bank_security_checklist()["checklist"]["items"][:2])
print("QUANTUM:", tk.quantum_readiness_plan(
    [{"name": "vpn", "crypto": "RSA", "data_lifetime_years": 20}]))
print("GLOBAL:", tk.emergency_numbers("BR"))
print("AI:", tk.ai_capability_card("Helper", ["plan"], ["pay"], ["send"]))

# Every sector in the one-button app, same guardrails everywhere:
import automation_app
for name in sorted(automation_app.SECTORS):
    info = automation_app.handle("sector", {"sector": name})
    print("SECTOR", name, "-", info["summary"])
print("STATUS:", automation_app.status())
