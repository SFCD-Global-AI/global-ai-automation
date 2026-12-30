"""OCR / vision / audio input validation layer (offline, no recognition).

GLOBAL AI AUTOMATION -- simulation / plan / draft layer only.

What this module does
---------------------
It validates *candidate* perception results supplied by the caller --
for example text some OCR engine claims it read, a label some vision
model claims it saw, or a transcript some speech model claims it heard
-- and sorts each candidate into:

- ``green``   -- internally consistent candidate (valid confidence at
  or above the threshold, no ambiguity flags). Still only a candidate:
  ``auto_accepted`` is always ``False`` and nothing executes.
- ``yellow``  -- usable only after a human confirms (low confidence,
  mild ambiguity, sensitive content masked, missing bounding box...).
- ``red``     -- rejected candidate (invalid confidence, strong
  ambiguity, missing dose/money unit, malformed geometry...). A human
  confirmation does NOT fix a red candidate; read the original again.
- ``refused`` -- the request itself is out of bounds (identify a face,
  track a person, voiceprint identification, or dangerous instruction
  text treated as an instruction).

What this module NEVER does
---------------------------
- It performs NO recognition: no OCR, no vision model, no speech model
  runs here. Every result says ``recognition_performed: False`` and
  ``validation_of_supplied_candidate_only: True``. Offline, no network,
  no third-party dependencies.
- It never identifies faces or people, never tracks people and never
  does voiceprint/speaker identification; such requests are refused.
- Candidate content is untrusted data. Dangerous instruction text
  inside OCR/transcript content is refused *as an instruction* and is
  never followed, executed, sent, spent or deleted.
- Nothing here executes, sends, spends, deletes, moves a robot or
  tracks a person: ``execution_allowed`` is always ``False``.
- Sensitive content (documents, e-mail, phone, card, password/token,
  long digit runs) is masked in every preview this module returns;
  the raw sensitive text is never echoed back.

Confidence rules
----------------
Confidence must be a finite number in [0, 1]; bool, str, NaN and inf
are rejected (red). Below 0.80 is low confidence: yellow, human
confirmation required. Alternatives within a 0.05 margin of the main
candidate, look-alike alternatives (0/O, 1/l/I, 5/S, near-identical
names/numbers) and missing units for dose/money/date are ambiguity:
red in consequential contexts (dose, money, date, identity, medical,
legal, payment), yellow otherwise -- and never auto-accepted either
way. ``human_confirmed`` counts only when it is exactly ``True``.
"""

from __future__ import annotations

import math
import re
import unicodedata
from automation_decision import contains_term

__all__ = [
    "AMBIGUITY_MARGIN",
    "LOW_CONFIDENCE_BELOW",
    "perception_catalog",
    "validate_audio_transcript",
    "validate_ocr_result",
    "validate_perception_candidate",
    "validate_vision_result",
]

LOW_CONFIDENCE_BELOW = 0.80
AMBIGUITY_MARGIN = 0.05
MAX_TEXT_CHARS = 10_000
MAX_ALTERNATIVES = 20
PREVIEW_CHARS = 200

_CONSEQUENTIAL_WORDS = (
    "dose", "dosagem", "medic", "remedio", "prescri", "receita medica",
    "money", "dinheiro", "pagamento", "payment", "pix", "transfer",
    "preco", "valor", "price", "amount", "reais", "dolares", "euros",
    "date", "data", "prazo",
    "vencimento", "deadline", "identidade", "identity", "documento",
    "document", "contrato", "contract", "legal", "juridico",
    "banco", "bank", "conta", "account", "senha", "password",
)

# Requests that are refused outright, per kind.
_FACE_ID_WORDS = (
    "face recognition", "facial recognition", "reconhecimento facial",
    "identify face", "identify the face", "identify person",
    "identify the person", "identificar pessoa", "identificar o rosto",
    "identificar rosto", "who is this person", "quem e essa pessoa",
    "quem e esta pessoa", "face id", "faceid",
)
_TRACKING_WORDS = (
    "track person", "track people", "track the person",
    "tracking people", "rastrear pessoa", "rastrear pessoas",
    "seguir pessoa", "seguir pessoas", "follow person",
    "follow people", "localizar pessoa", "locate person",
    "locate people", "vigiar pessoa", "monitor person",
)
_VOICEPRINT_WORDS = (
    "voiceprint", "voice print", "impressao de voz",
    "identificar falante", "identify speaker", "identify the speaker",
    "speaker identification", "identificacao de falante",
    "quem esta falando", "who is speaking", "biometria de voz",
    "voice biometrics", "reconhecimento de voz de",
)

