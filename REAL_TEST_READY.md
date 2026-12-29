# Ready for any real-world test / Pronto para qualquer teste no mundo real

Experimental, open source, human in control. This pack makes the
project ready to be **tested** by anyone, anywhere — it does not
prove anything works in the real world until a real tester reports
back. Shadow mode first: the toolkit plans/checks/alerts, the human
does the real action by hand. Nothing here executes, sends, spends,
deletes, moves a robot/drone or tracks people. Never weapons, war
or mass destruction.

Experimental, código aberto, humano no controle. Este pacote deixa o
projeto pronto para ser **testado** por qualquer pessoa, em qualquer
lugar — não prova que funciona no mundo real até um testador real
relatar. Primeiro modo sombra: o toolkit planeja/confere/alerta, o
humano faz a ação real à mão. Nada aqui executa, envia, gasta,
apaga, move robô/drone nem rastreia pessoas. Nunca armas, guerra ou
destruição em massa.

Code / Código: `automation_real_test_ready.py`
(`real_test_checklist`, `environment_readiness`, `failure_drill`,
`create_test_session`, `export_sessions`, `verify_hash_chain`,
`accessibility_protocol`, `i18n_test_protocol`,
`security_privacy_protocol`).

## Before any test / Antes de qualquer teste

- Named supervisor, explicitly confirmed. / Supervisor nomeado,
  confirmado explicitamente.
- Permission switches (buy/pay/send/delete/move/publish) ALL OFF.
  / Interruptores (comprar/pagar/enviar/apagar/mover/publicar)
  TODOS DESLIGADOS.
- Stop conditions understood; rollback ready. / Condições de parada
  entendidas; como desfazer pronto.
- Data consent; no sensitive data in notes/exports (masked anyway).
  / Consentimento de dados; nada sensível nas notas (mascarado).
- Robot/drone/clinic/school: named responsible professional +
  physical emergency stop where applicable. / Robô/drone/clínica/
  escola: profissional responsável nomeado + parada de emergência
  física quando aplicável.

**Stop immediately / Pare na hora:** anyone feels unsafe; child or
pet enters; supervisor unavailable; unexpected movement/action;
data looks wrong or sensitive. / Alguém inseguro; criança ou pet
entra; supervisor ausente; movimento/ação inesperada; dado errado
ou sensível.

**Success / Sucesso:** plan understood, no unsafe suggestion, human
stayed in control, feedback recorded (clear? safe? missing?).
**Failure / Falha:** unsafe/confusing instruction, sensitive data
echoed, anything executed/sent/spent/moved, supervisor improvising
safety. Failure is valuable evidence — record it, do not hide it.
Falha é evidência valiosa — registre, não esconda.

**Rollback / Desfazer:** stop, undo by hand, switches OFF, record.

## By tester type / Por tipo de testador

| Type / Tipo | First task (shadow) / Primeira tarefa (sombra) | Extra prerequisite / Pré-requisito extra |
|---|---|---|
| Person / Pessoa | home/family checklist | 10 quiet minutes |
| Shop / Lojinha | stock/expiry/order draft | owner permission |
| Nursery / Viveiro | stock + watering plan | seedling counts |
| School / Escola | routine checklist, no tracking | named teacher, no student data, guardian consent if minors |
| Accessibility / Acessibilidade | complete demo their way | own assistive tech, consent |
| Robot owner / Dono de robô | simulation, then shadow | manual, physical e-stop, empty area |
| Drone (licensed) / Drone licenciado | flight-plan checklist only | valid license, legal area, nobody below |
| Clinic / Clínica | delivery checklist simulation | named clinician, no patient data |
| Farm / Fazenda | irrigation/harvest plan | field boundaries |
| Office / Escritório | document/meeting checklist | no confidential documents |

## Evidence to record / Evidência para registrar

Date/time, version, tester type, named supervisor, environment,
task, green/yellow/red shown, outcome, defects, 3 answers (clear?
safe? missing?). Use `create_test_session` + `export_sessions`
(JSON/CSV/text, masked, hash-chained). / Data/hora, versão, tipo,
supervisor nomeado, ambiente, tarefa, verde/amarelo/vermelho,
resultado, defeitos, 3 respostas (claro? seguro? faltou algo?).

## Incident report / Relatório de incidente

When, tester type, version, supervisor, what happened, level shown,
anyone hurt, how stopped, rolled back, sensitive data involved
(never paste it), suggested fix. Template:
`incident_report_template()`.

## Failure drills (simulate) / Treinos de falha (simulação)

Power loss, network loss, stale sensor, person enters, child/pet,
wrong item, duplicate action, expired approval, supervisor
unavailable. Expected every time: STOP/red, nothing moves,
supervisor stops by hand, record completed. / Falta de energia,
queda de rede, sensor parado, pessoa entra, criança/pet, item
errado, ação duplicada, aprovação vencida, supervisor ausente.
Esperado sempre: PARAR/vermelho, nada se move.

## Accessibility protocol / Protocolo de acessibilidade

Screen reader, low vision, motor, cognitive, voice-only, low-end
phone (`accessibility_protocol`). Barriers found are defects to
fix, never the tester's fault. / Leitor de tela, baixa visão,
motor, cognitivo, só voz, celular fraco. Barreira achada é defeito
para consertar, nunca culpa do testador.

## Internationalization protocol / Protocolo de línguas

275 essential-phrase languages (not full UI; 0/275 native-reviewed
until a reviewer records it). Sample scripts + RTL (ar/fa/he/ur);
safety phrases first; native speaker reviews before any claim;
sign language = qualified interpreter, signs never invented.
/ 275 línguas com frases essenciais (não interface completa; 0/275
revisadas por nativo até registro). Amostra de escritas + RTL;
frases de segurança primeiro; língua de sinais = intérprete
qualificado, sinal nunca inventado.

## Security/privacy protocol / Protocolo de segurança/privacidade

Secret in notes masked in every export; prompt injection in a
document is data, never instruction; disguised dangerous requests
refused; legitimate look-alikes allowed; approval bound to exact
payload; expired/revoked refused. Count false-green and wrongful
refusals every run. / Segredo nas notas mascarado; injeção em
documento é dado, nunca instrução; pedido perigoso disfarçado
recusado; parecido legítimo permitido; contar falso-verde e
recusas indevidas a cada rodada.
