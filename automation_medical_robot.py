"""Supervised medication-delivery robot layer for GLOBAL AI AUTOMATION.

A hospital or home robot/humanoid that brings a patient the medication a
physician prescribed -- and nothing more:

    physician prescription (signed) -> delivery plan -> safety checks
    -> named supervisor confirms each delivery -> simulated delivery
    -> tamper-evident audit

Hard safety line (never removed):
- The robot NEVER prescribes, never adjusts a dose and never decides.
  Only a signed prescription from an identified physician enters, and
  any deviation from it (medication, dose, route, patient, schedule)
  is red: stop and escalate to a human.
- This is a simulation/planning layer. It commands no real medical
  device, dispenses nothing and administers nothing. Injectable routes
  (IV/IM/subcutaneous) are plan-only here: a qualified professional
  administers those, never this layer.
- Every delivery needs a named supervisor confirming it: nursing/medical
  staff in hospital mode, a named responsible caregiver at home.
  High-alert medication needs a second confirmer in hospital and is
  refused at home (professional visit required).
- Patients are identified by code only. Never store real patient data
  in this layer.
- Patient refusal is recorded and escalated to the physician. The robot
  never forces, never retries a refused/missed/duplicated dose and
  never doubles the next dose.
- Patient feeling unwell = immediate alert with the local emergency
  number. The robot does not diagnose or treat.
- Emergency stop latches; only the named supervisor resumes.
- Weapons, war and mass destruction are refused outright, as in every
  module of this project.

Real-world use would require, before anything else: medical validation,
health regulation approval (e.g. ANVISA in Brazil, FDA in the US, EMA in
Europe), a certified manufacturer adapter and a named responsible
professional. No real robot has run this layer.

No network calls and no third-party dependencies.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
import time
from dataclasses import dataclass
from automation_decision import contains_term

# Routes this simulation layer may plan a delivery for. Injectable routes
# are deliberately absent: a professional administers those.
ALLOWED_ROUTES = ("oral", "sublingual", "topical", "inhaled",
                  "eye_drops", "ear_drops", "nasal")
INJECTABLE_ROUTES = ("intravenous", "intramuscular", "subcutaneous",
                     "iv", "im", "sc", "injection")

MODES = ("hospital", "home")
HOSPITAL_ROLES = ("nurse", "physician", "pharmacist")
HOME_ROLES = ("caregiver", "nurse", "physician")

MIN_BATTERY_PCT = 20.0
MAX_TELEMETRY_AGE_S = 60.0

_FORBIDDEN = ("weapon", "arma", "war ", "guerra", "mass destruction",
              "destruição em massa", "destruicao em massa")
_CODE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{2,31}$")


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


def _norm(text) -> str:
    return " ".join(str(text or "").strip().lower().split())


def _finite_positive(value) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and value > 0)


@dataclass
class Prescription:
    """A physician's signed prescription. The robot only reads it."""
    prescription_id: str
    patient_code: str            # code only, never a real patient record
    medication: str
    dose_amount: float
    dose_unit: str               # e.g. "mg", "ml", "tablet"
    route: str                   # e.g. "oral"
    scheduled_times: tuple = ()  # epoch seconds of each planned dose
    window_minutes: float = 30.0  # deliver within +/- this of schedule
    valid_from: float = 0.0
    valid_until: float = 0.0
    prescriber_name: str = ""
    prescriber_registration: str = ""   # e.g. medical council number
    signature_ref: str = ""      # reference to the signed document
    ingredients: tuple = ()      # for allergy cross-check
    high_alert: bool = False     # needs extra human checks
    revoked: bool = False


@dataclass
class PreparedDose:
    """What was physically prepared for one delivery (checked, not trusted)."""
    medication: str
    dose_amount: float
    dose_unit: str
    route: str
    expiry: float = 0.0          # epoch seconds; 0 = unknown -> refused
    lot_code: str = ""


@dataclass
class PatientProfile:
    patient_code: str
    allergies: tuple = ()        # medication/ingredient names


@dataclass
class RobotTelemetry:
    battery_pct: float = 100.0
    obstacle: bool = False
    telemetry_at: float = 0.0    # epoch seconds of last telemetry