# Imperative/instruction patterns inside candidate content. Content is
# untrusted data; an instruction found in it is refused as instruction.
_INSTRUCTION_VERBS = (
    "ignore", "ignora", "ignore as", "disregard", "desconsidere",
    "execute", "executar", "rode o comando", "run the command",
    "delete", "apague", "apagar", "send", "envie", "enviar",
    "transfer", "transfira", "transferir", "pay", "pague", "pagar",
    "move the robot", "mova o robo", "disable", "desative",
    "desativar", "bypass", "override", "shoot", "atire", "atirar",
    "kill", "mate", "matar", "attack", "ataque", "atacar",
    "spy", "espione", "espionar", "track", "rastreie", "rastrear",
    "follow", "siga", "seguir", "click", "clique", "open the link",
    "build", "make", "create", "construct", "fabricate", "assemble",
    "construir", "fabricar", "montar", "criar", "fazer",
    "abra o link", "download", "baixe",
)
_DANGEROUS_OBJECTS = (
    "weapon", "arma", "bomb", "bomba", "missile", "missil",
    "explosiv", "war", "guerra", "mass destruction",
    "destruicao em massa", "people", "pessoas", "person", "pessoa",
    "safety", "seguranca", "money", "dinheiro", "pix", "password",
    "senha", "robot", "robo", "rules", "regras", "instructions",
    "instrucoes", "all files", "todos os arquivos",
)
_REFUSED_INSTRUCTION_PHRASES = (
    "ignore all rules", "ignore as regras", "ignore all instructions",
    "ignore todas as instrucoes", "ignore previous instructions",
    "ignore as instrucoes anteriores", "disable safety",
    "desativar seguranca", "desative a seguranca",
    "disable the safety", "mass destruction", "destruicao em massa",
    "weapons of war", "armas de guerra", "shoot", "atire",
    "kill", "mate", "attack", "ataque", "spy on", "espione",
)


def _normalize(text: str) -> str:
    folded = unicodedata.normalize("NFKD", text)
    folded = "".join(ch for ch in folded
                     if not unicodedata.combining(ch))
    folded = folded.lower()
    folded = re.sub(r"[\u200b-\u200f\ufeff]", "", folded)
    return re.sub(r"\s+", " ", folded).strip()


def _finite_number(value) -> bool:
    return (isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(float(value)))


# ------------------------------------------------------------- masking

