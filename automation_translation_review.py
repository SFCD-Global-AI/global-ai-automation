"""Native-speaker review registry for the 275 essential-phrase languages.

Honest starting point: the project has essential phrases in 275
languages (see ``automation_languages``), and **none** of them is
claimed native-reviewed here. Every language starts as
``native_review_pending`` until a real, named native speaker checks
every essential phrase -- safety phrases first -- and that review is
recorded with :func:`record_native_review`.

Rules that never bend:

- This module never invents a translation and never invents signs.
  Sign languages are ``interpreter_required``: support means qualified
  local interpreters and Deaf-community review, not invented signs.
- Machine translation alone is never a native review. A claim like
  "machine translated, no native" stays pending.
- Fallback text is never counted as translated or reviewed.
- Only an explicit ``True`` counts as confirmation. ``"yes"``, ``1``
  and other truthy values do not.
- Reviewer names are echoed with e-mail / CPF-like identifiers masked.
- Pure functions only: nothing is written to disk, sent, spent,
  deleted, executed or moved. Recording a review returns a new record
  dict; the caller decides what to do with it.
"""

from __future__ import annotations

import datetime as _dt
import re

from automation_languages import ESSENTIAL_LANGUAGES, ESSENTIAL_LANGUAGE_COUNT

try:  # Sign-language codes live in the language registry.
    from automation_language_registry import ALPHA3_TO_ALPHA2, SIGN_LANGUAGES
except Exception:  # pragma: no cover - registry is part of the project
    ALPHA3_TO_ALPHA2 = {}
    SIGN_LANGUAGES = {}

# The 10 essential phrase keys every language pack carries.
ESSENTIAL_PHRASE_KEYS = (
    "hello", "thank_you", "please_wait", "need_help", "stop",
    "yes", "no", "responsible_called", "safe_stop", "accessibility_help",
)
# Checked first, always: a wrong safety phrase can hurt someone.
SAFETY_PHRASE_KEYS = ("stop", "safe_stop", "need_help", "responsible_called")

STATUS_PENDING = "native_review_pending"
STATUS_REVIEWED = "native_reviewed"
STATUS_INTERPRETER = "interpreter_required"
STATUS_UNKNOWN = "unknown_language"

_INERT = {
    "executes": False,
    "sends": False,
    "spends": False,
    "deletes": False,
    "moves_robot": False,
    "tracks_people": False,
    "execution_allowed": False,
    "experimental": True,
    "mode": "registry_only_no_execution",
    "fallback_counted_as_translated": False,
    "invents_translations": False,
    "invents_signs": False,
}

_BY_CODE = {entry["code"]: entry for entry in ESSENTIAL_LANGUAGES}

_PLACEHOLDER_REVIEWERS = {
    "", "tbd", "todo", "n/a", "na", "none", "null", "unknown",
    "anonymous", "anon", "-", "--", "?", "reviewer", "native speaker",
    "native", "test", "xxx", "someone", "person", "user", "admin",
}
_MACHINE_REVIEWERS = {
    "machine", "machine translation", "machine translated", "ai",
    "chatgpt", "google translate", "deepl", "bot", "automatic",
    "automatic translation", "auto translate", "mt", "llm",
}
_MACHINE_ONLY_PATTERNS = (
    "machine translated", "machine translation", "machine-only",
    "machine only", "no native", "without native", "not native",
    "no human review", "automatic translation only",
)

_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_CPF_RE = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
_LONG_DIGITS_RE = re.compile(r"\b\d[\d .()-]{7,}\d\b")


def _result(level, **fields):
    out = {"level": level}
    out.update(fields)
    out.update(_INERT)
    return out


def _normalize_code(code):
    """Best-effort code normalization; junk becomes '' (unknown)."""
    if not isinstance(code, str):
        return ""
    cleaned = code.strip().lower().replace("_", "-")
    if not cleaned or len(cleaned) > 35:
        return ""
    if cleaned in _BY_CODE or cleaned in SIGN_LANGUAGES:
        return cleaned
    # ISO alpha-3 for a language registered here by alpha-2 (por -> pt).
    alpha2 = ALPHA3_TO_ALPHA2.get(cleaned)
    if alpha2 and alpha2 in _BY_CODE:
        return alpha2
    # Regional variant of a known language (pt-br -> pt, en-us -> en).
    base = cleaned.split("-", 1)[0]
    if base in _BY_CODE:
        return base
    return cleaned


