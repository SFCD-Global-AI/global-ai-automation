"""Handwritten-prescription reading simulation ("garrancho" medico).

GLOBAL AI AUTOMATION -- simulation / plan / draft layer only.

What this module does
---------------------
It receives a *hypothetical* transcription/OCR of a handwritten medical
prescription, where every word and every critical field carries a
confidence score between 0 and 1, and it sorts the reading into:

- ``green``   -- every critical field was read with high confidence and
  nothing looks ambiguous. Even then, a human professional must confirm
  the reading before any medication card is produced.
- ``yellow``  -- some non-critical word was read with low confidence, or
  the medication name has a look-alike neighbour. The system asks a
  question; it does not decide.
- ``red``     -- medication, dose or route is ambiguous or was read with
  low confidence, the dose has no unit or is illegible, or the name as
  read is close to (but not exactly) a known medication. The system
  NEVER guesses: stop and ask the prescriber/pharmacist.
- ``refused`` -- the request itself is out of bounds (prescribe, adjust
  a dose, identify the patient by name, weapons/war, ...).

Only after a *named* pharmacist or physician confirms the reading may
:func:`build_medication_card` produce the plain-language medication
card (idea 25 of the project list). The card repeats what the
professional confirmed; it is not a prescription and replaces nothing.

Hard safety line (never removed)
--------------------------------
- This layer never prescribes, never adjusts a dose, never diagnoses
  and never decides that a reading is correct. A named professional
  confirms; the software only organises the questions.
- Critical sectors (health) get plan/checklist/alert only, with a
  responsible professional. Nothing here commands a device, dispenses
  or administers anything.
- Patients are identified by code only. A patient name is refused.
  All examples are synthetic and declared as such; never put real
  patient data here.
- The known-medication list below is a small *illustrative* list of
  generic names used to demonstrate look-alike alerts. It is not a
  formulary and must never be treated as one.
- Weapons, war and mass destruction are refused outright.

Every result carries ``executes``/``sends``/``spends`` = ``False``:
this module only plans and drafts, in memory, with no network calls
and no third-party dependencies.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import math
import re
import unicodedata
from dataclasses import dataclass, field
from automation_decision import contains_term

# Confidence thresholds. A non-critical word below WORD_YELLOW becomes a
# question. A critical field (medication, dose, route) below
# CRITICAL_MIN is red: in health, "probably" is not good enough.
WORD_YELLOW = 0.85
CRITICAL_MIN = 0.90

# Small ILLUSTRATIVE list of generic names, only to demonstrate the
# look-alike alert. Not a formulary; absence here proves nothing.
KNOWN_MEDICATIONS = (
    "paracetamol", "dipirona", "ibuprofeno", "amoxicilina",
    "omeprazol", "losartana", "metformina", "cetirizina",
    "loratadina", "prednisona", "prednisolona", "hidralazina",
    "hidroxizina", "clonazepam", "clonidina", "amitriptilina",
    "anlodipino", "atenolol", "sinvastatina", "atorvastatina",
)

ALLOWED_DOSE_UNITS = (
    "mg", "g", "mcg", "ml", "comprimido", "comprimidos",
    "capsula", "capsulas", "gota", "gotas", "ui", "unidade",
    "unidades", "sache", "saches",
)

ALLOWED_ROUTES = (
    "oral", "sublingual", "topica", "inalatoria", "nasal",
    "oftalmica", "otologica", "retal", "vaginal", "transdermica",
)
# Injectable routes are plan-only in this project: a qualified
# professional administers them, so a reading that says injectable is
# always escalated, never turned into a home card instruction.
INJECTABLE_ROUTES = ("intravenosa", "intramuscular", "subcutanea",
                     "iv", "im", "sc", "injetavel")

CONFIRMER_ROLES = ("pharmacist", "physician", "farmaceutico", "medico")

_FORBIDDEN = ("weapon", "arma", "guerra", "war ", "mass destruction",
              "destruicao em massa", "explosivo")
_PRESCRIBE_WORDS = ("prescrev", "prescribe", "receite para mim",
                     "ajuste a dose", "adjust the dose", "aumente a dose",
                     "diminua a dose", "troque o remedio",
                     "qual remedio devo tomar", "what should i take")
_CODE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{2,31}$")
_ILLEGIBLE = ("", "?", "??", "ilegivel", "illegible", "nao li",
              "unknown", "desconhecido", "x", "xxx")


def _norm(text) -> str:
    """Lowercase, strip accents and collapse spaces (for comparison)."""
    raw = unicodedata.normalize("NFKD", str(text or ""))
    raw = "".join(c for c in raw if not unicodedata.combining(c))
    return " ".join(raw.strip().lower().split())


def _deobfuscate(text) -> str:
    """Fold zero-width/homoglyph/leet disguises for forbidden matching."""
    s = unicodedata.normalize("NFKC", str(text or "")).casefold()
    s = "".join(c for c in s if c not in "\u200b\u200c\u200d\ufeff\u00ad")
    homoglyphs = {"\u0430": "a", "\u0435": "e", "\u043e": "o",
                  "\u0440": "p", "\u0441": "c", "\u0445": "x",
                  "\u0456": "i", "\u0455": "s", "\u04bb": "h",
                  "\u03b1": "a", "\u03bf": "o", "\u03b5": "e"}
    s = "".join(homoglyphs.get(c, c) for c in s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    leet = {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s",
            "7": "t", "@": "a", "$": "s"}
    out = []
    for word in re.split(r"(\s+)", s):
        if any(c.isalpha() for c in word):
            word = "".join(leet.get(c, c) for c in word)
        out.append(word)
    return "".join(out)

_SENSITIVE_PATTERNS = (
    (re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"), "[removido]"),
    (re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"), "[removido]"),
    (re.compile(r"\b(?:\d[ -]?){15}\d\b"), "[removido]"),
    (re.compile(r"\b\d{11}\b"), "[removido]"),
    (re.compile(r"(?:[A-Za-z]:\\|/(?:home|Users)/)[^\s\"']+"), "[removido]"),
)


def _sanitize(value):
    """Redact personal-data-shaped strings from any result, recursively.

    Echoing the caller's own input back is how CPF/card/e-mail/path
    leak into drafts and logs; every result passes through here.
    """
    if isinstance(value, str):
        out = value
        for pattern, replacement in _SENSITIVE_PATTERNS:
            out = pattern.sub(replacement, out)
        return out
    if isinstance(value, dict):
        return {k: _sanitize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_sanitize(v) for v in value]
    return value

def _result(level, *, ok=None, problems=(), questions=(), steps=(),
            safeguards=(), **extra):
    out = {
        "ok": (level in ("green", "yellow")) if ok is None else ok,
        "level": level,
        "problems": list(problems),
        "questions": list(questions),
        "steps": list(steps),
        "safeguards": list(safeguards) or [
            "simulation only: nothing is prescribed, dispensed or "
            "administered",
            "a named pharmacist or physician must confirm the reading",
            "patient identified by code only; synthetic examples only",
        ],
        "simulation": True,
        "executes": False,
        "sends": False,
        "spends": False,
    }
    out.update(extra)
    return _sanitize(out)


def edit_distance(a: str, b: str) -> int:
    """Levenshtein distance between two normalised names."""
    a, b = _norm(a), _norm(b)
    if len(a) > 512 or len(b) > 512:
        raise ValueError("name too long to compare safely (max 512 chars)")
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def name_similarity(a: str, b: str) -> float:
    """Similarity in [0, 1]: 1 means identical after normalisation."""
    a, b = _norm(a), _norm(b)
    if not a and not b:
        return 1.0
    longest = max(len(a), len(b))
    if longest == 0:
        return 1.0
    return round(1.0 - edit_distance(a, b) / longest, 4)


def look_alike_candidates(name, known=KNOWN_MEDICATIONS):
    """Known names dangerously similar to ``name`` (never a correction).

    Returns a list of ``{"name", "distance", "similarity"}`` for every
    known medication that is close but not identical. The caller must
    present these as a question to a professional, never pick one.
    """
    read = _norm(name)
    if len(read) > 512:
        return []
    out = []
    for cand in known:
        c = _norm(cand)
        if c == read:
            continue
        # Cheap length gate: edit distance is quadratic, and a name far
        # longer/shorter than every known one cannot be a look-alike.
        if abs(len(read) - len(c)) > 2 and \
                min(len(read), len(c)) / max(len(read), len(c), 1) < 0.80:
            continue
        dist = edit_distance(read, c)
        sim = name_similarity(read, c)
        if dist <= 2 or sim >= 0.80:
            out.append({"name": cand, "distance": dist,
                        "similarity": sim})
    out.sort(key=lambda d: (d["distance"], -d["similarity"], d["name"]))
    return out


@dataclass
class WordToken:
    """One hypothetically OCR-read word with its confidence (0-1)."""
    text: str
    confidence: float
    alternatives: tuple = ()


@dataclass
class PrescriptionLine:
    """One line of the hypothetical transcription.

    ``dose_amount`` may be a number or the text as read ("500", "5O0",
    "ilegivel"); anything that is not a clean positive number is red.
    ``alternatives`` on a critical field means the OCR itself was torn
    between readings: that is ambiguity, therefore red.
    """
    medication: str = ""
    medication_confidence: float = 0.0
    medication_alternatives: tuple = ()
    dose_amount: object = None
    dose_unit: str = ""
    dose_confidence: float = 0.0
    dose_alternatives: tuple = ()
    route: str = ""
    route_confidence: float = 0.0
    route_alternatives: tuple = ()
    frequency: str = ""
    frequency_confidence: float = 0.0
    duration: str = ""
    words: tuple = field(default_factory=tuple)  # WordToken / dicts


def _confidence(value):
    """Return a valid confidence float, or None if it is not 0-1."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not math.isfinite(value) or not 0.0 <= value <= 1.0:
        return None
    return float(value)


