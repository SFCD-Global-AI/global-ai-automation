"""Registry of the world's living languages and honest coverage status.

Target: the 7,170 languages in use counted by Ethnologue (29th edition,
2026). This module never invents a translation and never invents signs.

Every language marked living in the ISO 639-3 code table (the standard
behind the Ethnologue count; source of the codes: iso639-3.sil.org) is
registered here by code and English name -- see
``automation_language_registry_data``. Registration is NOT translation.

Three honest states exist for every language:

- ``translated_native_review_pending`` -- essential phrases and the core
  UI catalog exist in this project (see ``automation_languages`` and
  ``automation_i18n``), still awaiting native-speaker review before any
  safety-critical use.
- ``pending_native_translation`` -- the language is registered here by
  its ISO code and English name, but no reliable translation exists in
  the project yet. Fallback text is never counted as translated.
- ``sign_language_interpreter_required`` -- a sign language. Support
  means qualified local interpreters and Deaf-community review; signs
  are never invented by this project.

Ethnologue's exact 7,170 list is not public and its counting differs
slightly from the public ISO 639-3 table (which lists living individual
languages plus macrolanguages). This registry therefore contains every
living language in the public ISO table, plus a few legacy/constructed
languages already translated in this project, and reports the remaining
numerical gap honestly instead of inventing entries to reach 7,170.
"""

from __future__ import annotations

from automation_language_registry_data import ISO_LIVING_LANGUAGES

ETHNOLOGUE_2026_LIVING_LANGUAGES = 7170
ETHNOLOGUE_SOURCE = (
    "Ethnologue, 29th edition (2026), SIL Global: 7,170 languages in use; "
    "ISO 639-3 is the underlying code standard; codes source: "
    "iso639-3.sil.org"
)

# ISO 639-1 (alpha-2) <-> ISO 639-3 (alpha-3) code mapping, living only.
ALPHA2_TO_ALPHA3 = {
    alpha2: alpha3
    for alpha3, alpha2, _name, _scope in ISO_LIVING_LANGUAGES
    if alpha2
}
# Legacy alpha-2 codes no longer in the living ISO table.
ALPHA2_TO_ALPHA3.setdefault("jw", "jav")  # Javanese, pre-1989 code
ALPHA3_TO_ALPHA2 = {v: k for k, v in ALPHA2_TO_ALPHA3.items()}

# Languages already present in this project that are not marked living
# individual/macrolanguages in ISO 639-3 (constructed, historical or
# collective codes). Kept registered so nothing already supported is
# dropped; they are not counted as ISO living languages.
EXTRA_REGISTERED_LANGUAGES = {
    "bh": "Bihari", "cop": "Coptic", "eo": "Esperanto",
    "ia": "Interlingua", "ie": "Interlingue", "io": "Ido",
    "jbo": "Lojban", "lzh": "Literary Chinese", "nah": "Nahuatl",
    "nci": "Classical Nahuatl", "sa": "Sanskrit", "tlh": "Klingon",
    "tok": "Toki Pona", "unm": "Unami", "vo": "Volapük",
    "pi": "Pali", "ajp": "South Levantine Arabic",
}

# Every living language in the ISO 639-3 table, by alpha-3 code.
# Sign languages are kept separate so they are never treated as text
# to invent: real support = qualified local interpreters + Deaf review.
REGISTERED_LANGUAGES = {}
SIGN_LANGUAGES = {}
ISO_LIVING_INDIVIDUAL_COUNT = 0
ISO_LIVING_MACROLANGUAGE_COUNT = 0
for _alpha3, _alpha2, _name, _scope in ISO_LIVING_LANGUAGES:
    if _scope == "M":
        ISO_LIVING_MACROLANGUAGE_COUNT += 1
    else:
        ISO_LIVING_INDIVIDUAL_COUNT += 1
    if "sign language" in _name.lower():
        SIGN_LANGUAGES[_alpha3] = _name
    else:
        REGISTERED_LANGUAGES[_alpha3] = _name
REGISTERED_LANGUAGES.update(EXTRA_REGISTERED_LANGUAGES)
del _alpha3, _alpha2, _name, _scope


def canonical_code(code: str) -> str:
    """Map an alpha-2 code to its alpha-3 code; pass others through."""
    normalized = str(code or "").strip().lower()
    return ALPHA2_TO_ALPHA3.get(normalized, normalized)


