"""Capacidade, acesso, batch, reconciliação e conflitos — só simulação.

Run: python examples/supervised_operations.py
Nada é reservado, liberado, aplicado ou apagado: dry_run=True e o
handler falha se for chamado. / Nothing is reserved, granted, applied
or deleted: dry_run=True and the handler fails if called.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import automation_toolkit as tk


def _never(action):  # tripwire: simulation must never execute
    raise AssertionError("handler must not run in simulation: %r" % (action,))


NEVER = {"default": _never}


def capacity_example() -> dict:
    """Reservar parte do total simula; pedir mais que o total bloqueia."""
    pool = [{"id": "cpu", "resource": "cpu", "capacity": 100, "unit": "vcpu",
             "cost_per_unit": 1, "environment": "staging"}]
    request = {"id": "c1", "pool_id": "cpu", "quantity": 10,
               "starts_at": 1000, "ends_at": 4600, "requested_by": "ana",
               "purpose": "carga planejada"}
    ok = tk.reserve_supervised_capacity(
        [request], pool, (), NEVER, dry_run=True, now=1000)
    too_much = tk.reserve_supervised_capacity(
        [{**request, "quantity": 101}], pool, (), NEVER,
        dry_run=True, now=1000)
    assert ok.status == "simulated" and ok.reserved_ids == ()
    assert too_much.status == "blocked"
    return {"within_limit": ok.status, "over_limit": too_much.status,
            "audit_verified": ok.audit_verified}


def access_example() -> dict:
    """Leitura temporária simula; pedir admin bloqueia."""
    request = {"id": "q1", "subject": "bia", "resource": "reports",
               "scopes": ["read"], "requested_by": "ana", "confidence": 0.95,
               "ttl_seconds": 3600, "justification": "auditoria mensal"}
    ok = tk.grant_supervised_access(
        [request], (), NEVER, dry_run=True, now=1000)
    admin = tk.grant_supervised_access(
        [{**request, "scopes": ["admin"], "mfa_verified": True}], (),
        NEVER, dry_run=True, now=1000)
    assert ok.status == "simulated" and ok.granted_ids == ()
    assert admin.status == "blocked"
    return {"read_only_1h": ok.status, "asking_admin": admin.status,
            "audit_verified": ok.audit_verified}


def batch_example() -> dict:
    """Plano em ondas: B espera A; C pode ir junto com A."""
    def action(action_id, **overrides):
        base = {"id": action_id, "type": "create",
                "target": action_id + ".txt", "requested_by": "ana",
                "environment": "development", "risk": 1, "confidence": 0.95,
                "amount": 10, "blast_radius": 1, "reversible": True,
                "undo": {"type": "delete"}, "payload": {},
                "duration_seconds": 1}
        base.update(overrides)
        return base

    plan = tk.plan_supervised_batch(
        [action("a"), action("b", depends_on=["a"]), action("c")], now=1000)
    waves = [list(w.action_ids) for w in plan.waves]
    assert plan.status == "ready" and waves[0] == ["a", "c"]
    assert waves[1] == ["b"]
    return {"status": plan.status, "waves": waves,
            "critical_path": list(plan.critical_path),
            "audit_verified": plan.audit_verified}


def reconciliation_example() -> dict:
    """Desejado x real: mostra o que falta, sem aplicar nem apagar."""
    desired = [{"id": "a", "type": "file", "target": "a.txt",
                "fields": {"content": "oi"}}]
    result = tk.reconcile_supervised_state(
        desired, [], NEVER, dry_run=True, now=1000)
    assert result.status == "simulated" and result.simulated_ids == ("a",)
    return {"status": result.status,
            "simulated_ids": list(result.simulated_ids),
            "audit_verified": result.audit_verified}


def conflict_example() -> dict:
    """Mesmo campo mudado dos dois lados: uma pessoa decide."""
    def record(value):
        return {"id": "a", "type": "document", "target": "a",
                "fields": {"v": value}, "requested_by": "ana",
                "confidence": 0.95}

    result = tk.resolve_supervised_conflicts(
        [record(1)], [record(2)], [record(3)], NEVER,
        dry_run=True, now=1000)
    assert result.status == "awaiting_approval"
    assert result.conflict_ids == ("a",) and result.applied_ids == ()
    return {"status": result.status,
            "conflict_ids": list(result.conflict_ids),
            "audit_verified": result.audit_verified}


def main() -> dict:
    results = {"capacity": capacity_example(), "access": access_example(),
               "batch": batch_example(),
               "reconciliation": reconciliation_example(),
               "conflict": conflict_example()}
    print("SIMULAÇÃO / SIMULATION ONLY — nada reservado, liberado ou apagado.")
    for name, result in results.items():
        print(name, result)
    return results


if __name__ == "__main__":
    main()
