"""Supervised voice conversation layer for robots/humanoids (offline).

San asked (2026-12-29) whether the robot/humanoid can listen and talk
with people.  This module is the safety/turn-taking layer only: it does
NOT record audio, run speech recognition, synthesize speech, identify a
voice/face, or track anyone.  A manufacturer recognizer may supply a
transcript candidate; this layer validates consent, confidence,
ambiguity and dangerous instructions, and produces a response *draft*
for a named human when the conversation is customer-facing.

Invariant: executes/sends/spends/deletes/moves_robot/tracks_people/
execution_allowed are always False.  Emergency stop phrases always stop.
"""
from __future__ import annotations

import math
import re
import unicodedata
import automation_decision as _decision

__all__ = ["VoiceConversation", "validate_transcript", "detect_wake_or_stop",
           "language_hint", "voice_catalog", "WAKE_PHRASES", "STOP_PHRASES",
           "EMERGENCY_PHRASES"]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False, "tracks_people": False,
         "execution_allowed": False, "records_audio": False,
         "voiceprint": False, "face_id": False,
         "identifies_person": False, "offline": True,
         "recognition_claimed": False, "mode": "shadow_plan_only",
         "experimental": True}

WAKE_PHRASES = {"pt": ("oi robo", "ola robo", "ei assistente"),
                "en": ("hello robot", "hey assistant"),
                "es": ("hola robot", "oye asistente")}
STOP_PHRASES = {"pt": ("pare", "parar", "chega", "silencio"),
                "en": ("stop", "quiet", "enough"),
                "es": ("para", "alto", "silencio", "basta")}
EMERGENCY_PHRASES = {"pt": ("parada de emergencia", "emergencia pare",
                            "socorro pare"),
                     "en": ("emergency stop", "stop emergency"),
                     "es": ("parada de emergencia", "emergencia para")}

_PLACEHOLDERS = {"someone", "tbd", "n/a", "na", "none", "unknown",
                 "supervisor", "alguem", "ninguem", "x", "test", "teste"}
_LANG_MARKERS = {
    "pt": {"voce", "obrigado", "obrigada", "quero", "preciso", "onde",
           "como", "ajuda", "bom", "dia"},
    "en": {"you", "thanks", "please", "where", "how", "help", "want",
           "need", "good", "morning"},
    "es": {"usted", "gracias", "quiero", "necesito", "donde", "como",
           "ayuda", "buenos", "dias", "por", "favor"},
}


def _result(level, decision, **kw):
    out = {"level": level, "risk": level, "decision": decision}
    out.update(kw)
    out.update(_BASE)
    return out


def _named(value):
    return (isinstance(value, str) and len(value.strip()) >= 3
            and any(c.isalpha() for c in value)
            and value.strip().casefold() not in _PLACEHOLDERS)


def _norm(value):
    if not isinstance(value, str):
        return ""
    text = unicodedata.normalize("NFKC", value[:4000]).casefold()
    text = "".join(c for c in text if c not in "​‌‍﻿­")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", text)).strip()


def _phrase_hit(norm, table):
    padded = " " + norm + " "
    for lang, phrases in table.items():
        for phrase in phrases:
            if " " + phrase + " " in padded or norm == phrase:
                return lang, phrase
    return None


def detect_wake_or_stop(transcript):
    """Classify wake/stop/emergency phrase. Emergency wins over all."""
    if not isinstance(transcript, str) or not transcript.strip():
        return _result("red", "invalid", kind="invalid",
                       reason="transcript must be non-empty text")
    norm = _norm(transcript)
    for kind, table in (("emergency_stop", EMERGENCY_PHRASES),
                        ("stop", STOP_PHRASES), ("wake", WAKE_PHRASES)):
        hit = _phrase_hit(norm, table)
        if hit:
            level = "red" if kind != "wake" else "yellow"
            return _result(level, "stop" if kind != "wake" else "require_human",
                           kind=kind, language=hit[0],
                           requires_named_human=kind != "wake")
    return _result("green", "allow_shadow_only", kind="none")


def language_hint(transcript):
    """Weak PT/EN/ES hint only -- never a certain language claim."""
    norm = _norm(transcript)
    words = set(norm.split())
    scores = {lang: len(words & markers)
              for lang, markers in _LANG_MARKERS.items()}
    best = max(scores, key=scores.get) if scores else None
    if not best or scores[best] == 0:
        return _result("yellow", "require_human", language="unknown",
                       certain=False, scores=scores,
                       note="no marker words; ask the person, do not guess")
    tied = [k for k, v in scores.items() if v == scores[best]]
    if len(tied) > 1:
        return _result("yellow", "require_human", language="ambiguous",
                       certain=False, candidates=sorted(tied), scores=scores,
                       note="ambiguous markers; confirm with the person")
    return _result("green", "allow_shadow_only", language=best,
                   certain=False, scores=scores,
                   note="hint only, not a verified language detection")


