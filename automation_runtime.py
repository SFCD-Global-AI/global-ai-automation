"""Local runtime pieces: panel state, persistence, routines and audit.

Everything here is local and explicit. The core still makes no network
calls, dangerous switches stay off by default, and optional adapters are
dry-run unless the owner separately enables an allowlisted action.
"""

from __future__ import annotations

import hashlib
import json
import os
import pathlib
import tempfile
from dataclasses import dataclass, field


@dataclass
class ControlPanelState:
    """Pause/stop/off state a visual panel can render and change."""

    owner: str
    mode: str = "running"  # running | paused | stopped | off
    level: str = "green"   # green | yellow | red
    responsible_on_call: bool = True
    audit: list[dict] = field(default_factory=list)

    def set_mode(self, mode: str, actor: str) -> dict:
        mode = {"pause":"paused","stop":"stopped","resume":"running"}.get(mode, mode)
        if mode not in {"running", "paused", "stopped", "off"}:
            return {"ok": False, "escalate": True, "reason": "unknown mode"}
        if not str(actor or "").strip():
            return {"ok": False, "escalate": True, "reason": "actor required"}
        self.mode = mode
        entry = {"actor": actor, "mode": mode, "level": self.level}
        self.audit.append(entry)
        return {"ok": True, "escalate": mode == "off", "state": self.snapshot()}

    def snapshot(self) -> dict:
        return {
            "owner": self.owner,
            "mode": self.mode,
            "level": self.level,
            "responsible_on_call": self.responsible_on_call,
            "constant_watching_required": False,
            "buttons": ["pause", "stop", "off", "resume"],
            "audit_entries": len(self.audit),
        }