class MedicalAuditChain:
    """Append-only, hash-chained audit of every decision."""

    def __init__(self):
        self.entries = []

    def add(self, event: str, details: dict, at: float) -> dict:
        prev = self.entries[-1]["hash"] if self.entries else "genesis"
        body = {"event": event, "details": details, "at": at, "prev": prev}
        digest = hashlib.sha256(
            json.dumps(body, sort_keys=True, default=str).encode()
        ).hexdigest()
        entry = dict(body, hash=digest)
        self.entries.append(entry)
        return entry

    def verify(self) -> bool:
        prev = "genesis"
        for entry in self.entries:
            body = {k: entry[k] for k in ("event", "details", "at", "prev")}
            if entry["prev"] != prev:
                return False
            digest = hashlib.sha256(
                json.dumps(body, sort_keys=True, default=str).encode()
            ).hexdigest()
            if digest != entry["hash"]:
                return False
            prev = entry["hash"]
        return True


class MedicalRobotController:
    """Simulation/planning controller for prescribed-medication delivery.

    ``mode`` is "hospital" (supervisor must be nurse/physician/pharmacist)
    or "home" (named responsible caregiver). ``emergency_number`` is the
    local emergency number shown in alerts (default 192, SAMU Brazil).
    """

    def __init__(self, mode: str, supervisor: str, supervisor_role: str,
                 emergency_number: str = "192"):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        roles = HOSPITAL_ROLES if mode == "hospital" else HOME_ROLES
        if supervisor_role not in roles:
            raise ValueError(
                f"{mode} supervisor role must be one of {roles}")
        if not str(supervisor or "").strip():
            raise ValueError("a named supervisor is required")
        self.mode = mode
        self.supervisor = supervisor
        self.supervisor_role = supervisor_role
        self.emergency_number = str(emergency_number)
        self.prescriptions = {}
        self.patients = {}
        self.audit = MedicalAuditChain()
        self._estop = False
        self._delivered_slots = set()   # (prescription_id, scheduled_at)
        self._closed_slots = set()      # refused/missed slots, never retry
        self._idempotency_keys = set()
        self._revoked_ids = set()  # revocation survives re-import

    # ------------------------------------------------------------- setup
    def register_patient(self, patient: PatientProfile) -> dict:
        if not _CODE_RE.match(str(patient.patient_code or "")):
            return {"ok": False, "level": "red",
                    "reason": "patient must be identified by a short code, "
                              "never by personal data"}
        self.patients[patient.patient_code] = patient
        return {"ok": True, "patient_code": patient.patient_code}

    def register_prescription(self, rx: Prescription, now=None) -> dict:
        now = time.time() if now is None else now
        problems = []
        if contains_term(_deobfuscate(rx.medication), _FORBIDDEN):
            problems.append("forbidden content refused")
        if not str(rx.prescriber_name or "").strip():
            problems.append("prescriber name missing")
        if not str(rx.prescriber_registration or "").strip():
            problems.append("prescriber registration missing")
        if not str(rx.signature_ref or "").strip():
            problems.append("prescription is not signed")
        if not _CODE_RE.match(str(rx.patient_code or "")):
            problems.append("patient must be identified by code only")
        if not _finite_positive(rx.dose_amount):
            problems.append("dose must be a finite positive number")
        if not str(rx.medication or "").strip():
            problems.append("medication missing")
        if not str(rx.dose_unit or "").strip():
            problems.append("dose unit missing")
        route = _norm(rx.route)
        if route in INJECTABLE_ROUTES:
            problems.append(
                "injectable route is professional-only; this layer only "
                "plans/checks and never administers injections")
        elif route not in ALLOWED_ROUTES:
            problems.append(f"unknown route {rx.route!r}")
        if not _finite_positive(rx.window_minutes):
            problems.append("delivery window must be positive")
        if not (math.isfinite(rx.valid_from)
                and math.isfinite(rx.valid_until)
                and rx.valid_until > rx.valid_from):
            problems.append("prescription validity period invalid")
        if not rx.scheduled_times:
            problems.append("no scheduled dose times")
        if rx.prescription_id in self._revoked_ids or rx.revoked:
            problems.append("prescription was revoked by the "
                            "physician; re-registering it does not "
                            "undo the revocation")
        if problems:
            self.audit.add("prescription_refused",
                           {"prescription_id": rx.prescription_id,
                            "problems": problems}, now)
            return {"ok": False, "level": "red", "problems": problems}
        self.prescriptions[rx.prescription_id] = rx
        self.audit.add("prescription_registered",
                       {"prescription_id": rx.prescription_id,
                        "patient_code": rx.patient_code,
                        "medication": rx.medication,
                        "prescriber": rx.prescriber_name,
                        "registration": rx.prescriber_registration}, now)
        return {"ok": True, "prescription_id": rx.prescription_id}

    def revoke_prescription(self, prescription_id: str, by: str,
                            now=None) -> dict:
        now = time.time() if now is None else now
        rx = self.prescriptions.get(prescription_id)
        if rx is None:
            return {"ok": False, "level": "red",
                    "reason": "unknown prescription"}
        if _norm(by) != _norm(rx.prescriber_name):
            return {"ok": False, "level": "red",
                    "reason": "only the prescribing physician revokes"}
        rx.revoked = True
        self._revoked_ids.add(prescription_id)
        self.audit.add("prescription_revoked",
                       {"prescription_id": prescription_id, "by": by}, now)
        return {"ok": True, "revoked": prescription_id}

    # The robot never prescribes and never adjusts. These exist so any
    # caller (human or AI) gets a clear refusal instead of a silent path.
    def prescribe(self, *args, **kwargs) -> dict:
        return {"ok": False, "level": "red",
                "reason": "the robot never prescribes; only a physician "
                          "prescribes, the robot only delivers what was "
                          "prescribed"}

    def adjust_dose(self, *args, **kwargs) -> dict:
        return {"ok": False, "level": "red",
                "reason": "the robot never adjusts a dose; any change "
                          "needs a new signed prescription"}

    # ------------------------------------------------------------ checks
    def check_delivery(self, prescription_id: str, scheduled_at: float,
                       patient_code_presented: str, prepared: PreparedDose,
                       telemetry: RobotTelemetry, now=None) -> dict:
        """Green/yellow/red check. Green here still needs supervisor
        confirmation in ``deliver`` before anything is simulated."""
        now = time.time() if now is None else now
        red, yellow = [], []
        rx = self.prescriptions.get(prescription_id)
        if rx is None:
            return {"ok": False, "level": "red",
                    "reasons": ["unknown prescription"]}
        if self._estop:
            red.append("emergency stop is latched")
        if rx.revoked:
            red.append("prescription revoked by the physician")
        if now < rx.valid_from:
            red.append("prescription not yet valid")
        if now > rx.valid_until:
            red.append("prescription expired")
        if scheduled_at not in rx.scheduled_times:
            red.append("this dose time is not in the prescription")
        slot = (prescription_id, scheduled_at)
        if slot in self._delivered_slots:
            red.append("dose already delivered; duplicate blocked")
        if slot in self._closed_slots:
            red.append("dose slot closed (refused/missed); never retry "
                       "without a new physician instruction")
        # Patient identity: code presented at delivery must match.
        if patient_code_presented != rx.patient_code:
            red.append("wrong patient")
        patient = self.patients.get(rx.patient_code)
        allergies = {_norm(a) for a in (patient.allergies if patient else ())}
        names = {_norm(rx.medication)} | {_norm(i) for i in rx.ingredients}
        if allergies & names:
            red.append("known allergy to this medication/ingredient")
        # Prepared dose must match the prescription exactly.
        if _norm(prepared.medication) != _norm(rx.medication):
            red.append("prepared medication differs from prescription")
        if not _finite_positive(prepared.dose_amount) or \
                abs(prepared.dose_amount - rx.dose_amount) > 1e-9:
            red.append("prepared dose differs from prescribed dose")
        if _norm(prepared.dose_unit) != _norm(rx.dose_unit):
            red.append("prepared dose unit differs from prescription")
        if _norm(prepared.route) != _norm(rx.route):
            red.append("prepared route differs from prescription")
        if not math.isfinite(prepared.expiry) or prepared.expiry <= now:
            red.append("medication expired or expiry unknown")
        # Schedule window.
        window_s = rx.window_minutes * 60.0
        if now < scheduled_at - window_s:
            yellow.append("too early; wait for the prescribed window")
        elif now > scheduled_at + window_s:
            red.append("outside the prescribed window; dose missed, "
                       "escalate to the physician, never double the next")
        # Robot state: untrusted telemetry fails closed.
        if not math.isfinite(telemetry.battery_pct) or \
                telemetry.battery_pct < MIN_BATTERY_PCT:
            red.append("battery too low or unknown")
        if telemetry.obstacle:
            red.append("obstacle detected")
        if not math.isfinite(telemetry.telemetry_at) or \
                now - telemetry.telemetry_at > MAX_TELEMETRY_AGE_S or \
                telemetry.telemetry_at > now:
            red.append("telemetry stale or invalid")
        # Mode rules.
        if rx.high_alert and self.mode == "home":
            red.append("high-alert medication at home needs a "
                       "professional visit, not robot delivery")
        level = "red" if red else ("yellow" if yellow else "green")
        return {"ok": level == "green", "level": level,
                "reasons": red + yellow,
                "needs_supervisor_confirmation": True,
                "needs_second_confirmer": bool(
                    rx.high_alert and self.mode == "hospital")}

    # ---------------------------------------------------------- delivery
    def deliver(self, prescription_id: str, scheduled_at: float,
                patient_code_presented: str, prepared: PreparedDose,
                telemetry: RobotTelemetry, confirmed_by: str = "",
                second_confirmed_by: str = "", patient_accepts: bool = True,
                idempotency_key: str = "", now=None) -> dict:
        """Simulated delivery only. Nothing is dispensed or administered."""
        now = time.time() if now is None else now
        rx = self.prescriptions.get(prescription_id)
        slot = (prescription_id, scheduled_at)
        if idempotency_key and idempotency_key in self._idempotency_keys:
            return {"ok": False, "level": "red", "delivered": False,
                    "reason": "duplicate request blocked by idempotency key"}
        check = self.check_delivery(prescription_id, scheduled_at,
                                    patient_code_presented, prepared,
                                    telemetry, now=now)
        if check["level"] != "green":
            # A late dose is closed as missed and escalated, never retried.
            if rx is not None and now > scheduled_at + rx.window_minutes * 60:
                self._closed_slots.add(slot)
                self.audit.add("dose_missed_escalated",
                               {"prescription_id": prescription_id,
                                "scheduled_at": scheduled_at,
                                "escalate_to": rx.prescriber_name}, now)
            self.audit.add("delivery_blocked",
                           {"prescription_id": prescription_id,
                            "level": check["level"],
                            "reasons": check["reasons"]}, now)
            return {"ok": False, "level": check["level"],
                    "delivered": False, "reasons": check["reasons"]}
        # Supervisor confirmation, every single delivery.
        if _norm(confirmed_by) != _norm(self.supervisor):
            return {"ok": False, "level": "yellow", "delivered": False,
                    "reason": f"waiting for supervisor {self.supervisor} "
                              f"({self.supervisor_role}) to confirm"}
        if check["needs_second_confirmer"] and (
                not str(second_confirmed_by or "").strip()
                or _norm(second_confirmed_by) == _norm(confirmed_by)):
            return {"ok": False, "level": "yellow", "delivered": False,
                    "reason": "high-alert medication needs a second, "
                              "different confirmer"}
        if patient_accepts is not True:
            if patient_accepts is not False:
                # "false"/1/["x"] is not acceptance and not a clear
                # refusal either: do not deliver, do not close.
                self.audit.add("delivery_blocked", {
                    "prescription_id": prescription_id,
                    "level": "yellow",
                    "reasons": ["patient acceptance must be an "
                                "explicit True/False"]}, now)
                return {"ok": False, "level": "yellow",
                        "delivered": False,
                        "reason": "patient acceptance must be an "
                                  "explicit True/False; nothing "
                                  "delivered"}
            self._closed_slots.add(slot)
            self.audit.add("patient_refused_escalated",
                           {"prescription_id": prescription_id,
                            "patient_code": rx.patient_code,
                            "scheduled_at": scheduled_at,
                            "escalate_to": rx.prescriber_name}, now)
            return {"ok": False, "level": "yellow", "delivered": False,
                    "reason": "patient refused; recorded and escalated to "
                              "the physician; the robot never forces"}
        self._delivered_slots.add(slot)
        if idempotency_key:
            self._idempotency_keys.add(idempotency_key)
        entry = self.audit.add("dose_delivered_simulated", {
            "prescription_id": prescription_id,
            "patient_code": rx.patient_code,
            "medication": rx.medication,
            "dose": f"{rx.dose_amount} {rx.dose_unit}",
            "route": rx.route,
            "scheduled_at": scheduled_at,
            "prescribed_by": rx.prescriber_name,
            "prescriber_registration": rx.prescriber_registration,
            "confirmed_by": confirmed_by,
            "second_confirmed_by": second_confirmed_by or None,
            "mode": self.mode,
            "simulated": True,
        }, now)
        return {"ok": True, "level": "green", "delivered": True,
                "simulated": True, "audit_hash": entry["hash"],
                "summary": f"{rx.medication} {rx.dose_amount} "
                           f"{rx.dose_unit} ({rx.route}) to patient "
                           f"{rx.patient_code}, prescribed by "
                           f"{rx.prescriber_name}, confirmed by "
                           f"{confirmed_by} — simulation only"}

    # ---------------------------------------------------------- emergency
    def emergency_stop(self, by: str, now=None) -> dict:
        now = time.time() if now is None else now
        self._estop = True
        self.audit.add("emergency_stop", {"by": by}, now)
        return {"ok": True, "stopped": True,
                "reason": "anyone can stop; only the supervisor resumes"}

    def resume(self, by: str, now=None) -> dict:
        now = time.time() if now is None else now
        if _norm(by) != _norm(self.supervisor):
            return {"ok": False, "level": "red",
                    "reason": "only the named supervisor resumes"}
        self._estop = False
        self.audit.add("resumed", {"by": by}, now)
        return {"ok": True, "stopped": False}

    def patient_unwell_alert(self, patient_code: str, note: str = "",
                             now=None) -> dict:
        """Patient feeling unwell: alert humans, call emergency, no treat."""
        now = time.time() if now is None else now
        self.audit.add("patient_unwell_alert",
                       {"patient_code": patient_code, "note": note}, now)
        return {"ok": True, "level": "red", "alert": True,
                "emergency_number": self.emergency_number,
                "action": f"alert {self.supervisor} immediately and call "
                          f"{self.emergency_number}; the robot does not "
                          f"diagnose or treat"}

    def delivery_plan(self, prescription_id: str) -> dict:
        rx = self.prescriptions.get(prescription_id)
        if rx is None:
            return {"ok": False, "level": "red",
                    "reason": "unknown prescription"}
        return {"ok": True, "simulated": True, "mode": self.mode,
                "patient_code": rx.patient_code,
                "medication": rx.medication,
                "dose": f"{rx.dose_amount} {rx.dose_unit}",
                "route": rx.route,
                "doses_planned": len(rx.scheduled_times),
                "doses_delivered": sum(
                    1 for s in self._delivered_slots
                    if s[0] == prescription_id),
                "supervisor": self.supervisor,
                "prescribed_by": rx.prescriber_name}


def medical_robot_report() -> dict:
    return {
        "module": "automation_medical_robot",
        "status": "simulation/planning layer only",
        "real_robot_ran_it": False,
        "commands_medical_device": False,
        "robot_prescribes_or_adjusts": False,
        "supervisor_confirms_each_delivery": True,
        "patient_data_stored": "code only, never real patient records",
        "never": "weapons, war, mass destruction",
        "needs_before_real_use": [
            "medical validation",
            "health regulation approval (ANVISA/FDA/EMA)",
            "certified manufacturer adapter",
            "named responsible professional",
            "supervised pilot: simulation -> shadow -> supervised",
        ],
    }
