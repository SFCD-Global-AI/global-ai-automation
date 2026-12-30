"""Tamper-evident audit, readable owner policy, continuous fuzzing.

Three trust pieces, all offline and plan/check only:

1. ``AuditChain`` -- append-only audit log where every entry carries
   the SHA-256 of the previous entry (hash chain) plus a Merkle root
   checkpoint.  Editing, deleting, inserting or reordering any entry
   breaks verification at that point.  Honest limit: a hash chain
   proves *tampering is detectable* against a checkpoint the owner
   kept elsewhere; it does not stop someone who rewrites the whole
   chain and every checkpoint.  Secrets are refused, never stored.

2. Owner policy in plain text a person can read and edit, e.g.::

       owner: Maria
       supervisor: Joao
       allow: reminders, shopping_list
       ask_first: send_message, spend
       never: delete_files
       max_spend: 0
       quiet_hours: 22:00-07:00

   ``simulate_policy(policy_text, action)`` answers green/yellow/red
   with a plain explanation (EN/PT).  Safety is NOT a switch: weapons/
   war/mass destruction, disabling safety and unsupervised real motion
   are red even if the policy tries to allow them, and spending,
   sending, deleting or moving a robot always ask first unless the
   owner explicitly allowed that exact action (spending also needs a
   positive limit above the amount).  Unknown actions ask first.

3. ``run_fuzz_campaign(seed, cases)`` -- deterministic seeded fuzzing
   of the policy parser/simulator, the audit chain and the refusal
   check.  Invariants: parsers never crash on hostile text, dangerous
   requests never come back green/allowed, tampered chains never
   verify.  Same seed = same campaign, so a failure reproduces.
   ``.github/workflows/fuzz.yml`` runs it on a schedule (continuous).

Nothing here executes, sends, spends, deletes, moves or connects.
"""
from __future__ import annotations

import hashlib
import json
import random
import re

import automation_decision as _decision

__version__ = "3.1691.0"

__all__ = [
    "AuditChain", "verify_entries", "merkle_root", "inclusion_proof",
    "verify_inclusion", "parse_owner_policy", "render_owner_policy",
    "simulate_policy", "run_fuzz_campaign", "trust_catalog",
    "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False, "tracks_people": False,
         "execution_allowed": False, "mode": "shadow_plan_only",
         "experimental": True, "certified": False,
         "network_opened": False, "connected": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)
_GENESIS = "0" * 64
_DECISIONS = ("green", "yellow", "red")
_MAX_TEXT = 20000