def _mask_reviewer(name):
    """Mask e-mail / CPF-like / phone-like identifiers before echo."""
    if not isinstance(name, str):
        return None
    masked = _EMAIL_RE.sub(
        lambda m: (m.group(0)[0] + "***@" + m.group(0).split("@", 1)[1]),
        name.strip(),
    )
    masked = _CPF_RE.sub("***.***.***-**", masked)
    masked = _LONG_DIGITS_RE.sub("***", masked)
    return masked[:120] or None


def _checked_keys(value, *, allow_true_for=()):
    """Phrase keys genuinely checked.

    Accepts an iterable of keys, a dict of key -> explicit ``True``
    (only ``is True`` counts), or a single key string. A bare ``True``
    only counts for ``allow_true_for`` (used for the safety subset,
    which is also required inside the full phrase list).
    """
    if value is True:
        return set(allow_true_for)
    if isinstance(value, str):
        return {value.strip()} if value.strip() else set()
    if isinstance(value, dict):
        return {str(k).strip() for k, v in value.items() if v is True}
    if isinstance(value, (list, tuple, set, frozenset)):
        return {item.strip() for item in value if isinstance(item, str)}
    return set()


def _parse_date(value, today=None):
    """Return (date_or_None, error_or_None). Future dates are invalid."""
    if isinstance(value, _dt.datetime):
        parsed = value.date()
    elif isinstance(value, _dt.date):
        parsed = value
    elif isinstance(value, str) and value.strip():
        try:
            parsed = _dt.date.fromisoformat(value.strip()[:10])
        except ValueError:
            return None, "invalid_review_date"
        # Reject strings that are not really YYYY-MM-DD shaped.
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()[:10]):
            return None, "invalid_review_date"
    else:
        return None, "missing_or_invalid_review_date"
    reference = today if isinstance(today, _dt.date) else _dt.date.today()
    if parsed > reference:
        return None, "review_date_in_future"
    if parsed.year < 2000:
        return None, "invalid_review_date"
    return parsed, None


def _base_record(entry):
    return {
        "code": entry["code"],
        "name": entry["name"],
        "direction": entry.get("direction", "ltr"),
        "status": STATUS_PENDING,
        "reviewer_name": None,
        "reviewer_is_native_confirmed": False,
        "phrases_checked": [],
        "safety_phrases_checked": [],
        "review_date": None,
        "fallback": False,
    }


def _machine_only_claim(*texts):
    for text in texts:
        if isinstance(text, str):
            lowered = " ".join(text.lower().split())
            if any(pattern in lowered for pattern in _MACHINE_ONLY_PATTERNS):
                return True
    return False


def translation_review_catalog():
    """The full registry: 275 languages, all honestly pending.

    No language is claimed reviewed here; reviewed records only exist
    when a caller supplies them (see :func:`review_coverage_report`).
    """
    records = [_base_record(entry) for entry in ESSENTIAL_LANGUAGES]
    return _result(
        "yellow",
        ok=True,
        count=len(records),
        total=len(records),
        expected_count=ESSENTIAL_LANGUAGE_COUNT,
        reviewed_count=0,
        pending_count=len(records),
        reviewed_percent=0.0,
        status_counts={STATUS_PENDING: len(records), STATUS_REVIEWED: 0},
        essential_phrase_keys=list(ESSENTIAL_PHRASE_KEYS),
        safety_phrase_keys=list(SAFETY_PHRASE_KEYS),
        languages=records,
        records={record["code"]: dict(record) for record in records},
        honest_status=(
            "0 of %d languages native-reviewed; every language is "
            "pending native-speaker review" % len(records)
        ),
    )