def language_status(code: str, translated_codes) -> str:
    """Honest status for one language code (alpha-2 or alpha-3)."""
    normalized = str(code or "").strip().lower()
    canonical = canonical_code(normalized)
    if canonical in SIGN_LANGUAGES or normalized in SIGN_LANGUAGES:
        return "sign_language_interpreter_required"
    translated = {canonical_code(c) for c in translated_codes}
    translated |= {str(c).strip().lower() for c in translated_codes}
    if canonical in translated or normalized in translated:
        return "translated_native_review_pending"
    if canonical in REGISTERED_LANGUAGES or normalized in REGISTERED_LANGUAGES:
        return "pending_native_translation"
    return "not_registered_yet"


def pending_languages(translated_codes) -> list:
    """Registered languages still waiting for native translation."""
    done = {canonical_code(c) for c in translated_codes}
    done |= {str(c).strip().lower() for c in translated_codes}
    return sorted(
        code for code in REGISTERED_LANGUAGES if code not in done
    )


def language_registry_report(translated_codes) -> dict:
    """Coverage toward the Ethnologue 2026 target, without pretending."""
    done = sorted(set(translated_codes))
    pending = pending_languages(done)
    registered = len(REGISTERED_LANGUAGES) + len(SIGN_LANGUAGES)
    return {
        "ok": True,
        "escalate": False,
        "target_living_languages": ETHNOLOGUE_2026_LIVING_LANGUAGES,
        "target_source": ETHNOLOGUE_SOURCE,
        "translated_languages": len(done),
        "translated_codes": done,
        "registered_languages": registered,
        "iso_living_individual_languages": ISO_LIVING_INDIVIDUAL_COUNT,
        "iso_living_macrolanguages": ISO_LIVING_MACROLANGUAGE_COUNT,
        "extra_registered_languages": len(EXTRA_REGISTERED_LANGUAGES),
        "pending_native_translation": len(pending),
        "pending_codes": pending,
        "sign_languages_registered": len(SIGN_LANGUAGES),
        "sign_language_rule": (
            "local sign language comes from qualified interpreters and "
            "the Deaf community; signs are never invented"
        ),
        "not_yet_registered_estimate": max(
            0, ETHNOLOGUE_2026_LIVING_LANGUAGES - registered
        ),
        "registry_note": (
            "every language marked living in the public ISO 639-3 table "
            "is registered by code and name; Ethnologue's exact 7,170 "
            "list is not public and counts slightly differently, so the "
            "remaining numerical gap is reported, never filled with "
            "invented entries"
        ),
        "translated_percent_of_target": round(
            100 * len(done) / ETHNOLOGUE_2026_LIVING_LANGUAGES, 2
        ),
        "rule": (
            "fallback is never counted as translated; a language only "
            "counts when native speakers provide and review real text"
        ),
        "next_step": (
            "translate with native speakers, most-spoken first; every "
            "registered language without a phrase pack stays honestly "
            "pending until real reviewed text exists"
        ),
    }


def parse_iso6393_table(text: str) -> dict:
    """Parse the official ISO 639-3 tab-delimited code table.

    Expected columns include Id, Part1, Scope, Language_Type, Ref_Name.
    Only living languages are returned; names containing "Sign
    Language" are flagged so they are never treated as text to invent.
    This registers codes and names only -- it creates no translation.
    """
    lines = [line for line in str(text or "").splitlines() if line.strip()]
    if not lines:
        return {"ok": False, "escalate": True, "reason": "empty table",
                "languages": {}, "sign_languages": {}}
    header = [cell.strip() for cell in lines[0].split("\t")]
    try:
        id_i = header.index("Id")
        type_i = header.index("Language_Type")
        name_i = header.index("Ref_Name")
    except ValueError:
        return {"ok": False, "escalate": True,
                "reason": "unexpected ISO 639-3 header: " + ",".join(header),
                "languages": {}, "sign_languages": {}}
    languages, sign_languages = {}, {}
    for line in lines[1:]:
        cells = line.split("\t")
        if len(cells) <= max(id_i, type_i, name_i):
            continue
        if cells[type_i].strip() != "L":  # living only
            continue
        code = cells[id_i].strip().lower()
        name = cells[name_i].strip()
        if not code or not name:
            continue
        if "sign language" in name.lower():
            sign_languages[code] = name
        else:
            languages[code] = name
    return {
        "ok": True,
        "escalate": False,
        "languages": languages,
        "sign_languages": sign_languages,
        "living_count": len(languages) + len(sign_languages),
        "rule": "registration only; no translation is created by importing",
    }