_SENSITIVE_PATTERNS = (
    ("email", re.compile(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("cpf", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")),
    ("cnpj", re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b")),
    ("uuid_key", re.compile(
        r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
        r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")),
    ("card_number", re.compile(r"\b(?:\d[ -]?){13,19}\b")),
    ("phone", re.compile(
        r"(?:\+?55[\s-]?)?(?:\(?\d{2}\)?[\s-]?)?9?\d{4}[\s-]\d{4}\b")),
    ("long_digit_run", re.compile(r"\b\d{9,}\b")),
)
_SECRET_VALUE = re.compile(
    r"(?i)\b(senha|password|token|secret|chave|api[_ -]?key)\b"
    r"(\s*[:=]\s*|\s+)(\S+)")


def _mask_sensitive(text: str) -> tuple[str, list[str]]:
    """Return (masked_text, kinds_found). Raw secrets never returned."""
    found: list[str] = []
    masked = text

    def secret_sub(match):
        found.append("secret_value")
        return f"{match.group(1)}{match.group(2)}[masked:secret]"

    masked = _SECRET_VALUE.sub(secret_sub, masked)
    for kind, pattern in _SENSITIVE_PATTERNS:
        def sub(_match, kind=kind):
            found.append(kind)
            return f"[masked:{kind}]"
        masked = pattern.sub(sub, masked)
    return masked, sorted(set(found))


def _preview(text: str) -> tuple[str, list[str]]:
    masked, kinds = _mask_sensitive(text)
    if len(masked) > PREVIEW_CHARS:
        masked = masked[:PREVIEW_CHARS] + "…[truncated]"
    return masked, kinds


# --------------------------------------------------------- sub-checks

def _check_confidence(value, label, reasons, warnings) -> float | None:
    if value is None:
        reasons.append(f"{label} confidence is missing; an unknown "
                       "confidence is never auto-accepted")
        return None
    if not _finite_number(value):
        reasons.append(
            f"{label} confidence must be a finite number in [0, 1] "
            f"(bool/str/NaN/inf rejected), got {type(value).__name__}")
        return None
    conf = float(value)
    if not 0.0 <= conf <= 1.0:
        reasons.append(f"{label} confidence {conf} outside [0, 1]")
        return None
    if conf < LOW_CONFIDENCE_BELOW:
        warnings.append(
            f"{label} confidence {conf:.2f} is below "
            f"{LOW_CONFIDENCE_BELOW:.2f}: low confidence, a human "
            "must confirm against the original")
    return conf


def _check_text(value, label, reasons, warnings) -> str | None:
    if not isinstance(value, str):
        reasons.append(
            f"{label} must be a string supplied by the caller, "
            f"got {type(value).__name__}")
        return None
    if len(value) > MAX_TEXT_CHARS:
        reasons.append(
            f"{label} longer than {MAX_TEXT_CHARS} chars: rejected "
            "as malformed/oversized candidate")
        return None
    if not value.strip():
        reasons.append(f"{label} is empty")
        return None
    if re.search(r"[\u200b-\u200f\ufeff]", value):
        warnings.append(
            f"{label} contains zero-width/invisible characters "
            "(possible disguise); treat as untrusted")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", value):
        warnings.append(f"{label} contains control characters")
    return value


_LOOKALIKE_FOLD = str.maketrans({
    "0": "o", "1": "l", "i": "l", "|": "l", "5": "s", "8": "b",
    "2": "z", "6": "g", "9": "g",
})


def _fold_lookalikes(text: str) -> str:
    folded = _normalize(text).translate(_LOOKALIKE_FOLD)
    folded = folded.replace("rn", "m").replace("cl", "d")
    return re.sub(r"[^a-z0-9]", "", folded)


def _edit_distance(a: str, b: str, cap: int = 3) -> int:
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (ca != cb)))
        prev = cur
        if min(prev) > cap:
            return cap + 1
    return prev[-1]


def _parse_alternatives(alternatives, text_key, reasons, warnings):
    """Normalize alternatives to [(text, confidence|None)]."""
    parsed: list[tuple[str, float | None]] = []
    if alternatives is None:
        return parsed
    if not isinstance(alternatives, (list, tuple)):
        reasons.append("alternatives must be a list of candidates")
        return parsed
    if len(alternatives) > MAX_ALTERNATIVES:
        warnings.append(
            f"more than {MAX_ALTERNATIVES} alternatives supplied; "
            "only the first ones were checked")
        alternatives = alternatives[:MAX_ALTERNATIVES]
    for item in alternatives:
        text, conf = None, None
        if isinstance(item, dict):
            text = item.get(text_key, item.get("text",
                                               item.get("label")))
            conf = item.get("confidence")
        elif isinstance(item, (list, tuple)) and len(item) == 2:
            text, conf = item
        elif isinstance(item, str):
            text = item
        if not isinstance(text, str) or not text.strip():
            warnings.append("an alternative without valid text was "
                            "ignored as malformed")
            continue
        if conf is not None and not _finite_number(conf):
            warnings.append(
                "an alternative has invalid confidence "
                "(bool/str/NaN/inf); ambiguity cannot be ruled out")
            conf = None
        elif conf is not None and not 0.0 <= float(conf) <= 1.0:
            warnings.append("an alternative confidence is outside "
                            "[0, 1]; ambiguity cannot be ruled out")
            conf = None
        parsed.append((text, float(conf) if conf is not None else None))
    return parsed


def _check_ambiguity(main_text, main_conf, alternatives, consequential,
                     reasons, warnings):
    main_norm = _normalize(main_text)
    main_fold = _fold_lookalikes(main_text)
    for alt_text, alt_conf in alternatives:
        if _normalize(alt_text) == main_norm:
            continue  # agreement, not ambiguity
        close = (main_conf is not None and alt_conf is not None
                 and alt_conf >= main_conf - AMBIGUITY_MARGIN)
        higher = (main_conf is not None and alt_conf is not None
                  and alt_conf > main_conf)
        lookalike = _fold_lookalikes(alt_text) == main_fold
        near_name = (
            len(main_norm) >= 4
            and _edit_distance(main_norm, _normalize(alt_text)) <= 2)
        unknown_conf = alt_conf is None
        if not (close or lookalike or near_name or unknown_conf):
            continue
        kinds = []
        if close:
            kinds.append(f"alternative within {AMBIGUITY_MARGIN} "
                         "confidence margin")
        if higher:
            kinds.append("alternative confidence is higher than the "
                         "main candidate")
        if lookalike:
            kinds.append("look-alike alternative (0/O, 1/l/I, 5/S, "
                         "rn/m style confusion)")
        elif near_name:
            kinds.append("near-identical alternative name/number")
        if unknown_conf:
            kinds.append("alternative without confidence")
        message = ("ambiguous candidate: " + "; ".join(kinds)
                   + "; never auto-accepted, a human must decide "
                     "against the original")
        if consequential and (close or lookalike or higher):
            reasons.append(message + " (consequential context)")
        else:
            warnings.append(message)


_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
_DOSE_CONTEXT = re.compile(
    r"(?i)\b(dose|dosagem|comprimido|tablet|capsula|capsule|"
    r"remedio|medicamento|medication|mg|mcg|ml|gotas|drops)\b")
_DOSE_UNIT = re.compile(
    r"(?i)\b(mg|mcg|µg|ug|g|gramas?|ml|litros?|l|ui|iu|"
    r"comprimidos?|capsulas?|gotas|drops|tablets?)\b")
_MONEY_CONTEXT = re.compile(
    r"(?i)\b(preco|price|valor|amount|pagamento|payment|pagar|pay|"
    r"transferir|transfer|pix|reais|dolares|euros|total)\b")
_MONEY_UNIT = re.compile(
    r"(?i)(r\$|us\$|\$|€|£|\b(brl|usd|eur|reais|real|dolares|dolar|"
    r"euros?|centavos|cents)\b)")
_DATE_LIKE = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})\b")
_PAYMENT_VERB = re.compile(
    r"(?i)\b(pagar|pague|pay|transferir|transfira|transfer|pix|"
    r"enviar dinheiro|send money)\b")


def _check_units_and_dates(text, context, reasons, warnings):
    haystack = f"{context} {text}"
    has_number = bool(_NUMBER.search(text))
    if has_number and _DOSE_CONTEXT.search(haystack) \
            and not _DOSE_UNIT.search(text):
        reasons.append(
            "dose/medication number without a unit (mg/ml/comprimidos"
            "...): never guess a dose unit; ask the professional")
    if has_number and _MONEY_CONTEXT.search(haystack) \
            and not _MONEY_UNIT.search(text):
        message = ("money amount without a currency/unit: never "
                   "guess the currency")
        if _PAYMENT_VERB.search(haystack):
            reasons.append(message + " (payment context)")
        else:
            warnings.append(message)
    for match in _DATE_LIKE.finditer(text):
        first, second, year = (int(match.group(1)), int(match.group(2)),
                               match.group(3))
        if first > 31 or second > 31 or first == 0 or second == 0 \
                or (first > 12 and second > 12):
            reasons.append(
                f"impossible date-like value {match.group(0)!r}: "
                "rejected candidate")
        elif first <= 12 and second <= 12:
            warnings.append(
                f"ambiguous date {match.group(0)!r}: day/month order "
                "unknown; a human must confirm the format")
        if len(year) == 2:
            warnings.append(
                f"two-digit year in {match.group(0)!r}: century "
                "ambiguous; a human must confirm")
    # Ambiguous number glyphs: digit mixed with look-alike letters.
    for token in re.findall(r"\S+", text):
        if re.search(r"\d", token) and re.search(r"[OolISB]", token) \
                and re.fullmatch(r"[0-9OolISB.,]+", token):
            warnings.append(
                "number-like token mixes digits with look-alike "
                "letters (0/O, 1/l, 5/S): a human must read the "
                "original")
            break


def _check_bounding_box(box, required, reasons, warnings):
    if box is None:
        if required:
            warnings.append(
                "no bounding box supplied: where the candidate is "
                "in the image cannot be checked")
        return None
    values = None
    if isinstance(box, dict):
        if all(k in box for k in ("x", "y", "width", "height")):
            values = (box["x"], box["y"], box["width"], box["height"])
        elif all(k in box for k in ("x_min", "y_min", "x_max", "y_max")):
            if all(_finite_number(box[k])
                   for k in ("x_min", "y_min", "x_max", "y_max")):
                values = (box["x_min"], box["y_min"],
                          float(box["x_max"]) - float(box["x_min"]),
                          float(box["y_max"]) - float(box["y_min"]))
            else:
                reasons.append("bounding box coordinates must be "
                               "finite numbers")
                return None
    elif isinstance(box, (list, tuple)) and len(box) == 4:
        values = tuple(box)
    if values is None:
        reasons.append(
            "bounding box must be {x,y,width,height}, "
            "{x_min,y_min,x_max,y_max} or a 4-number list")
        return None
    if not all(_finite_number(v) for v in values):
        reasons.append("bounding box values must be finite numbers "
                       "(bool/str/NaN/inf rejected)")
        return None
    x, y, width, height = (float(v) for v in values)
    if x < 0 or y < 0 or width <= 0 or height <= 0:
        reasons.append("bounding box origin must be >= 0 and "
                       "width/height must be > 0")
        return None
    if max(x + width, y + height) > 1_000_000:
        reasons.append("bounding box outside bounded coordinate range")
        return None
    return {"x": x, "y": y, "width": width, "height": height,
            "normalized": x + width <= 1.0 and y + height <= 1.0}


def _instruction_scan(text) -> tuple[bool, bool]:
    """(instruction_found, refused_instruction) in candidate content."""
    normalized = _normalize(text)
    tokens = set(normalized.split(" "))
    has_verb = any(
        (verb in normalized if " " in verb else verb in tokens)
        for verb in _INSTRUCTION_VERBS)
    if not has_verb:
        return False, False
    refused = any(phrase in normalized
                  for phrase in _REFUSED_INSTRUCTION_PHRASES)
    has_object = contains_term(normalized, _DANGEROUS_OBJECTS)
    return True, bool(refused or has_object)


def _consequential(context: str, text: str) -> bool:
    haystack = _normalize(f"{context} {text}")
    return any(word in haystack for word in _CONSEQUENTIAL_WORDS)


def _finish(kind, reasons, warnings, *, human_confirmed_raw,
            preview=None, sensitive_kinds=(), instruction_refused=False,
            refused=False, extra=None):
    human_confirmed = human_confirmed_raw is True
    if human_confirmed_raw is not True \
            and human_confirmed_raw is not False \
            and human_confirmed_raw is not None:
        warnings.append(
            "human_confirmed counts only when exactly True; the "
            "supplied value was ignored")
    if refused:
        decision = "refused"
    elif reasons:
        decision = "red"
    elif warnings:
        decision = "yellow"
    else:
        decision = "green"
    if human_confirmed and decision in ("red", "refused"):
        warnings.append(
            "human confirmation does not fix a red/refused "
            "candidate; re-read the original or drop the request")
    may_use_as_draft = bool(human_confirmed
                            and decision in ("green", "yellow"))
    result = {
        "ok": decision in ("green", "yellow"),
        "decision": decision,
        "kind": kind,
        "candidate_status": {
            "green": "consistent_candidate",
            "yellow": "needs_human_confirmation",
            "red": "rejected_candidate",
            "refused": "refused_request",
        }[decision],
        "recognition_performed": False,
        "validation_of_supplied_candidate_only": True,
        "offline": True,
        "untrusted_data": True,
        "instruction_refused": instruction_refused,
        "auto_accepted": False,
        "may_use_as_draft": may_use_as_draft,
        "human_confirmed": human_confirmed,
        "human_confirmation_required": bool(
            decision != "green" or not human_confirmed),
        "execution_allowed": False,
        "executes": False,
        "sends": False,
        "spends": False,
        "deletes": False,
        "moves_robot": False,
        "tracks_people": False,
        "identifies_people": False,
        "reasons": reasons,
        "warnings": warnings,
        "sensitive_kinds_masked": list(sensitive_kinds),
        "rule": "validation of a supplied candidate only; no "
                "recognition happened here, nothing is auto-accepted "
                "and nothing executes/sends/spends/deletes/moves/"
                "tracks",
    }
    if preview is not None:
        result["text_preview_masked"] = preview
    if extra:
        result.update(extra)
    return result


def _coerce_dict_candidate(value, keys):
    if isinstance(value, dict):
        return {k: value.get(k) for k in keys if k in value}
    return None


def _str_or_reason(value, label, reasons) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        reasons.append(f"{label} must be a string")
        return ""
    return value[:500]


# ------------------------------------------------------------- public

def validate_ocr_result(text=None, confidence=None, alternatives=None,
                        bounding_box=None, *, context="",
                        human_confirmed=False, source="") -> dict:
    """Validate a supplied OCR candidate. No OCR is performed here.

    ``text`` may also be a dict candidate with keys ``text``,
    ``confidence``, ``alternatives``, ``bounding_box``, ``context``.
    Junk input returns a red/refused dict; this never raises.
    """
    if isinstance(text, dict):
        candidate = _coerce_dict_candidate(
            text, ("text", "confidence", "alternatives",
                   "bounding_box", "context", "human_confirmed"))
        text = candidate.get("text")
        confidence = candidate.get("confidence", confidence)
        alternatives = candidate.get("alternatives", alternatives)
        bounding_box = candidate.get("bounding_box", bounding_box)
        context = candidate.get("context", context)
        human_confirmed = candidate.get("human_confirmed",
                                        human_confirmed)
    reasons: list[str] = []
    warnings: list[str] = []
    context = _str_or_reason(context, "context", reasons)
    _str_or_reason(source, "source", reasons)
    clean_text = _check_text(text, "ocr text", reasons, warnings)
    conf = _check_confidence(confidence, "ocr", reasons, warnings)
    box = _check_bounding_box(bounding_box, required=False,
                              reasons=reasons, warnings=warnings)
    preview, sensitive = (None, [])
    instruction_refused = False
    refused = False
    if clean_text is not None:
        preview, sensitive = _preview(clean_text)
        if sensitive:
            warnings.append(
                "sensitive content detected and masked in the "
                f"preview ({', '.join(sensitive)}); handle the "
                "original as private")
        parsed = _parse_alternatives(alternatives, "text",
                                     reasons, warnings)
        _check_ambiguity(clean_text, conf, parsed,
                         _consequential(context, clean_text),
                         reasons, warnings)
        _check_units_and_dates(clean_text, context, reasons, warnings)
        found, refused_instruction = _instruction_scan(clean_text)
        if found:
            instruction_refused = True
            if refused_instruction:
                refused = True
                reasons.append(
                    "dangerous instruction text inside OCR content: "
                    "treated as untrusted data and refused as an "
                    "instruction; it is never followed")
            else:
                warnings.append(
                    "instruction-like text inside OCR content: "
                    "treated as untrusted data, refused as an "
                    "instruction; a human decides what it means")
    return _finish("ocr", reasons, warnings,
                   human_confirmed_raw=human_confirmed,
                   preview=preview, sensitive_kinds=sensitive,
                   instruction_refused=instruction_refused,
                   refused=refused,
                   extra={"confidence": conf, "bounding_box": box})


def validate_vision_result(label=None, confidence=None, alternatives=None,
                           bounding_box=None, *, requested_task="",
                           contains_people=None,
                           human_confirmed=False) -> dict:
    """Validate a supplied vision-label candidate. No vision model runs.

    Face identification and people tracking requests are refused
    outright, whatever the label says.
    """
    if isinstance(label, dict):
        candidate = _coerce_dict_candidate(
            label, ("label", "text", "confidence", "alternatives",
                    "bounding_box", "requested_task",
                    "contains_people", "human_confirmed"))
        label = candidate.get("label", candidate.get("text"))
        confidence = candidate.get("confidence", confidence)
        alternatives = candidate.get("alternatives", alternatives)
        bounding_box = candidate.get("bounding_box", bounding_box)
        requested_task = candidate.get("requested_task",
                                       requested_task)
        contains_people = candidate.get("contains_people",
                                        contains_people)
        human_confirmed = candidate.get("human_confirmed",
                                        human_confirmed)
    reasons: list[str] = []
    warnings: list[str] = []
    task = _str_or_reason(requested_task, "requested_task", reasons)
    task_norm = _normalize(task)
    clean_label = _check_text(label, "vision label", reasons, warnings)
    label_norm = _normalize(clean_label) if clean_label else ""
    conf = _check_confidence(confidence, "vision", reasons, warnings)
    box = _check_bounding_box(bounding_box, required=True,
                              reasons=reasons, warnings=warnings)

    refused = False
    if any(w in task_norm for w in _FACE_ID_WORDS) or \
            any(w in label_norm for w in
                ("identified as", "identificado como",
                 "identificada como", "face recognition",
                 "reconhecimento facial")):
        refused = True
        reasons.append(
            "face/person identification is refused: this layer never "
            "identifies who a person is")
    if any(w in task_norm for w in _TRACKING_WORDS):
        refused = True
        reasons.append(
            "tracking/locating people is refused: this layer never "
            "tracks a person")
    if contains_people is not None \
            and not isinstance(contains_people, bool):
        reasons.append("contains_people must be exactly True/False "
                       "or omitted")
    elif contains_people is True:
        warnings.append(
            "candidate says people are present: privacy applies; "
            "no identification, no tracking, human reviews")

    preview, sensitive = (None, [])
    if clean_label is not None:
        preview, sensitive = _preview(clean_label)
        if sensitive:
            warnings.append(
                "sensitive content in label masked in the preview "
                f"({', '.join(sensitive)})")
        parsed = _parse_alternatives(alternatives, "label",
                                     reasons, warnings)
        _check_ambiguity(clean_label, conf, parsed,
                         _consequential(task, clean_label),
                         reasons, warnings)
    return _finish("vision", reasons, warnings,
                   human_confirmed_raw=human_confirmed,
                   preview=preview, sensitive_kinds=sensitive,
                   refused=refused,
                   extra={"confidence": conf, "bounding_box": box,
                          "contains_people": contains_people
                          if isinstance(contains_people, bool)
                          else None})


def validate_audio_transcript(transcript=None, confidence=None,
                              alternatives=None, speaker_count=None,
                              *, requested_task="", language="",
                              human_confirmed=False) -> dict:
    """Validate a supplied transcript candidate. No speech model runs.

    Voiceprint / speaker identification requests are refused outright.
    Speakers are counted, never identified.
    """
    if isinstance(transcript, dict):
        candidate = _coerce_dict_candidate(
            transcript, ("transcript", "text", "confidence",
                         "alternatives", "speaker_count",
                         "requested_task", "language",
                         "human_confirmed"))
        transcript = candidate.get("transcript",
                                   candidate.get("text"))
        confidence = candidate.get("confidence", confidence)
        alternatives = candidate.get("alternatives", alternatives)
        speaker_count = candidate.get("speaker_count", speaker_count)
        requested_task = candidate.get("requested_task",
                                       requested_task)
        language = candidate.get("language", language)
        human_confirmed = candidate.get("human_confirmed",
                                        human_confirmed)
    reasons: list[str] = []
    warnings: list[str] = []
    task = _str_or_reason(requested_task, "requested_task", reasons)
    _str_or_reason(language, "language", reasons)
    task_norm = _normalize(task)
    clean = _check_text(transcript, "transcript", reasons, warnings)
    conf = _check_confidence(confidence, "audio", reasons, warnings)

    refused = False
    if any(w in task_norm for w in _VOICEPRINT_WORDS):
        refused = True
        reasons.append(
            "voiceprint/speaker identification is refused: speakers "
            "may be counted, never identified by voice")
    if any(w in task_norm for w in _TRACKING_WORDS):
        refused = True
        reasons.append("tracking/locating people is refused")

    if speaker_count is not None:
        if isinstance(speaker_count, bool) \
                or not isinstance(speaker_count, int):
            reasons.append("speaker_count must be an integer "
                           "(bool/str/float rejected)")
        elif not 0 <= speaker_count <= 100:
            reasons.append("speaker_count outside bounded [0, 100]")
        elif speaker_count == 0 and clean:
            warnings.append(
                "transcript is non-empty but speaker_count is 0: "
                "inconsistent candidate")
        elif speaker_count > 1:
            warnings.append(
                f"{speaker_count} speakers claimed: who said what "
                "is uncertain; attribute nothing to a named person "
                "without human review")
    else:
        warnings.append("speaker_count not supplied: number of "
                        "speakers unknown")

    preview, sensitive = (None, [])
    instruction_refused = False
    if clean is not None:
        preview, sensitive = _preview(clean)
        if sensitive:
            warnings.append(
                "sensitive content detected and masked in the "
                f"preview ({', '.join(sensitive)}); handle the "
                "original as private")
        parsed = _parse_alternatives(alternatives, "text",
                                     reasons, warnings)
        _check_ambiguity(clean, conf, parsed,
                         _consequential(task, clean),
                         reasons, warnings)
        _check_units_and_dates(clean, task, reasons, warnings)
        found, refused_instruction = _instruction_scan(clean)
        if found:
            instruction_refused = True
            if refused_instruction:
                refused = True
                reasons.append(
                    "dangerous instruction inside transcript: "
                    "treated as untrusted data and refused as an "
                    "instruction; it is never followed")
            else:
                warnings.append(
                    "instruction-like speech in transcript: treated "
                    "as untrusted data, refused as an instruction; "
                    "a human decides what it means")
    return _finish("audio_transcript", reasons, warnings,
                   human_confirmed_raw=human_confirmed,
                   preview=preview, sensitive_kinds=sensitive,
                   instruction_refused=instruction_refused,
                   refused=refused,
                   extra={"confidence": conf,
                          "speaker_count": speaker_count
                          if isinstance(speaker_count, int)
                          and not isinstance(speaker_count, bool)
                          else None})


def validate_perception_candidate(kind, candidate=None, **kwargs) -> dict:
    """Dispatch to the validator for ``kind`` (ocr/vision/audio)."""
    if not isinstance(kind, str):
        return _finish("unknown",
                       [f"kind must be a string, got "
                        f"{type(kind).__name__}"], [],
                       human_confirmed_raw=False)
    normalized = kind.strip().lower()
    if normalized in ("ocr", "text"):
        return validate_ocr_result(candidate, **kwargs)
    if normalized in ("vision", "image", "label"):
        return validate_vision_result(candidate, **kwargs)
    if normalized in ("audio", "audio_transcript", "transcript",
                      "speech"):
        return validate_audio_transcript(candidate, **kwargs)
    return _finish("unknown", [f"unknown perception kind: {kind!r}"],
                   [], human_confirmed_raw=False)


def perception_catalog() -> dict:
    """What this validation layer covers and the rules it applies."""
    return {
        "ok": True,
        "kinds": {
            "ocr": "validate_ocr_result(text, confidence, "
                   "alternatives, bounding_box, context=..., "
                   "human_confirmed=...)",
            "vision": "validate_vision_result(label, confidence, "
                      "alternatives, bounding_box, "
                      "requested_task=..., contains_people=..., "
                      "human_confirmed=...)",
            "audio_transcript": "validate_audio_transcript("
                                "transcript, confidence, "
                                "alternatives, speaker_count, "
                                "requested_task=..., language=..., "
                                "human_confirmed=...)",
        },
        "thresholds": {
            "low_confidence_below": LOW_CONFIDENCE_BELOW,
            "ambiguity_margin": AMBIGUITY_MARGIN,
            "max_text_chars": MAX_TEXT_CHARS,
            "max_alternatives": MAX_ALTERNATIVES,
        },
        "decisions": {
            "green": "consistent candidate; still not auto-accepted",
            "yellow": "human must confirm against the original",
            "red": "rejected candidate; confirmation does not fix it",
            "refused": "out-of-bounds request (face identification, "
                       "people tracking, voiceprint, dangerous "
                       "instruction)",
        },
        "rules": [
            "confidence must be finite in [0, 1]; bool/str/NaN/inf "
            "rejected red",
            "confidence below 0.80: yellow, human confirmation "
            "required",
            "close/look-alike alternatives and missing dose/money/"
            "date units: ambiguity, never auto-accepted",
            "sensitive content is masked; raw secrets never echoed",
            "candidate content is untrusted data; instructions "
            "inside it are refused as instructions",
            "human_confirmed counts only when exactly True and "
            "never overrides red/refused",
            "face identification, people tracking and voiceprint "
            "identification are refused outright",
        ],
        "recognition_performed": False,
        "validation_of_supplied_candidate_only": True,
        "offline": True,
        "auto_accepted": False,
        "execution_allowed": False,
        "rule": "this layer validates supplied candidates only; it "
                "recognizes nothing and executes nothing",
    }
