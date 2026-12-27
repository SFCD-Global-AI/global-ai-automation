"""Setores supervisionados (educação, loja, saúde-admin, agricultura).

Run: python examples/supervised_sectors.py
Só simulação com dados de exemplo: nada é enviado, pago ou apagado, e
saúde aqui é só administração — nunca comanda aparelho médico.
Simulation only with sample data; healthcare here is admin planning
only and never controls a medical device.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import automation_toolkit as tk


def _never(action):  # tripwire: simulation must never execute
    raise AssertionError("handler must not run in simulation: %r" % (action,))


NEVER = {"default": _never}
SECTORS = ("education", "retail", "healthcare", "agriculture")


def sector_example(sector: str) -> dict:
    """Um fluxo do setor com os campos obrigatórios, em simulação."""
    profile = tk.SECTOR_PROFILES[sector]
    payload = {field: field + "-1" for field in profile["required"]}
    request = {"id": "s1", "operation": "update",
               "target": payload[profile["required"][0]],
               "requested_by": "ana", "environment": "staging",
               "risk": 1, "payload": payload}
    result = tk.run_sector_workflow(
        sector, [request], NEVER, dry_run=True, now=1000)
    assert result.status == "simulated" and result.completed_ids == ()
    return {"sector": sector, "status": result.status,
            "required_fields": list(profile["required"]),
            "audit_verified": result.audit_verified}


def missing_field_example(sector: str = "education") -> dict:
    """Sem campo obrigatório, o fluxo bloqueia antes de qualquer efeito."""
    profile = tk.SECTOR_PROFILES[sector]
    payload = {field: field + "-1" for field in profile["required"][1:]}
    request = {"id": "s1", "operation": "update", "target": "sample",
               "requested_by": "ana", "environment": "staging",
               "risk": 1, "payload": payload}
    result = tk.run_sector_workflow(
        sector, [request], NEVER, dry_run=True, now=1000)
    assert result.status == "blocked"
    return {"sector": sector, "missing_required_field": result.status}


def main() -> dict:
    results = {sector: sector_example(sector) for sector in SECTORS}
    results["missing_field"] = missing_field_example()
    print("SIMULAÇÃO / SIMULATION ONLY — dados de exemplo, nenhum efeito real.")
    print("supervised sectors available:", len(tk.SUPERVISED_SECTORS))
    for name, result in results.items():
        print(name, result)
    return results


if __name__ == "__main__":
    main()
