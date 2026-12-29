# Community, demo testing and outreach — templates (items 84–100)

> Honest scope: everything on this page is a **script / template / draft**.
> Nothing here was recorded, printed, posted, sent or published.
> A human reviews, records, prints and decides. Simulation/draft first,
> human in control, never weapons/war/mass destruction, creator anonymous,
> no real personal data in examples (use `[placeholder]` / a pseudonym).
> Testable helpers live in `automation_community.py`
> (`executes`/`sends`/`publishes` are always `False`).

## 84 — Guided 10-minute narrated test video (script)

For people who prefer watching to reading. One take, big captions, pause points.

| Time | Screen | Narration (plain language) |
|---|---|---|
| 0:00–1:00 | Demo home | "Oi! Em 10 minutos você testa sem instalar nada e sem risco: é simulação." |
| 1:00–3:00 | Green/yellow/red | "Verde: pode. Amarelo: pergunte a uma pessoa. Vermelho: o sistema barra." |
| 3:00–5:00 | One recipe (e.g. small shop stock) | "Escolha um exemplo parecido com a sua vida. Leia o plano que ele monta." |
| 5:00–7:00 | Try a blocked action | "Agora tente pedir algo perigoso, como comprar sem aprovação. Veja ele barrar." |
| 7:00–9:00 | Break-it report | "Achou algo estranho? Anote o passo a passo: isso vira teste para não voltar." |
| 9:00–10:00 | Certificate + next step | "Você testou! Guarde seu certificado de testador e, se quiser, teste o cenário da semana." |

Rules: captions on, no personal data on screen, say "simulação" out loud,
never promise income/results, end with how to report a problem.

## 85 — "Challenge the system" scoreboard

Use `challenge_scoreboard(attempts)` with records a human collected.
Publish only reviewed totals by category; anything that *passed* needs
human review first — the scoreboard is proof of blocking, not a dare to
attack real systems.

## 86 — Printed test kit (no internet)

Print pack (A4, large type): 1) what this is, in 5 plain lines;
2) three paper scenarios (shop / nursery / school) with checkboxes;
3) "try to break it" page: *what would you ask it to do that it must refuse?*;
4) report page: step-by-step, expected, what happened;
5) return instructions: photograph the filled page and send it through
whatever channel the organiser already uses (photo of paper only —
no documents, no faces needed). Organiser transcribes into
`broke_here_to_test_case(...)` / `community_scenario_bank(...)`.
Nothing in the kit asks for passwords, money or personal documents.

## 87 — Version comparator

`compare_versions_plain(old, new)` → "Entrou em … / Saiu de … / mudou de X
para Y." Only compares snapshots a human provides; it reads no release.

## 88 — Scenario of the week

`scenario_of_week(week_index)` rotates scenarios without repeating until
the cycle ends. Post manually, in the group's language, once per group.

## 89 — Tester certificate

`tester_certificate(name_or_pseudonym, task, date, consent_to_share)`.
Share only with the person's permission; pseudonym is fine.

## 90 — "Broke here" wall

Report template: title / steps 1-2-3 / expected / happened / version.
`broke_here_to_test_case(report)` turns it into a structured draft test
case + skeleton text for a human to finish. Error recorded ≠ error fixed:
say so until a reviewed test passes.

## 91 — 60-second video per audience (scripts PT / EN)

Same shape each time: 0–10s their day, 10–40s simulation helping,
40–55s human approves / system blocks the risky part, 55–60s invite to test.
Record in the destination's language; captions on; no promises of profit.

- **Lojinha (PT):** "Sua lojinha perde tempo conferindo estoque? Veja a
  simulação montar a lista — quem aprova a compra é você. O sistema barra
  gastar sem sua permissão. Teste grátis em 10 minutos."
  **Small shop (EN):** "Losing time checking stock? Watch the simulation
  draft the list — you approve every purchase. It blocks spending without
  your permission. Try the free 10-minute test."
