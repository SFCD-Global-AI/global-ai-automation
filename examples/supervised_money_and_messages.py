"""Pagamentos e mensagens supervisionados — só simulação / simulation only.

Run: python examples/supervised_money_and_messages.py
Nada é pago nem enviado: dry_run=True e o handler falha se for chamado.
Nothing is paid or sent: dry_run=True and the handler fails if called.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import automation_toolkit as tk


def _never(action):  # tripwire: simulation must never execute
    raise AssertionError("handler must not run in simulation: %r" % (action,))


NEVER = {"default": _never}


def payment_example() -> dict:
    """Pagamento aprovado simula; sem aprovação humana, bloqueia."""
    payment = {"id": "p1", "payer": "acc1", "payee": "loja", "amount": 100,
               "currency": "BRL", "method": "transfer", "requested_by": "ana"}
    account = [{"id": "acc1", "balance": 1000, "currency": "BRL",
                "daily_limit": 500}]
    approved = tk.authorize_supervised_payments(
        [payment], account, NEVER, approvals={"p1": {"approved_by": "bob",
                          "payload_hash": tk.payment_approval_hash(payment)}},
        dry_run=True, now=1000)
    without = tk.authorize_supervised_payments(
        [payment], account, NEVER, dry_run=True, now=1000)
    assert approved.status == "simulated" and approved.completed_ids == ()
    assert without.status == "blocked"
    return {"approved": approved.status,
            "without_human_approval": without.status,
            "audit_verified": approved.audit_verified}


def notification_example() -> dict:
    """Mensagem com consentimento simula; quem saiu da lista não recebe."""
    message = {"id": "m1", "recipient": "ana@example.com", "channel": "email",
               "subject": "Oi", "body": "Ola {name}",
               "variables": {"name": "Ana"}, "requested_by": "bob",
               "transactional": True}
    consent = [{"recipient": "ana@example.com", "channel": "email",
                "status": "opted_in", "updated_at": 900}]
    ok = tk.dispatch_supervised_notifications(
        [message], consent, (), NEVER, approvals={"m1": "carol"},
        dry_run=True, now=1000, quiet_hours=None)
    opted_out = tk.dispatch_supervised_notifications(
        [{**message, "marketing": True, "transactional": False}],
        [{**consent[0], "status": "opted_out"}], (), NEVER,
        dry_run=True, now=1000, quiet_hours=None)
    assert ok.status == "simulated" and ok.sent_ids == ()
    assert opted_out.status == "suppressed"
    return {"with_consent": ok.status, "opted_out": opted_out.status,
            "audit_verified": ok.audit_verified}


def main() -> dict:
    results = {"payment": payment_example(),
               "notification": notification_example()}
    print("SIMULAÇÃO / SIMULATION ONLY — nada pago, nada enviado.")
    for name, result in results.items():
        print(name, result)
    return results


if __name__ == "__main__":
    main()
