# Tamper-evident audit, readable owner policy, continuous fuzzing

Three trust pieces (`automation_audit_policy_fuzz.py`), all offline,
plan/check only. Nothing executes, sends, spends, deletes, moves or
connects. CLI: `automation-toolkit trust` · Example:
`examples/audit_policy_fuzz_demo.py`

## 1. Audit log that shows tampering

Every entry carries the SHA-256 hash of the previous entry (a hash
chain), plus a Merkle-root checkpoint. Editing, deleting, inserting
or reordering any entry breaks verification at that point, and a
checkpoint kept somewhere else (paper, another device) proves the log
is the same one. Honest limit: this makes tampering *detectable*; it
does not stop someone who rewrites the whole chain and every
checkpoint. Secrets are refused and never enter the log.

## 2. Owner policy a person can read

Plain text, one `key: value` per line:

```
owner: Maria
supervisor: Joao
allow: reminders, shopping_list
ask_first: send_message
never: delete_files
max_spend: 0
quiet_hours: 22:00-07:00
language: pt
```

`simulate_policy(text, action)` answers green/yellow/red with a plain
explanation (EN/PT) *before* anything happens. Safety is not a
switch: weapons/war/mass destruction, disabling safety and
unsupervised real motion stay red even if the policy tries to allow
them. Spending, sending, deleting and moving a robot ask first unless
the owner allowed that exact action (spending also needs a limit
above the amount). Unknown actions ask first. Green in the simulator
is never permission to execute anything real.

## 3. Continuous fuzzing

`run_fuzz_campaign(seed, cases)` throws mutated, hostile text at the
policy parser/simulator, the audit chain and the refusal check, and
verifies the invariants: no crashes, dangerous requests never green,
hard-never actions always red, tampered audit entries never verify.
Same seed = same campaign, so any failure reproduces exactly.
`.github/workflows/fuzz.yml` runs it weekly and on demand in CI.

---

# Auditoria à prova de adulteração, política do dono legível, fuzzing contínuo

Três peças de confiança, tudo offline, só plano/conferência. Nada
executa, envia, gasta, apaga, move ou conecta.

1. **Auditoria:** cada registro carrega o hash do anterior; editar,
   apagar, inserir ou trocar a ordem quebra a verificação. Guardar o
   checkpoint (resumo) em outro lugar prova que o registro é o mesmo.
   Limite honesto: torna a adulteração *detectável*, não impede quem
   reescreve tudo e todos os checkpoints. Segredos são recusados.
2. **Política do dono:** texto simples que a pessoa lê e edita
   (`allow:`, `ask_first:`, `never:`, `max_spend:`...). O simulador
   responde verde/amarelo/vermelho com explicação simples antes de
   qualquer ação. Segurança não é interruptor: armas/guerra, desligar
   segurança e movimento real sem supervisão continuam vermelhos mesmo
   se a política tentar permitir. Gastar/enviar/apagar/mover pergunta
   antes, salvo permissão exata do dono (gastar exige limite).
3. **Fuzzing contínuo:** campanha com semente fixa joga texto hostil
   mutado no parser da política, na auditoria e na recusa, conferindo
   que nada quebra, pedido perigoso nunca fica verde e registro
   adulterado nunca verifica. Roda toda semana no CI
   (`.github/workflows/fuzz.yml`) e sob demanda.
