# Education testable categories

Refinement increment 65, v3.1754.0. Plan/simulation only, experimental; nothing real has run this.

Testable education categories: study/reading/math/language practice, homework and revision checklists; study and classroom support strictly apart, teacher always responsible, never grading/discipline/child data. Domains **study** and **classroom_support** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `study_plan` (study): Study plan draft. First human action: learner chooses subject.
- `reading_practice` (study): Reading practice labels. First human action: teacher/learner chooses text.
- `math_practice` (study): Math practice draft. First human action: teacher confirms level.
- `language_practice` (study): Language practice draft. First human action: learner chooses language.
- `homework_checklist` (classroom_support): Homework checklist. First human action: teacher sets homework.
- `exam_revision` (classroom_support): Exam revision plan. First human action: teacher confirms syllabus.
- `accessibility_support` (classroom_support): Accessibility support checklist. First human action: learner declares needs.
- `feedback_draft` (classroom_support): Feedback draft for teacher. First human action: teacher reviews first.

## Never
- grade or rank learners
- discipline
- supervise children alone
- collect/record child data
- do assessed work for learner
- buy/sell/pay/send/delete

CLI: `automation-toolkit education-testable` · Module: `automation_education_testable.py` · Example: `examples/education_testable_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