def translation_review_status(code, records=None):
    """Review status of one language code.

    Unknown codes are red. Sign-language codes are
    ``interpreter_required`` -- signs are never invented. Without
    supplied ``records`` every essential-phrase language is pending.
    """
    normalized = _normalize_code(code)
    if normalized in SIGN_LANGUAGES:
        return _result(
            "yellow", ok=False, escalate=True, code=normalized,
            name=SIGN_LANGUAGES[normalized], status=STATUS_INTERPRETER,
            reason=(
                "sign language: qualified local interpreters and "
                "Deaf-community review required; signs are never invented"
            ),
        )
    entry = _BY_CODE.get(normalized)
    if entry is None:
        return _result(
            "red", ok=False, escalate=True,
            code=normalized or None, status=STATUS_UNKNOWN,
            reason="unknown language code; nothing is invented for it",
        )
    supplied = _coerce_records(records).get(normalized)
    if supplied is not None and _record_is_valid_review(supplied)[0]:
        record = _public_record(supplied)
        return _result(
            "green", ok=True, escalate=False, status=STATUS_REVIEWED,
            **{k: record[k] for k in record if k != "status"},
        )
    record = _base_record(entry)
    return _result(
        "yellow", ok=False, escalate=False, status=STATUS_PENDING,
        reason="native-speaker review still pending",
        **{k: record[k] for k in record if k != "status"},
    )


def record_native_review(code, reviewer_name=None,
                         reviewer_is_native_confirmed=False,
                         phrases_checked=None, safety_phrases_checked=None,
                         date=None, *, today=None, **claim):
    """Validate one native review and return the updated record dict.

    Pure function: no file writes, no mutation of inputs. The record
    only becomes ``native_reviewed`` (green) when ALL of these hold:
    known essential-phrase language, a named reviewer (not a
    placeholder, not a machine), ``reviewer_is_native_confirmed is
    True``, every essential phrase key checked including all safety
    phrases, and a valid non-future review date. Anything incomplete
    stays ``native_review_pending`` (yellow); unknown codes and
    future/invalid dates are red.
    """
    normalized = _normalize_code(code)
    if normalized in SIGN_LANGUAGES:
        return _result(
            "yellow", ok=False, escalate=True, code=normalized,
            name=SIGN_LANGUAGES[normalized], status=STATUS_INTERPRETER,
            reviewer_name=_mask_reviewer(reviewer_name),
            reasons=["sign_language_interpreter_required"],
            reason=(
                "sign language review belongs to qualified local "
                "interpreters and the Deaf community; signs are "
                "never invented or text-reviewed here"
            ),
        )
    entry = _BY_CODE.get(normalized)
    if entry is None:
        return _result(
            "red", ok=False, escalate=True, code=normalized or None,
            status=STATUS_UNKNOWN, reasons=["unknown_language_code"],
            reason="unknown language code; nothing is invented for it",
        )

    reasons = []
    name = reviewer_name.strip() if isinstance(reviewer_name, str) else ""
    lowered_name = " ".join(name.lower().split())
    machine_only = (
        lowered_name in _MACHINE_REVIEWERS
        or _machine_only_claim(name, claim.get("claim"), claim.get("notes"),
                               claim.get("review_method"),
                               claim.get("method"))
        or claim.get("machine_translated") is True
        or claim.get("machine_only") is True
    )
    if machine_only:
        reasons.append("machine_only_is_not_native_review")
    elif lowered_name in _PLACEHOLDER_REVIEWERS or not name:
        reasons.append("named_reviewer_required")

    if reviewer_is_native_confirmed is not True:
        reasons.append("native_speaker_not_explicitly_confirmed")

    checked = _checked_keys(phrases_checked)
    safety_checked = _checked_keys(
        safety_phrases_checked, allow_true_for=SAFETY_PHRASE_KEYS)
    # Safety keys checked in either list count toward both lists.
    safety_checked |= checked & set(SAFETY_PHRASE_KEYS)
    checked |= safety_checked
    missing = [k for k in ESSENTIAL_PHRASE_KEYS if k not in checked]
    missing_safety = [k for k in SAFETY_PHRASE_KEYS
                      if k not in safety_checked]
    if missing_safety:
        reasons.append("safety_phrases_not_all_checked")
    if missing:
        reasons.append("essential_phrases_not_all_checked")

    parsed_date, date_error = _parse_date(date, today=today)
    if date_error:
        reasons.append(date_error)

    record = _base_record(entry)
    record.update({
        "reviewer_name": _mask_reviewer(name) if name else None,
        "reviewer_is_native_confirmed":
            reviewer_is_native_confirmed is True,
        "phrases_checked": [k for k in ESSENTIAL_PHRASE_KEYS
                            if k in checked],
        "safety_phrases_checked": [k for k in SAFETY_PHRASE_KEYS
                                   if k in safety_checked],
        "review_date": parsed_date.isoformat() if parsed_date else None,
        "missing_phrase_keys": missing,
        "missing_safety_phrase_keys": missing_safety,
        "reasons": reasons,
    })

    if date_error:
        return _result("red", ok=False, escalate=True,
                       status=STATUS_PENDING, **{
                           k: record[k] for k in record if k != "status"})
    if reasons:
        return _result("yellow", ok=False, escalate=False,
                       status=STATUS_PENDING, **{
                           k: record[k] for k in record if k != "status"})
    record["status"] = STATUS_REVIEWED
    return _result("green", ok=True, escalate=False, **record)


