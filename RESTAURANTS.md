# Restaurants assistant

Increment 48 (owner queue item 13), v3.1737.0. Plan/simulation only, experimental; nothing real has run this.

Chef/manager decides food safety and allergens; expired food, gas/electrical repair, hiring, payments and customer data stay human/professional. Allergic reaction stops plan for emergency services. Domains **front_of_house** and **kitchen** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `reservation_labels` (front_of_house): Reservation labels checklist. First human action: manager confirms booking labels.
- `menu_allergen_labels` (front_of_house): Menu allergen labels review. First human action: named chef/manager confirms allergens.
- `table_turnover_plan` (front_of_house): Table turnover plan. First human action: manager approves floor plan.
- `customer_feedback_log` (front_of_house): Customer feedback log labels. First human action: manager reviews feedback.
- `prep_list_draft` (kitchen): Kitchen prep list draft. First human action: chef approves prep labels.
- `stock_expiry_log` (kitchen): Stock expiry log. First human action: chef checks dates in person.
- `temperature_log_declared` (kitchen): Declared temperature log. First human action: trained staff reads thermometer.
- `cleaning_schedule` (kitchen): Cleaning schedule checklist. First human action: manager approves schedule.

## Roles
- `reservation_assistant` (front_of_house): Reservation assistant.
- `allergen_label_assistant` (front_of_house): Allergen label assistant.
- `table_plan_assistant` (front_of_house): Table plan assistant.
- `feedback_log_assistant` (front_of_house): Feedback log assistant.
- `prep_list_assistant` (kitchen): Prep list assistant.
- `stock_expiry_assistant` (kitchen): Stock expiry assistant.
- `temperature_log_assistant` (kitchen): Temperature log assistant.
- `cleaning_schedule_assistant` (kitchen): Cleaning schedule assistant.
- `restaurant_log_assistant` (both): Restaurant log assistant.
- `restaurant_relay_assistant` (both): Restaurant relay assistant.

## Never
- decide allergen safety
- serve expired food
- repair gas/electrical
- hire/fire staff
- pay suppliers
- collect customer personal data
- change food-safety limits
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit restaurants` · Module: `automation_restaurants.py` · Example: `examples/restaurants_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
