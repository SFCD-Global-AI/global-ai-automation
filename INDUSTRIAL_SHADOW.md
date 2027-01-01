# OPC UA / Modbus shadow adapters

Increment 57 (owner queue item 18), v3.1746.0. Plan/simulation only, experimental; nothing real has run this.

Read-only shadow only: declared OPC UA labels and Modbus read frames are checked offline; writes, network connection, interlock bypass, setpoints and machine operation are red/refused. Domains **opcua_shadow** and **modbus_shadow** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `opcua_tag_inventory` (opcua_shadow): OPC UA tag inventory labels. First human action: engineer declares node labels.
- `opcua_quality_log` (opcua_shadow): OPC UA quality log. First human action: engineer declares quality labels.
- `opcua_alarm_history_labels` (opcua_shadow): OPC UA alarm history labels. First human action: operator declares alarm labels.
- `opcua_subscription_simulation` (opcua_shadow): OPC UA subscription simulation. First human action: engineer approves simulation.
- `modbus_register_map` (modbus_shadow): Modbus register map labels. First human action: engineer declares register labels.
- `modbus_read_frame_check` (modbus_shadow): Modbus read frame check. First human action: engineer supplies declared frame.
- `modbus_exception_log` (modbus_shadow): Modbus exception log labels. First human action: operator declares exception labels.
- `modbus_polling_simulation` (modbus_shadow): Modbus polling simulation. First human action: engineer approves simulation.

## Roles
- `opcua_inventory_assistant` (opcua_shadow): OPC UA inventory assistant.
- `opcua_quality_assistant` (opcua_shadow): OPC UA quality assistant.
- `opcua_alarm_assistant` (opcua_shadow): OPC UA alarm assistant.
- `opcua_simulation_assistant` (opcua_shadow): OPC UA simulation assistant.
- `modbus_map_assistant` (modbus_shadow): Modbus map assistant.
- `modbus_frame_assistant` (modbus_shadow): Modbus frame assistant.
- `modbus_exception_assistant` (modbus_shadow): Modbus exception assistant.
- `modbus_simulation_assistant` (modbus_shadow): Modbus simulation assistant.
- `industrial_log_assistant` (both): Industrial log assistant.
- `industrial_relay_assistant` (both): Industrial relay assistant.

## Never
- write OPC UA nodes
- write Modbus registers/coils
- connect industrial networks
- bypass interlocks
- operate industrial machines
- change setpoints
- use/store credentials
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit industrial-shadow` · Module: `automation_industrial_shadow.py` · Example: `examples/industrial_shadow_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