def _coerce_records(records):
    """Normalize supplied records to {code: record}; junk is ignored."""
    out = {}
    if records is None:
        return out
    items = []
    if isinstance(records, dict):
        # Either {code: record} or a single record dict.
        if "code" in records and "status" in records:
            items = [records]
        else:
            items = [v for v in records.values() if isinstance(v, dict)]
    elif isinstance(records, (list, tuple)):
        items = [v for v in records if isinstance(v, dict)]
    for item in items:
        normalized = _normalize_code(item.get("code"))
        if normalized in _BY_CODE and normalized not in out:
            out[normalized] = item
    return out


def _record_is_valid_review(record):
    """Strictly re-validate a supplied record claiming to be reviewed.

    Returns (is_valid, reasons). Fallback, machine-only, placeholder
    reviewers, non-True confirmation, unchecked phrases and bad dates
    never count.
    """
    if not isinstance(record, dict):
        return False, ["not_a_record"]
    if record.get("status") != STATUS_REVIEWED:
        return False, ["status_not_native_reviewed"]
    if record.get("fallback") is True or record.get("is_fallback") is True:
        return False, ["fallback_never_counts_as_reviewed"]
    checked = _checked_keys(record.get("phrases_checked"))
    safety = _checked_keys(record.get("safety_phrases_checked"),
                           allow_true_for=SAFETY_PHRASE_KEYS)
    safety |= checked & set(SAFETY_PHRASE_KEYS)
    checked |= safety
    if any(k not in checked for k in ESSENTIAL_PHRASE_KEYS):
        return False, ["essential_phrases_not_all_checked"]
    if any(k not in safety for k in SAFETY_PHRASE_KEYS):
        return False, ["safety_phrases_not_all_checked"]
    if record.get("reviewer_is_native_confirmed") is not True:
        return False, ["native_speaker_not_explicitly_confirmed"]
    name = record.get("reviewer_name")
    lowered = " ".join(name.lower().split()) if isinstance(name, str) else ""
    if lowered in _PLACEHOLDER_REVIEWERS or not lowered:
        return False, ["named_reviewer_required"]
    if lowered in _MACHINE_REVIEWERS or _machine_only_claim(name):
        return False, ["machine_only_is_not_native_review"]
    _parsed, date_error = _parse_date(
        record.get("review_date") or record.get("date"))
    if date_error:
        return False, [date_error]
    return True, []