- **Viveiro (PT):** "Muda não espera. A simulação planeja a rega e avisa o
  dia certo — quem liga a água é uma pessoa. Teste com o cenário do viveiro."
  **Nursery (EN):** "Seedlings can't wait. The simulation plans watering
  and flags the right day — a person turns the water on. Try the nursery scenario."
- **Escola (PT):** "Recado da escola em texto simples, na língua da família.
  A professora revisa antes de enviar. Veja a simulação em 1 minuto."
  **School (EN):** "School notes in plain language, in the family's
  language. The teacher reviews before anything is sent. See the 1-minute demo."
- **Cuidador (PT):** "Cuidar sozinho cansa. A simulação organiza a escala
  da família e os lembretes — sem diagnóstico, sem substituir profissional.
  Teste o cenário do cuidador."
  **Caregiver (EN):** "Caring alone is exhausting. The simulation organises
  the family rota and reminders — no diagnosis, never replacing a
  professional. Try the caregiver scenario."

## 92 — Printable poster with QR (text)

```
AUTOMAÇÃO COM HUMANO NO CONTROLE
Teste grátis em 10 minutos — é simulação, sem risco.
Para lojinha, viveiro, escola e quem cuida de alguém.
[QR CODE GRANDE AQUI -> link oficial do projeto]
Sem internet? Peça o kit impresso.
Nunca pedimos senha nem dinheiro para testar.
```
Print A4/A3, QR ≥ 4 cm, test the QR before printing many; place only
where allowed (fair, school, health post noticeboard with permission).

## 93 — Real tester story (template, with permission)

```
Permissão registrada em [data], por [canal]: sim / não (sem sim, não publica)
Quem conta (nome ou apelido): [ ]
O que testou: [ ]  O que funcionou: [ ]  O que NÃO funcionou: [ ]
Frase da pessoa, sem editar o sentido: "[ ]"
Foto: só se a pessoa mandar e autorizar. Sem exagero, sem promessa.
```

## 94 — "For companies and schools" page (one screen, text)

> **Piloto supervisionado, sem risco para começar.**
> 1) Simulação primeiro: nada roda de verdade. 2) Modo sombra: compara o
> que o sistema faria com o que sua equipe faz. 3) Piloto pequeno, com
> responsável nomeado, limites e botão de parar. Compras, envios, exclusões
> e movimento de robô são interruptores separados, desligados por padrão.
> Nunca armas/guerra. Peça a demonstração de 10 minutos e o kit impresso.
> [botão/link oficial] · [contato oficial]

## 95 — Outreach calendar, no repeats

`outreach_calendar(contacts, today, min_days=30)`: same place/person only
again after ≥ 1 month, never after opt-out, follow each group's rules.
The helper only drafts the list — sending is a human decision.

## 96 — Real-testers council (rules)

Seats: shopkeeper, producer/nursery, teacher, caregiver (+ rotating seat).
Before each big change: plain-language summary sent in advance, 1 meeting
or async thread, each seat says *helps / harms / missing* for their reality;
objections recorded verbatim; maintainer answers what changed or why not.
No seat is paid to praise; conflicts declared; anyone may leave; names
published only with permission (pseudonyms fine).

## 97 — Native review queue + credit

`native_review_queue(items)`: unreviewed first, credit counts per reviewer
pseudonym. Machine translation is never labelled native-reviewed.

## 98 — Community scenario bank

`community_scenario_bank(submissions)`: real situation → simulation test
draft, credited to the sender's pseudonym, human review before entering.

## 99 — First-pilot mentoring (process)

1) Newcomer picks one scenario; mentor (experienced volunteer) joins a
call/chat. 2) Together: simulation → shadow mode → written limits and
stop button. 3) First real step only with named responsible person and
approval switches checked. 4) Debrief note: what broke → item 90 report.
Mentor never asks for passwords/money, never operates the other's device
or accounts, and stops whenever the newcomer wants.

## 100 — Monthly public report (plain language)

`monthly_report_plain(numbers, month)` builds the text **only** from
numbers a human provides (missing = "não informado", never invented):
what came in, what broke/was blocked, community, what comes next.
A human reviews and publishes it; this code publishes nothing.
