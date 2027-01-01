# Small shops testable categories

Refinement increment 76, v3.1765.0. Plan/simulation only, experimental; nothing real has run this.

Shelf/queue/sign/accessible-counter front-of-shop and stock/order-draft/cash-close/expiry back-of-shop; front and back strictly apart, never buying/paying/tax/charging. Domains **shop_front** and **shop_back** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `shelf_replenishment` (shop_front): Shelf replenishment draft. First human action: owner declares shelf labels.
- `customer_queue` (shop_front): Customer queue label checklist. First human action: owner declares service point.
- `opening_hours_sign` (shop_front): Opening-hours sign draft. First human action: owner declares hours.
- `accessible_counter` (shop_front): Accessible counter checklist. First human action: owner names responsible person.
- `stock_count` (shop_back): Stock count draft. First human action: owner declares item labels.
- `supplier_order_draft` (shop_back): Supplier order draft. First human action: owner declares supplier label.
- `cash_close_checklist` (shop_back): Cash-close checklist draft. First human action: owner declares totals.
- `expiry_labels` (shop_back): Expiry label checklist. First human action: owner declares date labels.

## Never
- buy/pay suppliers
- decide tax/accounting
- charge customers
- sell expired goods
- send/delete customer data

CLI: `automation-toolkit small-shops-testable` · Module: `automation_small_shops_testable.py` · Example: `examples/small_shops_testable_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
