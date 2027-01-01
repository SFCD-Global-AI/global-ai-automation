# Accessibility testable categories

Refinement increment 73, v3.1762.0. Plan/simulation only, experimental; nothing real has run this.

Accessible route/communication/large-print/captions plans and website/keyboard/contrast/tactile/sensory audits; support and audit strictly apart, person-led with consent, never interpreter/health/benefit decisions or tracking. Domains **access_support** and **access_audit** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `accessible_route` (access_support): Accessible route checklist. First human action: person declares access needs.
- `communication_card` (access_support): Communication card draft. First human action: person approves card labels.
- `large_print_document` (access_support): Large-print document checklist. First human action: owner declares document label.
- `caption_audio_description` (access_support): Captions and audio-description checklist. First human action: creator declares media label.
- `website_access_audit` (access_audit): Website accessibility label audit. First human action: owner declares page labels.
- `keyboard_contrast_audit` (access_audit): Keyboard and contrast audit. First human action: owner declares screen labels.
- `tactile_signage_audit` (access_audit): Tactile signage audit. First human action: facility names responsible person.
- `sensory_pause_audit` (access_audit): Sensory pause space audit. First human action: venue names responsible person.

## Never
- claim to interpret sign language
- prescribe mobility/health aids
- decide benefits/eligibility
- track/record people
- buy/sell/pay/send/delete

CLI: `automation-toolkit accessibility-testable` · Module: `automation_accessibility_testable.py` · Example: `examples/accessibility_testable_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