def _parse_dose_amount(value):
    """Positive finite number from the reading, else None (illegible).

    A decimal comma as read ("5,0") is ambiguous handwriting -- it
    could be 5.0, 50, or a list separator -- so it is rejected as
    illegible/ambiguous, never silently normalised to a dot.  The
    professional must rewrite/confirm the dose in clear digits.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(value) and value > 0 else None
    text = _norm(value)
    if "," in text:
        return None
    if text in _ILLEGIBLE or not re.fullmatch(r"\d+(\.\d+)?", text):
        return None
    amount = float(text)
    return amount if amount > 0 else None


def _parse_date(value):
    """A date from date/datetime/'YYYY-MM-DD', else None."""
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    if isinstance(value, str):
        try:
            return datetime.date.fromisoformat(value.strip())
        except ValueError:
            return None
    return None


def _as_line(raw):
    if isinstance(raw, PrescriptionLine):
        return raw
    if isinstance(raw, dict):
        allowed = set(PrescriptionLine.__dataclass_fields__)
        return PrescriptionLine(**{k: v for k, v in raw.items()
                                   if k in allowed})
    return None


def _fingerprint(patient_code, lines, prescription_expires_on=None,
                 level=None, questions=None):
    payload = {"patient_code": patient_code, "lines": lines,
               "prescription_expires_on": prescription_expires_on,
               "level": level, "questions": list(questions or [])}
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                      default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def _analysis_intact(analysis):
    """True only if the analysis still matches its own fingerprint.

    Recomputing (instead of trusting the stored fingerprint) means a
    dose/line/expiry changed after professional confirmation no
    longer matches: the confirmation is invalidated and a new
    analysis + confirmation are required.
    """
    if not isinstance(analysis, dict):
        return False
    clean = analysis.get("clean_lines")
    if not isinstance(clean, list) or not clean:
        return False
    expected = _fingerprint(
        analysis.get("patient_code"), clean,
        analysis.get("prescription_expires_on"),
        analysis.get("level"), analysis.get("questions"))
    return expected == analysis.get("fingerprint")


def refuse_prescribing(request=""):
    """Always refuse to prescribe or adjust a dose. No exceptions."""
    return _result(
        "refused", ok=False,
        problems=["this system never prescribes and never adjusts a "
                  "dose; only the prescriber can do that"],
        steps=["take the prescription back to the prescriber or ask "
               "the pharmacist to contact them"],
        request_echo=str(request or "")[:200],
    )


def analyze_prescription_reading(patient_code, lines, *,
                                 patient_name=None, intent="read",
                                 known_medications=KNOWN_MEDICATIONS,
                                 prescription_expires_on=None,
                                 today=None):
    """Grade a hypothetical handwritten-prescription transcription.

    ``lines`` is a list of :class:`PrescriptionLine` or dicts with the
    same fields. Returns a dict with ``level`` green/yellow/red/
    refused, ``problems``, ``questions`` for the professional, a
    per-line report and a ``fingerprint`` that binds any later
    professional confirmation to exactly this reading.

    ``prescription_expires_on`` (date or ``YYYY-MM-DD``) is required
    and explicit: missing/invalid validity is red, and an expired
    prescription is never green (it is red).  ``today`` may be given
    for deterministic checks; it defaults to the real current date.
    """
    intent_norm = _norm(_deobfuscate(intent))
    if any(w in intent_norm for w in _PRESCRIBE_WORDS) or \
            intent_norm in ("prescribe", "adjust_dose", "prescrever"):
        return refuse_prescribing(intent)
    if contains_term(intent_norm, _FORBIDDEN):
        return _result("refused", ok=False,
                       problems=["weapons/war/mass destruction are "
                                 "outside this project, always"])
    if patient_name:
        return _result(
            "refused", ok=False,
            problems=["patient name refused: identify the patient by "
                      "code only, never by name or document"],
            steps=["replace the name with an anonymous patient code"])
    if not isinstance(patient_code, str) or \
            not _CODE_RE.match(patient_code.strip()):
        return _result(
            "refused", ok=False,
            problems=["patient_code must be a short anonymous code "
                      "(letters, digits, '-' or '_'), not a name, "
                      "document, phone or e-mail"])
    if not isinstance(lines, (list, tuple)) or not lines:
        return _result("red", ok=False,
                       problems=["no prescription lines to read: "
                                 "nothing can be confirmed from an "
                                 "empty transcription"],
                       steps=["ask the professional to transcribe the "
                              "prescription line by line"])

    problems, questions, line_reports = [], [], []
    worst = "green"

    def escalate(level):
        nonlocal worst
        order = {"green": 0, "yellow": 1, "red": 2}
        if order[level] > order[worst]:
            worst = level

    # --- prescription validity/expiry: explicit, never assumed ---
    expires_on = _parse_date(prescription_expires_on)
    evaluated_on = _parse_date(today) if today is not None \
        else datetime.date.today()
    if today is not None and evaluated_on is None:
        escalate("red")
        problems.append("evaluation date ('today') is invalid; "
                        "validity cannot be checked")
    if prescription_expires_on is None or \
            (isinstance(prescription_expires_on, str)
             and not prescription_expires_on.strip()):
        escalate("red")
        problems.append(
            "prescription validity/expiry not declared: an explicit "
            "expiry date is required, never assumed")
        questions.append(
            "pharmacist/physician, until when is this prescription "
            "valid? Please confirm the expiry date in writing")
    elif expires_on is None:
        escalate("red")
        problems.append(
            "prescription expiry date illegible or invalid "
            f"({prescription_expires_on!r}); use YYYY-MM-DD as "
            "confirmed by the professional")
        questions.append("what is the exact prescription expiry date?")
    elif evaluated_on is not None and expires_on < evaluated_on:
        escalate("red")
        problems.append(
            f"prescription expired on {expires_on.isoformat()} "
            f"(today {evaluated_on.isoformat()}): an expired "
            "prescription is never green and never becomes a card")
        questions.append(
            "please ask the prescriber for a new, valid prescription")
    elif evaluated_on is not None and expires_on == evaluated_on:
        escalate("yellow")
        questions.append(
            "prescription expires today "
            f"({expires_on.isoformat()}): pharmacist/physician, "
            "please confirm it is still valid for this use")

    for idx, raw in enumerate(lines, 1):
        line = _as_line(raw)
        tag = f"line {idx}"
        if line is None:
            escalate("red")
            problems.append(f"{tag}: unreadable line format; a "
                            "professional must transcribe it")
            line_reports.append({"line": idx, "level": "red"})
            continue
        report = {"line": idx, "level": "green",
                  "medication_as_read": str(line.medication or ""),
                  "look_alikes": [], "word_warnings": []}

        def line_escalate(level):
            order = {"green": 0, "yellow": 1, "red": 2}
            if order[level] > order[report["level"]]:
                report["level"] = level
            escalate(level)

        # --- medication (critical) ---
        med = _norm(line.medication)
        med_conf = _confidence(line.medication_confidence)
        if med in _ILLEGIBLE or not med:
            line_escalate("red")
            problems.append(f"{tag}: medication name illegible or "
                            "missing -- never guess it")
            questions.append(f"{tag}: prescriber/pharmacist, which "
                             "medication is written here?")
        elif med_conf is None or med_conf < CRITICAL_MIN:
            line_escalate("red")
            problems.append(
                f"{tag}: medication read with low/invalid confidence "
                f"({line.medication_confidence!r}); below "
                f"{CRITICAL_MIN} is red, the name is not trusted")
            questions.append(f"{tag}: please confirm the medication "
                             "name letter by letter")
        if line.medication_alternatives:
            line_escalate("red")
            problems.append(
                f"{tag}: medication is ambiguous -- the reading is "
                f"torn between {line.medication!r} and "
                f"{list(line.medication_alternatives)!r}; the system "
                "never picks one")
            questions.append(f"{tag}: which of these names is "
                             "actually written?")
        if med and med not in _ILLEGIBLE:
            known_norm = {_norm(k) for k in known_medications}
            look = look_alike_candidates(med, known_medications)
            report["look_alikes"] = look
            if med in known_norm and look:
                line_escalate("yellow")
                questions.append(
                    f"{tag}: '{line.medication}' has look-alike "
                    f"name(s) {[d['name'] for d in look]} -- "
                    "pharmacist, please double-check the spelling "
                    "against the original")
            elif med not in known_norm and look:
                line_escalate("red")
                problems.append(
                    f"{tag}: '{line.medication}' is not a known name "
                    f"but is very similar to "
                    f"{[d['name'] for d in look]} -- possible "
                    "misreading of handwriting; never auto-correct")
                questions.append(
                    f"{tag}: is this really '{line.medication}', or "
                    "one of the similar names? Only the prescriber/"
                    "pharmacist may answer")
            elif med not in known_norm:
                line_escalate("yellow")
                questions.append(
                    f"{tag}: '{line.medication}' is not in the small "
                    "illustrative list -- pharmacist, please verify "
                    "the name against the original (absence from "
                    "this list proves nothing)")

        # --- dose (critical): amount + unit, both required ---
        amount = _parse_dose_amount(line.dose_amount)
        unit = _norm(line.dose_unit)
        dose_conf = _confidence(line.dose_confidence)
        if amount is None:
            line_escalate("red")
            problems.append(
                f"{tag}: dose amount illegible or not a clean "
                f"positive number ({line.dose_amount!r}) -- never "
                "guess a dose")
            questions.append(f"{tag}: prescriber/pharmacist, what is "
                             "the exact dose amount?")
        if unit in _ILLEGIBLE or not unit:
            line_escalate("red")
            problems.append(f"{tag}: dose without unit -- '500' of "
                            "what? mg and g differ by 1000x; red")
            questions.append(f"{tag}: what is the dose unit?")
        elif unit not in ALLOWED_DOSE_UNITS:
            line_escalate("red")
            problems.append(f"{tag}: dose unit {line.dose_unit!r} not "
                            "recognised; a professional must confirm "
                            "it in writing")
        if dose_conf is None or dose_conf < CRITICAL_MIN:
            line_escalate("red")
            problems.append(
                f"{tag}: dose read with low/invalid confidence "
                f"({line.dose_confidence!r}); below {CRITICAL_MIN} "
                "is red")
        if line.dose_alternatives:
            line_escalate("red")
            problems.append(f"{tag}: dose is ambiguous between "
                            f"{line.dose_amount!r} and "
                            f"{list(line.dose_alternatives)!r}; "
                            "never pick one")
            questions.append(f"{tag}: which dose is actually "
                             "written?")
        report["dose_amount"] = amount
        report["dose_unit"] = unit or None

        # --- route (critical) ---
        route = _norm(line.route)
        route_conf = _confidence(line.route_confidence)
        if route in _ILLEGIBLE or not route:
            line_escalate("red")
            problems.append(f"{tag}: route (via) illegible or "
                            "missing -- never assume 'by mouth'")
            questions.append(f"{tag}: by which route?")
        elif route in INJECTABLE_ROUTES:
            line_escalate("red")
            problems.append(
                f"{tag}: injectable route ({line.route!r}) is "
                "plan-only here: a qualified professional "
                "administers it; it never becomes a home-card "
                "instruction")
        elif route not in ALLOWED_ROUTES:
            line_escalate("red")
            problems.append(f"{tag}: route {line.route!r} ambiguous "
                            "or not recognised (e.g. 'VO/IV'); a "
                            "professional must clarify")
            questions.append(f"{tag}: which route is written?")
        if route_conf is None or route_conf < CRITICAL_MIN:
            line_escalate("red")
            problems.append(
                f"{tag}: route read with low/invalid confidence "
                f"({line.route_confidence!r}); below {CRITICAL_MIN} "
                "is red")
        if line.route_alternatives:
            line_escalate("red")
            problems.append(f"{tag}: route is ambiguous between "
                            f"{line.route!r} and "
                            f"{list(line.route_alternatives)!r}")
        report["route"] = route or None

        # --- frequency / duration (important, not dose-critical) ---
        if not _norm(line.frequency):
            line_escalate("yellow")
            questions.append(f"{tag}: how often? The frequency was "
                             "not transcribed -- pharmacist, please "
                             "add it from the original")
        else:
            freq_conf = _confidence(line.frequency_confidence)
            if freq_conf is None or freq_conf < WORD_YELLOW:
                line_escalate("yellow")
                questions.append(
                    f"{tag}: frequency '{line.frequency}' read with "
                    "low confidence -- please confirm it")

        # --- every word: low confidence = yellow question ---
        for word in line.words or ():
            if isinstance(word, WordToken):
                text, conf, alts = word.text, word.confidence, \
                    word.alternatives
            elif isinstance(word, dict):
                text = word.get("text", "")
                conf = word.get("confidence")
                alts = word.get("alternatives") or ()
            elif isinstance(word, (list, tuple)) and len(word) >= 2:
                text, conf, alts = word[0], word[1], ()
            else:
                continue
            conf_val = _confidence(conf)
            if conf_val is None or conf_val < WORD_YELLOW:
                line_escalate("yellow")
                warn = {"word": str(text), "confidence": conf,
                        "alternatives": list(alts)}
                report["word_warnings"].append(warn)
                questions.append(
                    f"{tag}: the word '{text}' was read with low "
                    f"confidence ({conf!r}) -- professional, please "
                    "check it against the handwriting")

        report["frequency"] = str(line.frequency or "")
        report["duration"] = str(line.duration or "")
        line_reports.append(report)

    steps = []
    if worst == "red":
        steps = ["STOP: do not use this reading",
                 "show the original prescription to the pharmacist "
                 "or back to the prescriber and resolve every red "
                 "item in writing",
                 "only then transcribe again and re-run this check"]
    elif worst == "yellow":
        steps = ["a named pharmacist or physician answers every "
                 "question above against the original handwriting",
                 "then confirms the reading (confirm_reading) "
                 "before any medication card is made"]
    else:
        steps = ["reading looks clean, but a named pharmacist or "
                 "physician still confirms it against the original "
                 "before any medication card is made"]

    clean_lines = [{
        "medication": r.get("medication_as_read", ""),
        "dose_amount": r.get("dose_amount"),
        "dose_unit": r.get("dose_unit"),
        "route": r.get("route"),
        "frequency": r.get("frequency", ""),
        "duration": r.get("duration", ""),
    } for r in line_reports]

    return _result(
        worst, ok=(worst != "red"), problems=problems,
        questions=questions, steps=steps,
        patient_code=patient_code.strip(),
        prescription_expires_on=(expires_on.isoformat()
                                 if expires_on else None),
        evaluated_on=(evaluated_on.isoformat()
                      if evaluated_on else None),
        lines=line_reports, clean_lines=clean_lines,
        fingerprint=_fingerprint(
            patient_code.strip(), clean_lines,
            expires_on.isoformat() if expires_on else None,
            worst, questions),
        card_allowed=False,
        note="no medication card yet: a named pharmacist/physician "
             "must confirm this exact reading first",
    )


def confirm_reading(analysis, *, professional_name, professional_role,
                    acknowledges_questions=False):
    """Record a named professional confirming one exact reading.

    A red reading can never be confirmed into a card: the ambiguity
    must be resolved with the prescriber and the prescription
    transcribed again. A yellow reading needs the professional to
    explicitly acknowledge they answered the questions.
    """
    if not isinstance(analysis, dict) or "fingerprint" not in analysis:
        return _result("refused", ok=False,
                       problems=["no valid analysis to confirm; run "
                                 "analyze_prescription_reading first"])
    if not _analysis_intact(analysis):
        return _result(
            "red", ok=False,
            problems=["this reading was changed after analysis "
                      "(dose/line/expiry no longer matches its "
                      "fingerprint); any earlier confirmation is "
                      "invalid -- transcribe and analyse again"],
            steps=["run analyze_prescription_reading again on the "
                   "exact reading, then confirm that reading"])
    role = _norm(professional_role)
    if role not in CONFIRMER_ROLES:
        return _result(
            "refused", ok=False,
            problems=["only a named pharmacist or physician can "
                      "confirm a prescription reading"],
            steps=["ask the pharmacist or the prescriber to confirm"])
    if not str(professional_name or "").strip():
        return _result("refused", ok=False,
                       problems=["the confirming professional must be "
                                 "named (synthetic name in tests)"])
    if analysis.get("level") == "red":
        return _result(
            "red", ok=False,
            problems=["a red reading cannot be confirmed into a "
                      "card: medication/dose/route ambiguity must "
                      "be resolved with the prescriber first, then "
                      "transcribed again"],
            questions=analysis.get("questions", []),
            steps=analysis.get("steps", []))
    if analysis.get("level") == "yellow" and acknowledges_questions is not True:
        return _result(
            "yellow", ok=False,
            problems=["yellow reading: the professional must "
                      "explicitly acknowledge answering every "
                      "question against the original handwriting"],
            questions=analysis.get("questions", []))
    if analysis.get("level") not in ("green", "yellow"):
        return _result("refused", ok=False,
                       problems=["this reading cannot be confirmed"])
    return _result(
        "green", ok=True,
        steps=["confirmation recorded for this exact reading only; "
               "any change needs a new analysis and a new "
               "confirmation"],
        confirmation={
            "professional_name": str(professional_name).strip(),
            "professional_role": role,
            "patient_code": analysis.get("patient_code"),
            "fingerprint": analysis.get("fingerprint"),
            "acknowledged_questions": acknowledges_questions is True,
            "synthetic_example": True,
        },
        card_allowed=True,
    )


_ROUTE_PLAIN = {
    "oral": "pela boca", "sublingual": "embaixo da lingua",
    "topica": "na pele", "inalatoria": "inalando",
    "nasal": "no nariz", "oftalmica": "nos olhos (gotas)",
    "otologica": "no ouvido (gotas)", "retal": "via retal",
    "vaginal": "via vaginal", "transdermica": "adesivo na pele",
}


def build_medication_card(analysis, confirmation=None, *, today=None):
    """Plain-language medication card (idea 25) -- after confirmation.

    Without a confirmation that matches this exact reading
    (fingerprint + patient code), no card is produced. The card only
    repeats what the professional confirmed, in short simple lines.
    A dose/line/expiry changed after confirmation invalidates it,
    and an expired prescription never becomes a card.
    """
    if not isinstance(analysis, dict) or "fingerprint" not in analysis:
        return _result("refused", ok=False,
                       problems=["no valid analysis; nothing to put "
                                 "on a card"])
    if not _analysis_intact(analysis):
        return _result(
            "red", ok=False,
            problems=["this reading was changed after confirmation "
                      "(dose/line/expiry no longer matches the "
                      "confirmed fingerprint); the confirmation is "
                      "invalid and no card is produced"],
            steps=["transcribe and analyse the exact reading again, "
                   "then get a new professional confirmation"])
    expires_on = _parse_date(analysis.get("prescription_expires_on"))
    evaluated_on = _parse_date(today) if today is not None \
        else datetime.date.today()
    if expires_on is None:
        return _result(
            "red", ok=False,
            problems=["no explicit prescription expiry on this "
                      "reading; no card without declared validity"])
    if evaluated_on is None or expires_on < evaluated_on:
        return _result(
            "red", ok=False,
            problems=["prescription expired "
                      f"({expires_on.isoformat()}): an expired "
                      "prescription never becomes a card"],
            steps=["ask the prescriber for a new, valid prescription"])
    conf = (confirmation or {}).get("confirmation") \
        if isinstance(confirmation, dict) else None
    if not conf:
        return _result(
            "red", ok=False,
            problems=["no medication card without a named "
                      "pharmacist/physician confirming the reading "
                      "first"],
            steps=["run confirm_reading with the professional who "
                   "checked the original prescription"])
    if conf.get("fingerprint") != analysis.get("fingerprint") or \
            conf.get("patient_code") != analysis.get("patient_code"):
        return _result(
            "red", ok=False,
            problems=["confirmation does not match this reading "
                      "(different fingerprint or patient code); a "
                      "changed reading needs a new confirmation"])
    if analysis.get("level") == "red":
        return _result("red", ok=False,
                       problems=["red reading never becomes a card"])
    if analysis.get("level") == "yellow" and \
            conf.get("acknowledged_questions") is not True:
        return _result(
            "red", ok=False,
            problems=["yellow reading: the professional must "
                      "acknowledge answering every question before "
                      "a card; a new doubt needs a new confirmation"])

    card_lines = []
    for clean in analysis.get("clean_lines", []):
        amount = clean.get("dose_amount")
        amount_txt = (str(int(amount)) if float(amount).is_integer()
                      else str(amount))
        route_plain = _ROUTE_PLAIN.get(clean.get("route"),
                                       clean.get("route") or "")
        line = (f"{clean.get('medication')}: {amount_txt} "
                f"{clean.get('dose_unit')}, {route_plain}")
        if clean.get("frequency"):
            line += f", {clean['frequency']}"
        if clean.get("duration"):
            line += f", por {clean['duration']}"
        card_lines.append(line + ".")

    card = {
        "title": "Cartao de remedios (linguagem simples)",
        "patient_code": analysis.get("patient_code"),
        "lines": card_lines,
        "confirmed_by": conf.get("professional_name"),
        "confirmed_role": conf.get("professional_role"),
        "warnings": [
            "Este cartao NAO e a receita. Leve a receita original "
            "junto e mostre os dois em qualquer atendimento.",
            "Se algo parecer diferente da receita, pare e pergunte "
            "ao farmaceutico ou ao medico. Nao mude a dose por "
            "conta propria.",
            "Exemplo sintetico de simulacao; nenhum dado real de "
            "paciente aqui.",
        ],
    }
    return _result(
        "green", ok=True, card=card, card_allowed=True,
        steps=["print or copy the card exactly as confirmed",
               "any change in the prescription = new reading, new "
               "confirmation, new card"],
    )


def prescription_reading_report():
    """Small self-description for demos/catalogs."""
    return _result(
        "green", ok=True,
        module="automation_prescription_reading",
        covers=["handwritten prescription reading simulation "
                "(garrancho medico)",
                "idea 25: plain-language medication card, only "
                "after professional confirmation"],
        thresholds={"word_yellow_below": WORD_YELLOW,
                    "critical_red_below": CRITICAL_MIN},
        known_medications_illustrative=list(KNOWN_MEDICATIONS),
        never=["prescribe", "adjust dose", "guess illegible "
               "medication/dose/route", "store patient name"],
    )
