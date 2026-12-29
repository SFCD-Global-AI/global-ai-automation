# Kits piloto para testadores reais / Real-tester pilot kits

> **Status honesto / Honest status:** projeto experimental e aberto.
> Estes kits só **planejam, rascunham, conferem e alertam** — nada
> executa, envia, gasta, apaga, move robô ou rastreia pessoas.
> "Incluído" não é "funcionando no mundo real": é exatamente para
> descobrir isso que precisamos de testadores reais, com segurança.
>
> This is an experimental open project. These kits only **plan,
> draft, check and alert** — nothing executes, sends, spends,
> deletes, moves a robot or tracks people. "Included" is not
> "working in the real world": real testers are how we find out,
> safely.

## Como funciona o piloto em modo sombra / How the shadow pilot works

**PT:** Você escolhe um kit, nomeia um **supervisor** (uma pessoa de
verdade, com nome, que fica responsável e pode mandar parar) e faz
uma tarefa concreta de **10 minutos**. O kit só sugere e rascunha;
quem faz a ação real é você, à mão. Sem supervisor nomeado e
confirmado, o piloto **não está pronto** e não deve começar. Se
qualquer condição de parada acontecer, pare na hora e siga os passos
de rollback (voltar ao jeito que você já fazia). No fim, responda às
**3 perguntas** do kit — é esse retorno que vira melhoria.

**EN:** Pick a kit, name a **supervisor** (a real person, by name,
who is responsible and can call a stop) and do one concrete
**10-minute** task. The kit only suggests and drafts; you do the
real action by hand. Without a named, confirmed supervisor the
pilot is **not ready** and must not start. If any stop condition
happens, stop at once and follow the rollback steps (back to the
way you already did it). At the end, answer the kit's **3
questions** — that feedback is what becomes improvement.

Em código / In code: `automation_pilot_kits.py` —
`pilot_kit_catalog()`, `pilot_kit(audience, supervisor,
supervisor_confirmed=True)`, `shadow_pilot_checklist(...)` e
`feedback_triage_plan([...])`.

## Os 5 kits / The 5 kits

### 1. Loja pequena / Small shop (`small_shop`)

- **Tarefa de 10 min / 10-min task:** conte 10 produtos da prateleira
  e compare com a lista da loja; o kit rascunha a lista de reposição
  e você reconfere contando. / Count 10 shelf products against the
  shop list; the kit drafts a reorder list and you recount.
- **Pare se / Stop if:** divergência grande entre lista e prateleira,
  dado pessoal de cliente aparece, ou pedirem para o kit comprar ou
  cobrar. / Big mismatch, customer personal data appears, or you are
  asked to let the kit buy or charge.
- **Rollback:** descarte o rascunho e volte à lista anterior; nada
  foi comprado nem enviado. / Discard the draft, return to the
  previous list; nothing was bought or sent.
- **Sucesso / Success:** 10 produtos contados e comparados, diferença
  anotada, tempo gasto anotado. / 10 products counted and compared,
  differences and time noted.
- **Não faz / Does not:** vender, cobrar, comprar, mandar mensagem a
  clientes, mudar preço ou estoque de verdade. / Sell, charge, buy,
  message customers, change real prices or stock.

### 2. Viveiro de mudas / Seedling nursery (`nursery`)

- **Tarefa de 10 min / 10-min task:** conte 20 mudas de uma espécie
  (boas × fracas); o kit rascunha a ficha de contagem e o plano de
  rega do dia, você confere olhando as mudas. / Count 20 seedlings
  of one species (good vs weak); the kit drafts the tally sheet and
  watering plan, you check by looking.
- **Pare se / Stop if:** sinal de doença/praga (chame o técnico),
  clima extremo, ou pedirem dose de defensivo. / Disease/pest signs
  (call the technician), extreme weather, or a product dose is
  requested.
- **Rollback:** descarte a ficha e volte à rotina de rega de sempre;
  nada foi vendido nem aplicado. / Discard the sheet, return to your
  usual watering; nothing was sold or applied.
