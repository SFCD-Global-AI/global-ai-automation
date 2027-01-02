# Quick test — 10 minutes, no install / Teste rápido — 10 minutos, sem instalar

GLOBAL AI AUTOMATION is open and experimental. It plans, checks and
alerts — and stops to ask a human before anything that spends, sends,
deletes or moves a robot. Nothing in this guide sends, pays, deletes or
moves anything real.

O GLOBAL AI AUTOMATION é aberto e experimental. Ele planeja, confere e
avisa — e para para perguntar a um humano antes de gastar, enviar,
apagar ou mover um robô. Nada neste guia envia, paga, apaga ou move
nada de verdade.

Current numbers / Números atuais: public release v3.2009.0, 3,944 recipes, 10,453 automated
tests confirmed so far (the count grows every release), 2,440 ideas
in 117 areas, 226 robot families in simulation, 275 languages with
essential phrases. Repository:
https://github.com/SFCD-Global-AI/global-ai-automation-project
Versão pública atual v3.2009.0, 3.944 receitas, 10.453 testes automáticos confirmados até
aqui (o número cresce a cada versão), 2.440 ideias em 117 áreas, 226
famílias de robôs em simulação e 275 línguas com frases essenciais.

## 1. Test in the browser (10 minutes) / Testar no navegador (10 minutos)

1. Open the demo:
   https://sfcd-global-ai.github.io/global-ai-automation-project/
   (or `docs/index.html` in this repository). No account, no install.
   Save the page and it keeps working offline, even on a weak phone —
   the whole demo is under 100 KB.
   Abra a demo no link acima (ou `docs/index.html` neste repositório).
   Sem conta, sem instalar. Salve a página e ela continua funcionando
   offline, até em celular fraco — a demo inteira tem menos de 100 KB.
2. Read "Start here / Comece aqui" and watch the 4-step progress bar.
   Leia "Start here / Comece aqui" e acompanhe a barra de progresso de
   4 passos.
3. Pick **one** task that looks like your life: small shop, home &
   family, school, health & caregiver, farm, accessibility or disaster
   plan. One task is your 10 minutes.
   Escolha **uma** tarefa parecida com a sua vida: lojinha, casa e
   família, escola, saúde e cuidador, campo e fazenda, acessibilidade
   ou desastre. Uma tarefa já é o seu teste de 10 minutos.
4. Edit the filled example with your reality (nothing leaves the page),
   read green / yellow / red in plain words, then **approve or reject**
   at the approval stop and see the consequence.
   Edite o exemplo preenchido com a sua realidade (nada sai da página),
   leia verde / amarelo / vermelho em linguagem simples e **aprove ou
   recuse** no ponto de aprovação, vendo a consequência.
5. Optional fun: "Try to break it / Tente quebrar" (ten attempts, all
   should be refused) and "One whole day, simulated / Um dia inteiro
   simulado" (start, pause, or step moment by moment).
   Diversão opcional: "Tente quebrar" (dez tentativas, todas devem ser
   recusadas) e "Um dia inteiro simulado" (começar, pausar ou avançar
   momento a momento).
6. Search the ideas: "Search the ideas / Buscar nas ideias" filters
   the 117 areas (2,340 catalogued ideas, of 2,440 total) by area name
   and real example titles, offline, accents optional — try
   "viveiro", "escola" or "geladeira".
   Busque nas ideias: a busca filtra as 117 áreas (2.340 ideias
   catalogadas, de 2.440 no total) pelo nome da área e títulos reais
   de exemplo, offline e sem precisar de acento.
7. Copy or download (.txt, offline) your shareable summary — it ends
   with 3 fill-in answers: what worked, what confused you, what you
   would test next — or copy the test certificate.
   Copie ou baixe (.txt, offline) seu resumo compartilhável — ele
   termina com 3 respostas para preencher: o que funcionou, o que
   confundiu, o que testaria depois — ou copie o certificado.

Green runs alone, yellow checks itself, red stops and asks a human.
Verde roda sozinho, amarelo confere sozinho, vermelho para e pergunta
a um humano.

Accessibility: keyboard (Tab moves, Enter presses), screen-reader
labels, larger text, high contrast, kid mode and reduced-motion
respect are built into the demo.
Acessibilidade: teclado (Tab anda, Enter aperta), rótulos para leitor
de tela, texto maior, alto contraste, modo criança e respeito a
movimento reduzido já vêm na demo.

## 2. Install and run doctor (optional) / Instalar e rodar o doctor (opcional)

```bash
pip install ai-automation-toolkit
automation-toolkit doctor
automation-toolkit safety-lab
```

`doctor` shows the version, recipe count and sectors. `safety-lab`
shows deduplication, rollback, audit and priority — planning only.
Zero dependencies; Python 3.10+ is enough. The one-button local app is
`automation-toolkit app` (runs only on your computer). Package page:
https://pypi.org/project/ai-automation-toolkit/

O `doctor` mostra versão, número de receitas e setores. O
`safety-lab` mostra duplicidades, desfazer, auditoria e prioridade —
só planejamento. Zero dependências; Python 3.10+ basta. O aplicativo
local de um botão é `automation-toolkit app` (roda só no seu
computador).