def _public_record(record):
    entry = _BY_CODE[_normalize_code(record.get("code"))]
    public = _base_record(entry)
    public.update({
        "status": STATUS_REVIEWED,
        "reviewer_name": _mask_reviewer(record.get("reviewer_name")),
        "reviewer_is_native_confirmed": True,
        "phrases_checked": list(ESSENTIAL_PHRASE_KEYS),
        "safety_phrases_checked": list(SAFETY_PHRASE_KEYS),
        "review_date": str(record.get("review_date")
                           or record.get("date"))[:10],
    })
    return public


def review_coverage_report(records=None):
    """Honest coverage: reviewed / pending / percent of the 275.

    Without supplied records this is 0 reviewed, 275 pending, 0.0%.
    Supplied records are re-validated strictly; invalid or fallback
    claims count as pending and are listed, never as reviewed.
    """
    supplied = _coerce_records(records)
    reviewed, invalid_claims = [], []
    for code in ESSENTIAL_LANGUAGES:
        record = supplied.get(code["code"])
        if record is None:
            continue
        valid, reasons = _record_is_valid_review(record)
        if valid:
            reviewed.append(code["code"])
        elif record.get("status") == STATUS_REVIEWED:
            invalid_claims.append({"code": code["code"], "reasons": reasons})
    total = ESSENTIAL_LANGUAGE_COUNT
    pending = total - len(reviewed)
    percent = round(100.0 * len(reviewed) / total, 2) if total else 0.0
    return _result(
        "green" if pending == 0 else "yellow",
        ok=True, escalate=False,
        total=total, count=total,
        reviewed_count=len(reviewed),
        pending_count=pending,
        reviewed_percent=percent,
        pending_percent=round(100.0 - percent, 2),
        reviewed_codes=reviewed,
        status_counts={STATUS_REVIEWED: len(reviewed),
                       STATUS_PENDING: pending},
        invalid_review_claims=invalid_claims,
        honest_status=(
            "%d of %d languages native-reviewed (%.2f%%); %d pending; "
            "fallback is never counted as translated or reviewed"
            % (len(reviewed), total, percent, pending)
        ),
    )


def review_queue(priority_codes=None, records=None):
    """Ordered queue of languages still awaiting native review.

    ``priority_codes`` (if given) come first, in the caller's order;
    the rest follow catalog order. Already-reviewed languages (from
    supplied ``records``) leave the queue. Unknown and sign-language
    priority codes are reported in ``skipped``, never invented.
    """
    supplied = _coerce_records(records)
    reviewed = {code for code, record in supplied.items()
                if _record_is_valid_review(record)[0]}
    ordered, seen, skipped = [], set(), []
    if isinstance(priority_codes, str):
        priority_codes = [priority_codes]
    if isinstance(priority_codes, (list, tuple, set, frozenset)):
        # Sets have no order; sort them for a deterministic queue.
        iterable = sorted(priority_codes, key=str) \
            if isinstance(priority_codes, (set, frozenset)) \
            else priority_codes
        for raw in iterable:
            normalized = _normalize_code(raw)
            if normalized in SIGN_LANGUAGES:
                skipped.append({"code": normalized,
                                "status": STATUS_INTERPRETER})
            elif normalized not in _BY_CODE:
                skipped.append({"code": normalized or None,
                                "status": STATUS_UNKNOWN})
            elif normalized in reviewed:
                skipped.append({"code": normalized,
                                "status": STATUS_REVIEWED})
            elif normalized not in seen:
                seen.add(normalized)
                ordered.append(normalized)
    for entry in ESSENTIAL_LANGUAGES:
        code = entry["code"]
        if code not in seen and code not in reviewed:
            seen.add(code)
            ordered.append(code)
    queue = []
    for position, code in enumerate(ordered, start=1):
        record = _base_record(_BY_CODE[code])
        record["queue_position"] = position
        record["safety_phrases_first"] = list(SAFETY_PHRASE_KEYS)
        queue.append(record)
    return _result(
        "green" if not queue else "yellow",
        ok=True, escalate=False,
        count=len(queue), total=ESSENTIAL_LANGUAGE_COUNT,
        pending_count=len(queue), reviewed_count=len(reviewed),
        queue=queue,
        queue_codes=[record["code"] for record in queue],
        skipped_priority_codes=skipped,
    )