- **Sucesso / Success:** 20 mudas contadas à mão, ficha conferida no
  canteiro, mudas fracas anotadas para o técnico. / 20 seedlings
  counted by hand, sheet checked at the bed, weak ones noted.
- **Não faz / Does not:** diagnosticar doença, prescrever defensivo,
  vender, mandar mensagem, ligar bomba/irrigação. / Diagnose,
  prescribe, sell, message, switch on pumps/irrigation.

### 3. Escola / School (`school`)

- **Tarefa de 10 min / 10-min task:** a partir das suas anotações,
  rascunhe um checklist de uma aula (abertura, atividade,
  fechamento), só com códigos, sem nome de aluno. / From your notes,
  draft one lesson checklist (opening, activity, closing), codes
  only, no student names.
- **Pare se / Stop if:** dado pessoal de aluno aparece; assunto de
  proteção de criança (siga o protocolo da escola); pedirem nota
  automática. / Student personal data appears; a child-safety
  concern (follow school protocol); automatic grading is requested.
- **Rollback:** descarte o checklist e volte ao seu plano de aula;
  nada foi enviado a alunos ou pais. / Discard the checklist, return
  to your lesson plan; nothing was sent to students or parents.
- **Sucesso / Success:** checklist pronto em até 10 minutos, professor
  marcou o que usaria/cortaria, zero dado pessoal. / Checklist done
  in 10 minutes, teacher marked keep/cut, zero personal data.
- **Não faz / Does not:** dar nota, corrigir prova sozinho, mandar
  mensagem a pais/alunos, rastrear aluno. / Grade, message parents
  or students, track any student.

### 4. Acessibilidade / Accessibility (`accessibility`)

- **Tarefa de 10 min / 10-min task:** com acompanhante/supervisor ao
  lado, teste um rascunho de lembrete em texto grande e voz; a
  pessoa diz se entendeu e o que mudaria. Nada é enviado/agendado. /
  With a companion/supervisor beside you, test a draft reminder in
  large text and voice; the person says if it was clear. Nothing is
  sent or scheduled.
- **Pare se / Stop if:** desconforto, cansaço ou confusão (pare na
  hora); pergunta médica/de remédio (procure o profissional);
  pedirem ligação automática para emergência. / Discomfort,
  tiredness or confusion (stop at once); a medical/medicine question
  (see a professional); automatic emergency calling is requested.
- **Rollback:** apague o rascunho e volte ao lembrete que a pessoa já
  usa. / Delete the draft, return to the reminder already in use.
- **Sucesso / Success:** a pessoa entendeu sem ajuda extra e os
  ajustes pedidos foram anotados com as palavras dela. / The person
  understood unaided and requested changes were noted in their words.
- **Não faz / Does not:** diagnosticar, orientar remédio, ligar para
  emergência ou para qualquer pessoa, rastrear localização. /
  Diagnose, advise on medicine, call anyone, track location.

### 5. Dono de robô / Robot owner (`robot_owner`)

- **Tarefa de 10 min / 10-min task:** com o robô **desligado e
  parado**, desenhe o trajeto no papel/mapa e monte o checklist de
  antes de ligar. É só simulação e checklist: o robô não se move. /
  With the robot **off and stationary**, draw its route and build
  the before-power checklist. Simulation and checklist only: the
  robot does not move.
- **Pare se / Stop if:** pessoa ou animal entra na área; robô ligado
  ou se mexendo sem ordem (desligue); parada de emergência sem
  funcionar. / A person or animal enters the area; the robot is on
  or moving uncommanded (power off); the emergency stop fails.
- **Rollback:** mantenha o robô desligado, descarte o trajeto e volte
  ao controle manual de sempre. / Keep the robot off, discard the
  route, return to your usual manual control.
- **Sucesso / Success:** trajeto desenhado, área conferida a pé,
  checklist completo, robô parado o tempo todo. / Route drawn, area
  walked, checklist complete, robot stationary throughout.