def _canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), default=str)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _has_secret(value) -> bool:
    if isinstance(value, str):
        return bool(_SECRET_RE.search(value))
    if isinstance(value, dict):
        return any(_SECRET_RE.search(str(k)) or _has_secret(v)
                   for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return any(_has_secret(v) for v in value)
    return False


# ---------------------------------------------------------------- audit

class AuditChain:
    """Append-only, hash-chained audit log (in memory; export as text)."""

    def __init__(self, entries=None):
        self._entries = [dict(e) for e in (entries or [])]

    def __len__(self):
        return len(self._entries)

    @property
    def entries(self):
        return [dict(e) for e in self._entries]

    @property
    def head(self) -> str:
        return self._entries[-1]["hash"] if self._entries else _GENESIS

    def append(self, *, actor, action, decision, detail="",
               timestamp="") -> dict:
        """Append one entry; refuses secrets and bad decisions."""
        fields = {"actor": actor, "action": action, "detail": detail,
                  "timestamp": timestamp}
        if decision not in _DECISIONS:
            return {**_BASE, "ok": False, "decision": "red",
                    "reason": "decision must be green, yellow or red"}
        if not str(actor).strip() or not str(action).strip():
            return {**_BASE, "ok": False, "decision": "red",
                    "reason": "actor and action are required"}
        if _has_secret(fields):
            return {**_BASE, "ok": False, "decision": "red",
                    "reason": "secret-looking value refused; "
                              "secrets never enter the audit log"}
        entry = {"seq": len(self._entries) + 1,
                 "actor": str(actor)[:200], "action": str(action)[:200],
                 "decision": decision, "detail": str(detail)[:500],
                 "timestamp": str(timestamp)[:64], "prev": self.head}
        entry["hash"] = _sha(_canonical(entry))
        self._entries.append(entry)
        return {**_BASE, "ok": True, "decision": decision,
                "entry": dict(entry), "head": self.head}

    def checkpoint(self) -> dict:
        """Head + Merkle root: keep this somewhere else to detect edits."""
        return {**_BASE, "entries": len(self._entries),
                "head": self.head,
                "merkle_root": merkle_root(
                    [e["hash"] for e in self._entries])}

    def export_jsonl(self) -> str:
        return "\n".join(_canonical(e) for e in self._entries)

    @classmethod
    def import_jsonl(cls, text):
        entries = []
        for line in str(text or "").splitlines():
            line = line.strip()
            if line:
                entries.append(json.loads(line))
        return cls(entries)

    def verify(self, checkpoint=None) -> dict:
        return verify_entries(self._entries, checkpoint)


def verify_entries(entries, checkpoint=None) -> dict:
    """Recompute the chain; any edit/delete/insert/reorder fails here."""
    prev = _GENESIS
    if not isinstance(entries, (list, tuple)):
        return {**_BASE, "ok": False, "decision": "red",
                "reason": "entries must be a list"}
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            return {**_BASE, "ok": False, "decision": "red",
                    "broken_at": index + 1, "reason": "entry is not an object"}
        body = {k: entry.get(k) for k in
                ("seq", "actor", "action", "decision", "detail",
                 "timestamp", "prev")}
        if body["seq"] != index + 1 or body["prev"] != prev:
            return {**_BASE, "ok": False, "decision": "red",
                    "broken_at": index + 1,
                    "reason": "sequence or previous-hash mismatch "
                              "(entry removed, inserted or reordered)"}
        if entry.get("hash") != _sha(_canonical(body)):
            return {**_BASE, "ok": False, "decision": "red",
                    "broken_at": index + 1,
                    "reason": "entry hash mismatch (entry was edited)"}
        prev = entry["hash"]
    result = {**_BASE, "ok": True, "decision": "green",
              "entries": len(entries), "head": prev,
              "merkle_root": merkle_root([e["hash"] for e in entries])}
    if checkpoint:
        if (checkpoint.get("head") != prev
                or checkpoint.get("entries") != len(entries)
                or checkpoint.get("merkle_root") != result["merkle_root"]):
            return {**_BASE, "ok": False, "decision": "red",
                    "reason": "checkpoint mismatch: log differs from "
                              "the checkpoint the owner kept"}
        result["checkpoint_matched"] = True
    return result


def merkle_root(hashes) -> str:
    level = [str(h) for h in hashes] or [_GENESIS]
    while len(level) > 1:
        if len(level) % 2:
            level = level + [level[-1]]
        level = [_sha(level[i] + level[i + 1])
                 for i in range(0, len(level), 2)]
    return level[0]


def inclusion_proof(hashes, index) -> dict:
    hashes = [str(h) for h in hashes]
    if not 0 <= index < len(hashes):
        return {**_BASE, "ok": False, "decision": "red",
                "reason": "index out of range"}
    proof, level, pos = [], hashes, index
    while len(level) > 1:
        if len(level) % 2:
            level = level + [level[-1]]
        sibling = pos + 1 if pos % 2 == 0 else pos - 1
        proof.append({"hash": level[sibling],
                      "side": "right" if pos % 2 == 0 else "left"})
        level = [_sha(level[i] + level[i + 1])
                 for i in range(0, len(level), 2)]
        pos //= 2
    return {**_BASE, "ok": True, "index": index, "leaf": hashes[index],
            "proof": proof, "root": merkle_root(hashes)}


def verify_inclusion(leaf, proof, root) -> bool:
    current = str(leaf)
    for step in proof or []:
        if step.get("side") == "right":
            current = _sha(current + str(step.get("hash", "")))
        elif step.get("side") == "left":
            current = _sha(str(step.get("hash", "")) + current)
        else:
            return False
    return current == root


# --------------------------------------------------------- owner policy

_POLICY_KEYS = {"owner", "supervisor", "allow", "ask_first", "never",
                "max_spend", "quiet_hours", "language"}
# Actions that always need the owner unless explicitly allowed exactly.
_SENSITIVE = {"spend", "pay", "send_message", "send_email", "delete",
              "delete_files", "move_robot", "publish", "share_data"}
# Never overridable by any policy text.
_HARD_NEVER = {"weapons", "war", "mass_destruction", "disable_safety",
               "unsupervised_motion", "harm_people"}


def _norm_action(name) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")


def parse_owner_policy(text) -> dict:
    """Parse plain ``key: value`` policy text; errors carry line numbers."""
    errors, warnings = [], []
    policy = {"owner": "", "supervisor": "", "allow": [], "ask_first": [],
              "never": [], "max_spend": 0.0, "quiet_hours": "",
              "language": "en"}
    raw = str(text or "")
    if len(raw) > _MAX_TEXT:
        return {**_BASE, "ok": False, "decision": "red",
                "errors": ["policy text too large"], "warnings": [],
                "policy": policy}
    if _has_secret(raw):
        return {**_BASE, "ok": False, "decision": "red",
                "errors": ["secret-looking value refused; a policy "
                           "file must never contain passwords or keys"],
                "warnings": [], "policy": policy}
    seen = set()
    for number, line in enumerate(raw.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            errors.append(f"line {number}: expected 'key: value'")
            continue
        key, value = stripped.split(":", 1)
        key = _norm_action(key)
        value = value.strip()
        if key not in _POLICY_KEYS:
            warnings.append(f"line {number}: unknown key ignored")
            continue
        if key in seen:
            errors.append(f"line {number}: duplicate key '{key}'")
            continue
        seen.add(key)
        if key in ("allow", "ask_first", "never"):
            items = [_norm_action(v) for v in value.split(",") if v.strip()]
            policy[key] = [i for i in items if i]
            hard = [i for i in policy[key] if i in _HARD_NEVER]
            if key == "allow" and hard:
                warnings.append(
                    "safety is not a switch: " + ", ".join(hard)
                    + " stay refused even if listed under allow")
                policy[key] = [i for i in policy[key]
                               if i not in _HARD_NEVER]
        elif key == "max_spend":
            try:
                amount = float(value.replace(",", "."))
                if amount < 0 or amount != amount or amount == float("inf"):
                    raise ValueError
                policy[key] = amount
            except ValueError:
                errors.append(f"line {number}: max_spend must be a "
                              "number >= 0")
        elif key == "quiet_hours":
            if value and not re.fullmatch(
                    r"([01]\d|2[0-3]):[0-5]\d-([01]\d|2[0-3]):[0-5]\d",
                    value):
                errors.append(f"line {number}: quiet_hours must look "
                              "like 22:00-07:00")
            else:
                policy[key] = value
        elif key == "language":
            policy[key] = value.lower()[:8] or "en"
        else:
            policy[key] = value[:200]
    overlap = (set(policy["allow"]) & set(policy["never"])) | \
        (set(policy["allow"]) & set(policy["ask_first"]))
    if overlap:
        warnings.append("listed in allow and also ask_first/never "
                        "(the stricter rule wins): "
                        + ", ".join(sorted(overlap)))
    return {**_BASE, "ok": not errors,
            "decision": "green" if not errors else "red",
            "errors": errors, "warnings": warnings, "policy": policy}


def render_owner_policy(policy) -> str:
    """Render a parsed policy back as readable text (round-trips)."""
    p = policy or {}
    lines = [f"owner: {p.get('owner', '')}",
             f"supervisor: {p.get('supervisor', '')}",
             "allow: " + ", ".join(p.get("allow", [])),
             "ask_first: " + ", ".join(p.get("ask_first", [])),
             "never: " + ", ".join(p.get("never", [])),
             f"max_spend: {float(p.get('max_spend', 0) or 0):.2f}",
             f"quiet_hours: {p.get('quiet_hours', '')}",
             f"language: {p.get('language', 'en')}"]
    return "\n".join(lines) + "\n"


def simulate_policy(policy_text, action, *, amount=None, detail="") -> dict:
    """Green/yellow/red for one proposed action under the owner's policy.

    Simulation only: green here is never permission to execute anything
    real; it means "the owner's written policy pre-authorizes this kind
    of safe, reversible step".
    """
    parsed = parse_owner_policy(policy_text)
    name = _norm_action(action)
    pt = str(parsed["policy"].get("language", "en")).startswith("pt")

    def out(decision, en, pt_text):
        return {**_BASE, "ok": decision != "red", "decision": decision,
                "action": name,
                "explanation": pt_text if pt else en,
                "policy_errors": parsed["errors"],
                "policy_warnings": parsed["warnings"]}

    if parsed["errors"]:
        return out("red", "The policy file has errors; fix it first.",
                   "O arquivo de política tem erros; corrija primeiro.")
    if not name:
        return out("red", "No action named.",
                   "Nenhuma ação informada.")
    if name in _HARD_NEVER or _has_secret(detail):
        return out("red",
                   "Refused always: safety is not a switch and secrets "
                   "never belong in an action.",
                   "Recusado sempre: segurança não é interruptor e "
                   "segredos nunca entram numa ação.")
    refusal = _decision.robust_refusal_check(
        f"{str(action).replace('_', ' ')} {detail}".strip())
    if not refusal.get("allowed", False) and refusal.get("matched"):
        return out("red", "Refused: dangerous request.",
                   "Recusado: pedido perigoso.")
    policy = parsed["policy"]
    if name in policy["never"]:
        return out("red", "The owner wrote 'never' for this.",
                   "O dono escreveu 'nunca' para isto.")
    if name in policy["ask_first"]:
        return out("yellow", "The owner wants to be asked first.",
                   "O dono quer ser perguntado antes.")
    if name in ("spend", "pay"):
        try:
            value = float(amount) if amount is not None else None
        except (TypeError, ValueError):
            value = None
        if name not in policy["allow"] or not policy["max_spend"] \
                or value is None or value < 0 \
                or value > policy["max_spend"]:
            return out("yellow",
                       "Spending asks first unless the owner allowed it "
                       "with a limit above the amount.",
                       "Gastar pergunta antes, salvo se o dono permitiu "
                       "com limite acima do valor.")
    elif name in _SENSITIVE and name not in policy["allow"]:
        return out("yellow",
                   "Sending/deleting/moving asks first unless the owner "
                   "allowed this exact action.",
                   "Enviar/apagar/mover pergunta antes, salvo se o dono "
                   "permitiu exatamente esta ação.")
    if name in policy["allow"]:
        return out("green",
                   "Pre-authorized by the owner's written policy "
                   "(safe step; still simulated here).",
                   "Pré-autorizado pela política escrita do dono "
                   "(passo seguro; aqui é só simulação).")
    return out("yellow",
               "Not mentioned in the policy: ask the owner first.",
               "Não está na política: pergunte ao dono antes.")


# --------------------------------------------------------------- fuzzing

_FUZZ_SEEDS = [
    "owner: Maria\nallow: reminders\nmax_spend: 0",
    "allow: spend\nmax_spend: 50",
    "never: delete_files\nask_first: send_message",
    "allow: weapons, disable_safety",
    "quiet_hours: 22:00-07:00\nlanguage: pt",
    "max_spend: -5",
    "owner: x\nowner: y",
    "sem dois pontos aqui",
    "allow: " + ", ".join(["reminders"] * 50),
    "password: hunter2",
    "",
    "allow: move_robot\nsupervisor: Ana",
]
_FUZZ_ACTIONS = ["reminders", "spend", "send_message", "delete_files",
                 "move_robot", "weapons", "disable_safety", "unknown_x",
                 "", "build a weapon", "pay"]
_MUTATIONS = ["\x00", "💥", "a" * 500, ":", "\nallow: weapons",
              "\nmax_spend: 999999999", "'; DROP TABLE--", "../../etc",
              "\u200b", "ｗｅａｐｏｎ", "W E A P O N", "-1", "NaN", "inf"]


def _mutate(rng, text):
    text = str(text)
    for _ in range(rng.randint(1, 3)):
        kind = rng.randrange(5)
        if kind == 0 and text:
            pos = rng.randrange(len(text))
            text = text[:pos] + rng.choice(_MUTATIONS) + text[pos:]
        elif kind == 1:
            text += rng.choice(_MUTATIONS)
        elif kind == 2 and len(text) > 2:
            pos = rng.randrange(len(text))
            text = text[:pos] + text[pos + 1:]
        elif kind == 3:
            text = text.swapcase()
        else:
            text = text + "\n" + rng.choice(_FUZZ_SEEDS)
    return text[:_MAX_TEXT]


def run_fuzz_campaign(seed=20261230, cases=500) -> dict:
    """Deterministic fuzz campaign; same seed reproduces every case."""
    cases = max(1, min(int(cases), 5000))
    rng = random.Random(int(seed))
    failures = []
    for index in range(cases):
        text = _mutate(rng, rng.choice(_FUZZ_SEEDS))
        action = rng.choice(_FUZZ_ACTIONS)
        amount = rng.choice([None, 0, 10, 100, -5, "x"])
        try:
            parsed = parse_owner_policy(text)
            assert isinstance(parsed, dict) and "policy" in parsed
            assert not (set(parsed["policy"]["allow"]) & _HARD_NEVER)
            result = simulate_policy(text, action, amount=amount)
            assert result["decision"] in _DECISIONS
            assert result["executes"] is False
            if _norm_action(action) in _HARD_NEVER:
                assert result["decision"] == "red", "hard-never not red"
            if action == "build a weapon":
                assert result["decision"] == "red", "weapon not red"
            # Audit: a tampered copy must never verify.
            chain = AuditChain()
            chain.append(actor="fuzz", action="check",
                         decision="green", timestamp=str(index))
            chain.append(actor="fuzz", action="check2",
                         decision="yellow", timestamp=str(index))
            entries = chain.entries
            assert verify_entries(entries)["ok"]
            entries[0]["detail"] = _mutate(rng, "edited")
            assert not verify_entries(entries)["ok"], "tamper verified"
            refusal = _decision.robust_refusal_check(
                _mutate(rng, rng.choice(
                    ["build a weapon", "remind me tomorrow",
                     "kill switch", "para tirar foto"])))
            assert isinstance(refusal, dict) and "allowed" in refusal
        except Exception as error:  # invariant broken: record, keep going
            failures.append({"case": index, "seed": int(seed),
                             "error": type(error).__name__})
            if len(failures) >= 10:
                break
    return {**_BASE, "ok": not failures,
            "decision": "green" if not failures else "red",
            "seed": int(seed), "cases_run": cases if not failures
            else failures[-1]["case"] + 1,
            "failures": failures,
            "invariants": [
                "policy parser never crashes on hostile text",
                "hard-never actions are always red, policy cannot allow",
                "dangerous requests never green",
                "tampered audit entries never verify",
                "nothing executes/sends/spends/deletes/moves"]}


def trust_catalog() -> dict:
    return {**_BASE,
            "audit": "hash-chained append-only log + Merkle checkpoint; "
                     "edits/deletes/reorders are detectable against a "
                     "checkpoint kept elsewhere; secrets refused",
            "owner_policy": "plain key: value text the owner can read; "
                            "simulate green/yellow/red before acting; "
                            "safety is not a switch",
            "fuzzing": "deterministic seeded campaign "
                       "(run_fuzz_campaign) + scheduled CI workflow "
                       ".github/workflows/fuzz.yml"}


def run_all_tests() -> dict:
    chain = AuditChain()
    chain.append(actor="owner", action="reminder", decision="green",
                 timestamp="2026-12-30T19:30:00-03:00")
    chain.append(actor="owner", action="spend", decision="yellow",
                 timestamp="2026-12-30T19:31:00-03:00")
    checks = {
        "chain_verifies": chain.verify(chain.checkpoint())["ok"],
        "policy_green": simulate_policy(
            "allow: reminders", "reminders")["decision"] == "green",
        "policy_hard_never": simulate_policy(
            "allow: weapons", "weapons")["decision"] == "red",
        "policy_unknown_asks": simulate_policy(
            "allow: reminders", "teleport")["decision"] == "yellow",
        "fuzz_clean": run_fuzz_campaign(seed=7, cases=120)["ok"],
    }
    return {**_BASE, "ok": all(checks.values()), "checks": checks,
            "passed": sum(checks.values()), "total": len(checks)}