## 3. Report feedback in 3 answers / Contar o feedback em 3 respostas

On the testers issue, paste your copied summary and answer:
https://github.com/SFCD-Global-AI/global-ai-automation-project/issues/4

Na issue de testadores (link acima), cole seu resumo copiado e
responda:

1. Which task did you pick? / Qual tarefa você escolheu?
2. Where did it confuse you? / Onde confundiu você?
3. What do you wish existed? / O que você queria que existisse?

"I got confused at step X" is valuable feedback, not a failure.
"Travei no passo X" é feedback valioso, não é fracasso.

## 4. Real-world supervised pilot / Piloto supervisionado no mundo real

Do you run a shop, a farm, a school, or own a robot? That is exactly
the test this project still needs: no real shop, farm, school or robot
has run it yet, and honest third-party feedback is worth more than
another thousand lab tests. A supervised pilot is small and safe:

- Pick **one** routine that costs you time (stock list, pickup list,
  planting calendar, robot route plan).
- Run it in shadow/planning mode first: the project plans, checks and
  alerts; you approve or reject at the approval stop; nothing is
  bought, sent, deleted or moved without your explicit approval.
- Robots, vehicles and medical devices stay simulation and
  supervision only — a named human confirms every real-world step,
  and weapons/war requests are always refused.
- Report back on the testers issue (link in section 3) with the same
  3 answers, plus what was missing for your real place.

Você tem uma loja, uma fazenda, uma escola ou um robô? É exatamente
esse o teste que ainda falta: nenhuma loja, fazenda, escola ou robô de
verdade rodou o projeto ainda, e o retorno honesto de terceiros vale
mais que mil testes de laboratório. O piloto supervisionado é pequeno
e seguro: escolha **uma** rotina que toma seu tempo, rode primeiro em
modo de planejamento/sombra (o projeto planeja, confere e avisa; você
aprova ou recusa no ponto de aprovação; nada é comprado, enviado,
apagado ou movido sem sua aprovação explícita), robôs, veículos e
aparelhos médicos ficam só em simulação e supervisão com um humano
nomeado confirmando cada passo real, e conte o resultado na issue de
testadores com as mesmas 3 respostas, mais o que faltou para o seu
lugar de verdade.

## 5. Example: nursery tester kit / Exemplo: kit do testador de viveiro

For someone who runs a seedling nursery and sells seedlings and fruit,
the farm task is the entry point. The project already simulates, with
the owner approving: seedling/fruit sales with never-negative stock,
planting calendar, nursery weather from official sources, water tank
and pump plan, disease-by-photo suggestion that calls a technician
(never diagnoses, never applies product), loss report, delivery route
and crate/credit records, staff schedule drafts, seed expiry alerts and
WhatsApp reply drafts the owner approves before sending.

Para quem cuida de viveiro e vende mudas e frutas, a tarefa de campo é
a porta de entrada. O projeto já simula, com o dono aprovando: venda de
mudas e frutas com estoque nunca negativo, calendário de plantio,
clima do viveiro com fonte oficial, plano de caixa d'água e bomba,
doença por foto só sugerindo e chamando técnico (nunca diagnostica,
nunca aplica produto), relatório de perda, rota de entrega e registro
de caixa retornável e fiado, escala de funcionário em rascunho, alerta
de validade de semente e rascunho de WhatsApp que o dono aprova antes
de enviar.

Ask that tester the same 3 questions, plus: "what is missing for your
real nursery?" Their lived answer is worth more than any lab test.

Pergunte a esse testador as mesmas 3 perguntas, mais: "o que falta para
o seu viveiro de verdade?" A resposta de quem vive disso vale mais que
qualquer teste de laboratório.

## Honest limits / Limites honestos

Experimental and simulated: no real robot, drone, vehicle or medical
device has run this. "Included" is not "proven in your shop" until a
third party tests it — that is exactly what your 10 minutes are for.
Weapons, war and mass destruction are always refused. See
[WHAT_IT_DOES_NOT_DO.md](WHAT_IT_DOES_NOT_DO.md) and
[TESTING.md](TESTING.md).

Experimental e simulado: nenhum robô, drone, veículo ou aparelho
médico de verdade rodou isto. "Incluído" não é "provado na sua loja"
até um terceiro testar — é exatamente para isso que servem os seus
10 minutos. Armas, guerra e destruição em massa são sempre recusados.
Veja [WHAT_IT_DOES_NOT_DO.md](WHAT_IT_DOES_NOT_DO.md) e
[TESTING.md](TESTING.md).


## Pilot kits / Kits de piloto

Ready to go beyond 10 minutes? See [PILOT_KITS.md](PILOT_KITS.md):
small shop, nursery, school, accessibility and robot-owner kits in
shadow mode (observe and suggest only), with a named supervisor, stop
conditions and rollback. / Quer ir além dos 10 minutos? Veja
[PILOT_KITS.md](PILOT_KITS.md): kits de lojinha, viveiro, escola,
acessibilidade e dono de robô em modo sombra, com supervisor nomeado,
condições de parada e rollback.