- **Não faz / Does not:** mover o robô, enviar comando, desligar
  parada de emergência ou segurança, rastrear pessoas. / Move the
  robot, send commands, disable safety, track people.

## Triagem do retorno / Feedback triage

Todo retorno cai em uma de quatro filas. **Segurança é vermelho,
escala para um humano e nunca é fechado automaticamente.**
Every report lands in one of four queues. **Safety is red,
escalated to a human, and never auto-closed.**

| Categoria / Category | Exemplo / Example | Próximo passo / Next step |
|---|---|---|
| `safety` 🔴 | "quase machucou", dado pessoal vazou / "almost hurt someone", personal data leaked | Escalar para humano agora; nunca fechar sozinho / Escalate to a human now; never auto-close |
| `bug` 🟡 | contagem errada, erro na tela / wrong count, screen error | Reproduzir e corrigir com teste / Reproduce and fix with a test |
| `confusion` 🟡 | "não entendi a instrução" / "I didn't understand" | Melhorar a instrução e responder / Improve the instruction and reply |
| `idea` 🟢 | "poderia imprimir a ficha" / "could print the sheet" | Registrar no backlog e agradecer / Log in the backlog and thank |

### Modelo de relato / Report template

```text
Kit (small_shop / nursery / school / accessibility / robot_owner):
Supervisor presente? (sim/não — sem dados pessoais) / Supervisor present?
O que você fez em 10 minutos / What you did in 10 minutes:
1) A tarefa funcionou? Onde errou? / Did it work? Where was it wrong?
2) O que ficou confuso? / What was confusing?
3) Você usaria de novo? Por quê? / Would you use it again? Why?
Algo perigoso ou dado pessoal apareceu? (sim/não) / Anything unsafe
or personal data? — se sim, pare e avise primeiro / if yes, stop
and report that first.
```

Não envie senha, documento, endereço nem dado de cliente, aluno ou
paciente — relatos com dado pessoal são mascarados e tratados como
segurança. / Never send passwords, documents, addresses or customer,
student or patient data — reports containing personal data are
masked and treated as safety.

## Chamado para teste real / Call for real-world testing

**PT:** O projeto só vira realidade com gente de verdade testando.
Se você tem uma loja pequena, um viveiro, uma sala de aula, uma
necessidade de acessibilidade ou um robô parado na garagem, escolha
um kit, nomeie um supervisor, faça os 10 minutos em modo sombra e
mande o relato pelo modelo acima (issue no repositório oficial do
projeto). Relato de erro e de confusão vale tanto quanto elogio —
é assim que o kit melhora. Nenhum teste pede dinheiro, senha ou
dado pessoal, e nenhum kit executa ação real por você.

**EN:** This project only becomes real when real people test it. If
you run a small shop or a nursery, teach a class, use accessibility
tools, or own a robot sitting in the garage, pick a kit, name a
supervisor, do the 10 shadow minutes and send the report using the
template above (an issue on the project's official repository).
Reports of errors and confusion are worth as much as praise — that
is how the kit improves. No test asks for money, passwords or
personal data, and no kit performs a real action for you.

## Linha de segurança (nunca removida) / Safety line (never removed)

- Só planeja, rascunha, confere e alerta; `executes`, `sends`,
  `spends`, `deletes`, `moves_robot`, `tracks_people` e
  `execution_allowed` são sempre `False`. / Plan, draft, check and
  alert only; those flags are always `False`.
- Modo sombra com supervisor nomeado e confirmado explicitamente;
  amarelo sempre precisa de um "sim" explícito de um humano. /
  Shadow mode with a named, explicitly confirmed supervisor; yellow
  always needs an explicit human yes.
- Armas, guerra e destruição em massa são recusados, inclusive
  disfarçados. / Weapons, war and mass destruction are refused,
  including disguised.
- Criador anônimo: o projeto é aberto para qualquer pessoa testar,
  corrigir e melhorar. / Anonymous creator: the project is open for
  anyone to test, fix and improve.