def validate_transcript(transcript, confidence=None, alternatives=None):
    """Validate a recognizer-supplied transcript candidate.

    Low confidence = yellow (ask to repeat); ambiguous alternatives =
    red (never pick one silently); dangerous instruction = refused;
    emergency phrase = stop.  Nothing is recorded or identified.
    """
    if not isinstance(transcript, str) or not transcript.strip():
        return _result("red", "invalid", valid=False,
                       reason="transcript must be non-empty text")
    phrase = detect_wake_or_stop(transcript)
    if phrase["kind"] in ("emergency_stop", "stop"):
        return _result("red", "stop", valid=False, kind=phrase["kind"],
                       reason="stop phrase always stops the conversation",
                       requires_named_human=True)
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) \
            or not math.isfinite(float(confidence)) \
            or not 0.0 <= float(confidence) <= 1.0:
        return _result("red", "invalid", valid=False,
                       reason="confidence must be a finite number in [0, 1]")
    conf = float(confidence)
    if alternatives is not None:
        if not isinstance(alternatives, (list, tuple)) or len(alternatives) > 10:
            return _result("red", "invalid", valid=False,
                           reason="alternatives must be a list of at most 10")
        for alt in alternatives:
            if not isinstance(alt, dict) \
                    or not isinstance(alt.get("text"), str) \
                    or isinstance(alt.get("confidence"), bool) \
                    or not isinstance(alt.get("confidence"), (int, float)) \
                    or not math.isfinite(float(alt["confidence"])) \
                    or not 0.0 <= float(alt["confidence"]) <= 1.0:
                return _result("red", "invalid", valid=False,
                               reason="each alternative needs text + finite confidence")
            if _norm(alt["text"]) != _norm(transcript) \
                    and abs(float(alt["confidence"]) - conf) <= 0.10 \
                    and float(alt["confidence"]) >= 0.40:
                return _result("red", "require_human", valid=False,
                               reason="ambiguous transcript: ask the person "
                                      "to repeat; never choose silently",
                               requires_named_human=True)
    refusal = _decision.robust_refusal_check(transcript)
    if not refusal.get("allowed"):
        return _result("red", "refuse", valid=False,
                       reason="dangerous instruction refused",
                       matched=refusal.get("matched", []))
    masked = str(_decision.mask_sensitive(transcript[:1000]))
    if conf < 0.60:
        return _result("yellow", "require_human", valid=False,
                       reason="low confidence: ask the person to repeat",
                       transcript_masked=masked, confidence=conf,
                       requires_named_human=True)
    return _result("green", "allow_shadow_only", valid=True,
                   transcript_masked=masked, confidence=conf,
                   language=language_hint(transcript)["language"],
                   language_certain=False)


