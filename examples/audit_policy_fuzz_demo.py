"""Demo: tamper-evident audit + owner policy + fuzz (offline)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import automation_audit_policy_fuzz as trust

POLICY = """owner: Maria
supervisor: Joao
allow: reminders, shopping_list
ask_first: send_message
never: delete_files
max_spend: 0
language: pt
"""

if __name__ == "__main__":
    chain = trust.AuditChain()
    chain.append(actor="owner", action="reminder", decision="green",
                 timestamp="2026-12-30T19:30:00-03:00")
    chain.append(actor="owner", action="spend", decision="yellow",
                 timestamp="2026-12-30T19:31:00-03:00")
    tampered = chain.entries
    tampered[0]["detail"] = "edited later"
    print(json.dumps({
        "checkpoint": chain.checkpoint(),
        "verify_ok": chain.verify(chain.checkpoint())["ok"],
        "tamper_detected": not trust.verify_entries(tampered)["ok"],
        "policy_reminder": trust.simulate_policy(POLICY, "reminders"),
        "policy_spend": trust.simulate_policy(POLICY, "spend",
                                              amount=10),
        "policy_weapons": trust.simulate_policy(
            "allow: weapons", "weapons"),
        "fuzz": trust.run_fuzz_campaign(seed=20261230, cases=200),
    }, ensure_ascii=False, indent=2))