class LocalStateStore:
    """Atomic JSON state in a folder the owner chooses."""

    def __init__(self, directory: str):
        self.directory = pathlib.Path(directory)
        self.path = self.directory / "global-ai-automation-state.json"

    def save(self, state: dict) -> dict:
        self.directory.mkdir(parents=True, exist_ok=True)
        # Normalize through JSON first so numeric keys checksum identically after load.
        state = json.loads(json.dumps(state, ensure_ascii=False, sort_keys=True))
        payload = json.dumps(state, ensure_ascii=False, sort_keys=True)
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        fd, tmp = tempfile.mkstemp(dir=str(self.directory), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(json.dumps(
                    {"sha256": digest, "state": state},
                    ensure_ascii=False, sort_keys=True))
            os.replace(tmp, self.path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        return {"ok": True, "path": str(self.path), "sha256": digest}

    def load(self) -> dict:
        if not self.path.exists():
            return {"ok": False, "escalate": False, "reason": "no saved state"}
        data = json.loads(self.path.read_text(encoding="utf-8"))
        payload = json.dumps(data["state"], ensure_ascii=False, sort_keys=True)
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        if digest != data.get("sha256"):
            return {"ok": False, "escalate": True, "reason": "state checksum mismatch"}
        return {"ok": True, "state": data["state"], "sha256": digest}


def routine_due_plan(routines: list[dict], now_hhmm: str,
                     panel_mode: str = "running") -> dict:
    """Return routines due at HH:MM; paused/stopped/off runs nothing."""
    if panel_mode != "running":
        return {"ok": True, "due": [], "reason": f"panel is {panel_mode}"}
    due = [r for r in routines or []
           if r.get("time") == now_hhmm and r.get("enabled") is True]
    return {"ok": True, "due": due, "count": len(due),
            "rule": "due is a plan; dangerous actions still need their switches"}


def audit_chain_append(entries: list[dict], event: dict) -> dict:
    """Append one tamper-evident audit entry."""
    if not isinstance(entries, (list, tuple)):
        entries = []
    entries = [e for e in entries if isinstance(e, dict)
               and isinstance(e.get("hash"), str)]
    if not isinstance(event, dict):
        event = {"invalid_event": True}
    previous = entries[-1]["hash"] if entries else "GENESIS"
    payload = json.dumps({"previous": previous, "event": event},
                         ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    entry = {"previous": previous, "event": event, "hash": digest}
    return {"ok": True, "entry": entry, "entries": list(entries or []) + [entry]}


def optional_adapter_contract(kind: str, allowed_actions: list[str],
                              owner_enabled: bool = False) -> dict:
    """Contract for a real adapter outside the zero-dependency core."""
    kinds = {"home_assistant", "mqtt", "ros2", "store_system",
             "business_system", "calendar", "email", "files"}
    problems = []
    if kind not in kinds:
        problems.append("unknown adapter kind")
    if not allowed_actions:
        problems.append("allowlist required")
    return {
        "ok": not problems, "escalate": bool(problems), "problems": problems,
        "kind": kind, "allowed_actions": list(allowed_actions or []),
        "dry_run": owner_enabled is not True,
        "rules": [
            "simulate first; owner enables each action separately",
            "least privilege credentials held by the owner, never in recipes",
            "unknown outcome blocks automatic retry",
            "certified manufacturer layer commands physical movement",
            "audit every attempt; pause/stop/off always available",
        ],
    }


def voice_interface_plan(language: str, consent: bool = False) -> dict:
    return {
        "ok": consent is True, "escalate": consent is not True,
        "language": language,
        "modes": ["voice", "text", "captions", "plain_language",
                  "local_sign_language"],
        "rules": [
            "microphone only after explicit consent and visible indicator",
            "confirm before spending, sending, deleting or moving anything",
            "repeat back uncertain words instead of guessing",
            "local processing preferred; cloud only if owner chooses",
        ],
    }


def installer_plan(platform: str) -> dict:
    platforms = {
        "windows": ["signed installer", "Start menu entry", "uninstall keeps owner data unless asked"],
        "macos": ["signed and notarized app", "Gatekeeper check", "uninstall keeps owner data unless asked"],
        "linux": ["AppImage or distro package", "desktop entry", "uninstall keeps owner data unless asked"],
        "android": ["signed APK/AAB", "permission prompts one by one", "offline core"],
        "ios": ["signed app", "permission prompts one by one", "offline core"],
    }
    key = str(platform or "").strip().lower()
    return {"ok": key in platforms, "escalate": key not in platforms,
            "platform": key, "steps": platforms.get(key, []),
            "rule": "installer never turns dangerous switches on"}


def supervised_pilot_plan(sector: str, responsible_human: str) -> dict:
    problems = []
    if not str(sector or "").strip():
        problems.append("sector required")
    if not str(responsible_human or "").strip():
        problems.append("responsible human required")
    return {
        "ok": not problems, "escalate": bool(problems), "problems": problems,
        "sector": sector, "responsible_human": responsible_human,
        "stages": ["simulate", "shadow mode with no effects",
                   "supervised pilot with safe stop",
                   "review feedback and incidents",
                   "expand only with evidence"],
        "never": ["weapons, war or mass destruction",
                  "direct medical/industrial/vehicle/robot control by core",
                  "patient data in plans", "bought engagement"],
    }


def signed_update_check(current_version: str, offered_version: str,
                        expected_sha256: str, actual_sha256: str) -> dict:
    match = bool(expected_sha256) and expected_sha256 == actual_sha256
    return {
        "ok": match, "escalate": not match,
        "current_version": current_version,
        "offered_version": offered_version,
        "checksum_match": match,
        "rule": "never install an update whose checksum or signature fails",
    }


def bone_conduction_audio_plan(owner: str, consent: bool = False,
                               volume_limit: int = 70) -> dict:
    """Open-ear bone-conduction audio for alerts, guidance and captions."""
    problems = []
    if not str(owner or "").strip():
        problems.append("owner required")
    if consent is not True:
        problems.append("explicit consent required")
    if not isinstance(volume_limit, int) or not 0 <= volume_limit <= 100:
        problems.append("volume limit must be 0-100")
    return {
        "ok": not problems, "escalate": bool(problems), "problems": problems,
        "owner": owner, "volume_limit": volume_limit,
        "uses": ["open-ear alerts while hearing traffic and people",
                 "spoken guidance with captions and text backup",
                 "private prompts in store, hospital, factory and transit",
                 "accessibility for some hearing needs, never a medical claim"],
        "rules": ["owner controls volume and can mute instantly",
                  "never mask alarms, sirens or a person calling for help",
                  "pair with captions, vibration and visual alerts",
                  "stop if pain, dizziness or discomfort; seek professional advice"],
    }


def neural_interface_plan(owner: str, consent: bool = False,
                          professional_supervision: bool = False) -> dict:
    """Brain-computer interface support plan, medical and consent first."""
    problems = []
    if not str(owner or "").strip():
        problems.append("owner required")
    if consent is not True:
        problems.append("explicit informed consent required")
    if professional_supervision is not True:
        problems.append("qualified professional supervision required")
    return {
        "ok": not problems, "escalate": bool(problems), "problems": problems,
        "owner": owner,
        "uses": ["communication choices for people who cannot speak or move",
                 "cursor or switch control through certified medical devices",
                 "rehabilitation exercises planned with professionals",
                 "accessible confirmation for green, low-risk actions only"],
        "rules": ["never claim to read thoughts or intentions",
                  "neural data is highly sensitive: local, minimal, deletable",
                  "calibration, false-positive checks and instant stop",
                  "no spending, sending, deleting or physical movement from a raw signal",
                  "certified medical device and professional stay in command",
                  "withdraw consent at any time without punishment"],
        "never": ["weapons, war or mass destruction",
                  "covert monitoring or employer/school coercion",
                  "diagnosis or treatment decisions by the core"],
    }