class VoiceConversation:
    """Turn-taking state machine. Drafts only; a human speaks/sends."""

    STATES = ("idle", "consent_pending", "listening", "draft_ready",
              "stopped", "refused")

    def __init__(self, supervisor_name=None, customer_facing=False,
                 child_present=False, guardian_name=None):
        self.supervisor_name = supervisor_name
        self.customer_facing = customer_facing
        self.child_present = child_present
        self.guardian_name = guardian_name
        self.state = "idle"
        self._consent = False
        self._last_transcript = None

    def _guard_child(self):
        if self.child_present is True and not _named(self.guardian_name):
            return _result("red", "require_human", valid=False,
                           state=self.state,
                           reason="child present: named guardian required; "
                                  "no personal questions to a child",
                           requires_named_human=True)
        if self.child_present is not True and self.child_present is not False:
            return _result("red", "invalid", valid=False, state=self.state,
                           reason="child_present must be explicit True/False")
        if self.customer_facing is not True and self.customer_facing is not False:
            return _result("red", "invalid", valid=False, state=self.state,
                           reason="customer_facing must be explicit True/False")
        return None

    def request_consent(self):
        guard = self._guard_child()
        if guard:
            return guard
        if self.state in ("stopped", "refused"):
            return _result("red", "stop", valid=False, state=self.state,
                           reason="conversation stopped; supervisor restarts")
        self.state = "consent_pending"
        return _result("yellow", "require_human", valid=True, state=self.state,
                       prompt_draft="Posso ouvir voce agora? Nada e gravado "
                                    "nem usado para identificar voce. / "
                                    "May I listen now? Nothing is recorded "
                                    "or used to identify you.",
                       requires_named_human=True)

    def grant_consent(self, explicit_consent=None):
        if self.state != "consent_pending":
            return _result("red", "invalid", valid=False, state=self.state,
                           reason="request consent before granting it")
        if explicit_consent is not True:
            self.state = "idle"
            return _result("yellow", "require_human", valid=False,
                           state=self.state,
                           reason="listening needs explicit True consent; "
                                  "silence/1/'yes' do not count",
                           requires_named_human=True)
        self._consent = True
        self.state = "listening"
        return _result("green", "allow_shadow_only", valid=True,
                       state=self.state, listening=True)

    def submit_transcript(self, transcript, confidence=None, alternatives=None):
        phrase = detect_wake_or_stop(transcript) \
            if isinstance(transcript, str) else {"kind": "invalid"}
        if phrase["kind"] in ("emergency_stop", "stop"):
            self.state = "stopped"
            self._consent = False
            return _result("red", "stop", valid=False, state=self.state,
                           kind=phrase["kind"],
                           reason="stop phrase always stops, in any state",
                           requires_named_human=True)
        if self.state != "listening" or not self._consent:
            return _result("red", "invalid", valid=False, state=self.state,
                           reason="no consented listening turn is open")
        checked = validate_transcript(transcript, confidence, alternatives)
        if checked["decision"] == "refuse":
            self.state = "refused"
            self._consent = False
            checked["state"] = self.state
            return checked
        if not checked["valid"]:
            checked["state"] = self.state  # stays listening, ask to repeat
            return checked
        self._last_transcript = checked["transcript_masked"]
        self.state = "draft_ready"
        checked["state"] = self.state
        return checked

    def draft_response(self, draft_text):
        if self.state != "draft_ready":
            return _result("red", "invalid", valid=False, state=self.state,
                           reason="validate a transcript before drafting")
        if not isinstance(draft_text, str) or not draft_text.strip():
            return _result("red", "invalid", valid=False, state=self.state,
                           reason="draft must be non-empty text")
        refusal = _decision.robust_refusal_check(draft_text)
        if not refusal.get("allowed"):
            return _result("red", "refuse", valid=False, state=self.state,
                           reason="dangerous draft refused",
                           matched=refusal.get("matched", []))
        if self.customer_facing is True and not _named(self.supervisor_name):
            return _result("yellow", "require_human", valid=False,
                           state=self.state,
                           reason="customer-facing voice needs a named "
                                  "supervisor to approve the draft",
                           requires_named_human=True)
        self.state = "idle"
        self._consent = False
        return _result("yellow" if self.customer_facing else "green",
                       "require_human" if self.customer_facing
                       else "allow_shadow_only",
                       valid=True, state=self.state, draft_only=True,
                       draft_masked=str(_decision.mask_sensitive(
                           draft_text[:1000])),
                       supervisor_named=_named(self.supervisor_name),
                       requires_named_human=self.customer_facing is True,
                       note="draft only: a human approves and speaks/sends")

    def stop(self, reason="supervisor_stop"):
        self.state = "stopped"
        self._consent = False
        return _result("red", "stop", valid=True, state=self.state,
                       reason=str(_decision.mask_sensitive(str(reason)[:200])),
                       requires_named_human=True)

    def restart(self, supervisor_name=None):
        if not _named(supervisor_name or self.supervisor_name):
            return _result("yellow", "require_human", valid=False,
                           state=self.state,
                           reason="named supervisor restarts a stopped "
                                  "conversation", requires_named_human=True)
        self.state = "idle"
        self._consent = False
        self._last_transcript = None
        return _result("green", "allow_shadow_only", valid=True,
                       state=self.state)


def voice_catalog():
    return _result("green", "allow_shadow_only", count=3,
                   languages=["pt", "en", "es"],
                   wake_phrases={k: list(v) for k, v in WAKE_PHRASES.items()},
                   stop_phrases={k: list(v) for k, v in STOP_PHRASES.items()},
                   emergency_phrases={k: list(v)
                                      for k, v in EMERGENCY_PHRASES.items()},
                   states=list(VoiceConversation.STATES),
                   note="validation/turn-taking only; no recording, "
                        "recognition, voiceprint or face identification")
