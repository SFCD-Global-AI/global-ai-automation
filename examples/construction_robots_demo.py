"""Builder robots/humanoids demo: plan + simulate, move nothing.

Run: python3 examples/construction_robots_demo.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import automation_construction_robots as cr  # noqa: E402


def main():
    plan = cr.construction_team_plan(
        "casa exemplo",
        [{"label": "humanoide 1",
          "role": "humanoid_builder_assistant",
          "zone_label": "terreo"},
         {"label": "pedreiro robo 1", "role": "bricklaying_robot",
          "zone_label": "parede norte"},
         {"label": "transportador 1",
          "role": "material_carrier_robot",
          "zone_label": "faixa de entrega"}],
        [{"label": "marcar layout", "kind": "layout_marking",
          "zone_label": "terreo"},
         {"label": "levar blocos", "kind": "material_transport",
          "zone_label": "faixa de entrega",
          "depends_on": ["marcar layout"]},
         {"label": "levantar parede", "kind": "bricklaying",
          "zone_label": "parede norte",
          "depends_on": ["levar blocos"]},
         {"label": "estrutura do telhado", "kind": "structural_work",
          "zone_label": "cobertura",
          "depends_on": ["levantar parede"]}],
        supervisor_role="mestre de obras",
        responsible_professional_role="engenheiro responsavel",
        owner_approved=True)
    print(json.dumps({
        "team_plan_level": plan["level"],
        "order": plan["order"],
        "professional_tasks": plan["professional_tasks"],
        "simulation": cr.construction_shift_simulation_plan(
            plan, events=[{"label": "pessoa perto",
                           "kind": "person_nearby"}])["events"],
        "self_check": cr.run_all_tests(),
        "note": "planning and simulation only; no real robot moved",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
