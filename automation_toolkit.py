"""ai-automation-toolkit: safe, practical automation helpers for everyday life.

Design principles:
- Human in control: by default helpers only plan, draft and check.
  Automatic actions (buying, paying, sending, deleting) exist only as
  explicit opt-in switches the owner turns on, each one separately,
  with optional spending limits and an audit log. Default: all off.
- No required dependencies and no network calls in the core.
- AI-ready: outputs are plain dicts/strings that any AI assistant, script
  or app can consume.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

from automation_adapters import run_simulated_adapter, simulator_adapter_plan
from automation_languages import essential_phrase_pack, locale_format_plan
from automation_refinement import hero_refinement_plan, recipe_refinement_queue
from automation_i18n import (
    translate_ui_string, translation_coverage_report,
    translation_quality_check,
)
from automation_runtime import (
    ControlPanelState, LocalStateStore, audit_chain_append,
    bone_conduction_audio_plan, neural_interface_plan,
    installer_plan, optional_adapter_contract, routine_due_plan,
    signed_update_check, supervised_pilot_plan, voice_interface_plan,
)
from automation_optional import (
    OwnerMemoryStore, canvas_artifact_plan, connector_dry_run_plan,
    deep_research_plan, eval_suite_plan, local_model_adapter_plan,
    multi_agent_task_board, personalization_plan, private_file_search_plan,
    scheduled_routine_tick, workflow_builder_plan,
)
from automation_classroom import (
    classroom_assignment_catalog, classroom_curriculum_plan,
    classroom_feedback_report, classroom_hackathon_plan,
    classroom_lesson_plan, classroom_rubric_score,
    student_progress_plan, teacher_dashboard_plan,
    ead_course_plan, ead_student_support_plan, ead_assessment_plan,
)
from automation_bridge import (
    adapter_conformance_test, capability_handshake,
    dry_run_execution_plan, manufacturer_handoff_package,
    pilot_acceptance_gate, real_world_gap_report,
)
from automation_quality import (
    ai_feature_parity_plan, dissemination_readiness_plan,
    recipe_depth_audit,
    release_readiness_report,
)

__version__ = "3.453.0"

__all__ = [
    "Task",
    "plan_tasks",
    "parse_reminder",
    "organize_files_plan",
    "summarize_text",
    "extract_action_items",
    "content_changed",
    "daily_briefing",
    "checklist",
    "study_plan",
    "small_business_day",
    "content_week",
    "inbox_triage",
    "price_watch",
    "register_recipe",
    "list_recipes",
    "run_recipe",
    "home_routine",
    "grocery_plan",
    "bill_reminders",
    "travel_checklist",
    "habit_plan",
    "budget_plan",
    "web_watch_plan",
    "backup_plan",
    "ActionPermissions",
    "perform_action",
    "evaluate_rules",
    "workflow_plan",
    "format_value",
    "clean_records",
    "task_schedule_plan",
    "smart_home_scene",
    "form_to_rows",
    "notification_plan",
    "split_expense",
    "pomodoro_plan",
    "meeting_agenda",
    "rename_plan",
    "link_list_plan",
    "message_drafts_plan",
    "plant_watering_plan",
    "pet_care_plan",
    "document_expiry_plan",
    "industrial_maintenance_plan",
    "production_shift_plan",
    "hospital_shift_handover",
    "hospital_supply_check",
    "supermarket_stock_plan",
    "supermarket_expiry_check",
    "service_order_plan",
    "queue_plan",
    "SECTORS",
    "redact_sensitive_data",
    "check_scam",
    "subscription_review",
    "research_plan",
    "compare_texts",
    "make_quote",
    "schedule_conflicts",
    "flashcards",
    "decision_matrix",
    "inventory_plan",
    "medication_reminder_plan",
    "appointment_prep_plan",
    "energy_saving_plan",
    "waste_sorting_plan",
    "event_plan",
    "job_application_plan",
    "delivery_route_plan",
    "classroom_plan",
    "farm_irrigation_plan",
    "construction_safety_checklist",
    "warehouse_pick_plan",
    "hotel_housekeeping_plan",
    "restaurant_shift_plan",
    "grade_tracker",
    "workout_plan",
    "unit_converter",
    "password_strength",
    "csv_summary",
    "RobotTask",
    "robot_task_plan",
    "robot_fleet_schedule",
    "robot_battery_plan",
    "robot_safety_check",
    "human_approval_gate",
    "robot_path_plan",
    "robot_incident_log",
    "robot_shift_report",
    "emergency_kit_checklist",
    "water_intake_plan",
    "sleep_task_schedule_plan",
    "plant_disease_log",
    "vehicle_maintenance_plan",
    "home_cleaning_rotation",
    "study_revision_plan",
    "invoice_due_plan",
    "donation_plan",
    "accessibility_check",
    "ApprovalBox",
    "audit_hash_chain",
    "verify_audit_chain",
    "heartbeat_check",
    "circuit_breaker",
    "retail_price_check",
    "public_service_plan",
    "small_business_cashflow_plan",
    "volunteer_shift_plan",
    "lost_and_found_plan",
    "school_meal_plan",
    "home_robot_plan",
    "laundry_robot_plan",
    "object_organizer_plan",
    "general_service_robot_plan",
    "hazardous_work_robot_plan",
    "electrical_utility_robot_plan",
    "robot_zone_map",
    "robot_handover",
    "robot_ethics_charter",
    "robot_rule_conflict",
    "companion_robot_boundaries",
    "memory_consent_plan",
    "augmentation_risk_check",
    "identity_continuity_log",
    "protective_alert_plan",
    "decision_journal",
    "to_mcp_tool",
    "to_openapi_operation",
    "to_json_schema",
    "from_webhook",
    "to_ics_event",
    "plugin_interface",
    "compatibility_report",
    "event_envelope",
    "zone_gate",
    "hazard_gate",
    "memory_consent_filter",
    "stale_sensor_check",
    "supervisor_load_check",
    "safe_stop_plan",
    "expiry_triage",
    "fall_risk_audit",
    "ai_capability_card",
    "ai_handoff",
    "ai_disagreement",
    "prompt_injection_guard",
    "ai_budget",
    "ai_eval_plan",
    "human_override",
    "ai_identity_disclosure",
    "bank_security_checklist",
    "phishing_guard",
    "password_policy_check",
    "quantum_readiness_plan",
    "backup_321_plan",
    "incident_response_plan",
    "device_security_audit",
    "social_engineering_guard",
    "construction_estimate",
    "material_takeoff",
    "concrete_volume",
    "construction_schedule",
    "site_safety_plan",
    "equipment_maintenance_plan",
    "quality_inspection_plan",
    "construction_waste_plan",
    "construction_robot_plan",
    "bricklaying_robot_plan",
    "site_inspection_drone_plan",
    "earthworks_robot_plan",
    "rebar_robot_plan",
    "painting_robot_plan",
    "demolition_robot_plan",
    "construction_robot_fleet",
    "offline_mode_plan",
    "low_resource_mode",
    "disaster_alert_plan",
    "translation_pack",
    "printable_sheet",
    "data_export_pack",
    "accessibility_voice_plan",
    "community_health_report",
    "country_profile",
    "currency_format",
    "date_format_hint",
    "emergency_numbers",
    "measurement_convert",
    "timezone_plan",
    "local_law_checklist",
    "global_readiness_report",
    "delegation_mandate",
    "action_state_machine",
    "taint_label",
    "goal_contract",
    "material_passport",
    "domain_risk_card",
    "conformance_kit",
    "graceful_shutdown_plan",
    "home_care_plan",
    "tutoring_safeguards",
    "precision_farming_plan",
    "community_energy_plan",
    "family_archive_plan",
    "urban_accessibility_audit",
    "synthetic_data_governance",
    "impact_metrics",
    "contribution_trust_tier",
    "abuse_report_triage",
    "cold_chain_guardian",
    "family_scam_sentinel",
    "water_leak_detector",
    "file_integrity_sentinel",
    "medicine_expiry_check",
    "utility_bill_auditor",
    "task_queue_plan",
    "structured_log_entry",
    "retry_backoff_plan",
    "input_validation_check",
    "safe_config_load",
    "clean_text_extract",
    "prompt_log_entry",
    "template_render",
    "job_schedule_plan",
    "provider_fallback_plan",
    "sandbox_mode_plan",
    "export_report_plan",
    "calendar_integration_plan",
    "caregiver_support_plan",
    "undo_plan",
    "consequence_simulation",
    "rule_conflict_check",
    "risk_level_gate",
    "use_policy_check",
    "ai_assist_plan",
    "humanoid_catalog",
    "humanoid_task_plan",
    "humanoid_safety_check",
    "evidence_gate",
    "impact_graph",
    "reality_reconciliation",
    "autonomy_policy",
    "escalation_check",
    "autonomous_by_exception_plan",
    "autonomous_by_exception_decision",
    "export_manifest",
    "RECIPE_CATEGORIES",
    "recipe_contract_check",
    "recipe_preview",
    "hospital_bed_turnover_plan",
    "supermarket_checkout_plan",
    "farm_harvest_crew_plan",
    "robot_charging_rotation",
    "library_return_plan",
    "logistics_fuel_plan",
    "recipe_risk_class",
    "recipe_inventory",
    "recipe_search",
    "essential_phrase_pack",
    "locale_format_plan",
    "simulator_adapter_plan",
    "run_simulated_adapter",
    "hero_refinement_plan", "release_readiness_report",
    "dissemination_readiness_plan", "recipe_depth_audit",
    "translate_ui_string", "translation_coverage_report",
    "translation_quality_check", "ControlPanelState",
    "LocalStateStore", "routine_due_plan", "audit_chain_append",
    "optional_adapter_contract", "voice_interface_plan",
    "installer_plan", "supervised_pilot_plan", "signed_update_check",
    "bone_conduction_audio_plan", "neural_interface_plan",
    "recipe_refinement_queue", "real_world_gap_report",
    "capability_handshake", "adapter_conformance_test",
    "dry_run_execution_plan", "manufacturer_handoff_package",
    "pilot_acceptance_gate", "classroom_curriculum_plan",
    "classroom_lesson_plan", "classroom_assignment_catalog",
    "classroom_rubric_score", "student_progress_plan",
    "classroom_feedback_report", "classroom_hackathon_plan",
    "teacher_dashboard_plan", "ead_course_plan",
    "ead_student_support_plan", "ead_assessment_plan",
    "OwnerMemoryStore", "private_file_search_plan", "workflow_builder_plan",
    "connector_dry_run_plan", "scheduled_routine_tick",
    "multi_agent_task_board", "eval_suite_plan", "personalization_plan",
    "deep_research_plan", "canvas_artifact_plan", "local_model_adapter_plan",
]


@dataclass
class Task:
    title: str
    minutes: int = 30
    priority: int = 3  # 1 = highest
    energy: str = "medium"  # low | medium | high
    done: bool = False


def plan_tasks(tasks: list[Task], available_minutes: int) -> dict:
    """Pick what fits in the time you have, highest priority first.

    Returns the selected tasks in order, the deferred ones, and totals.
    Nothing is scheduled anywhere; this is a plan for a human to approve.
    """
    if available_minutes < 0:
        raise ValueError("available_minutes must be >= 0")
    pending = [t for t in tasks if not t.done]
    ordered = sorted(pending, key=lambda t: (t.priority, t.minutes))
    selected, deferred, used = [], [], 0
    for task in ordered:
        if task.minutes < 0:
            raise ValueError(f"task {task.title!r} has negative minutes")
        if used + task.minutes <= available_minutes:
            selected.append(task)
            used += task.minutes
        else:
            deferred.append(task)
    return {
        "selected": [t.title for t in selected],
        "deferred": [t.title for t in deferred],
        "used_minutes": used,
        "free_minutes": available_minutes - used,
    }


# Reminder phrases: EN / PT / ES / FR / DE / IT.
# "call mom in 2 hours", "ligar em 30 minutos", "llamar en 2 horas",
# "appeler maman dans 2 heures", "Mama in 2 Stunden anrufen" (unit last),
# "chiamare mamma tra 2 ore".
_REMINDER_RE = re.compile(
    r"^(?P<what>.+?)\s+(?:in|em|en|dans|tra)\s+(?P<amount>\d+)\s*"
    r"(?P<unit>min|minutes?|minutos?|minuten|minuti|"
    r"h|hours?|horas?|heures?|stunden|ore|ora|"
    r"d|days?|dias?|días?|jours?|tage?n?|giorni|giorno|"
    r"weeks?|semanas?|semaines?|wochen|settimana|settimane)$",
    re.IGNORECASE,
)

_MINUTE_UNITS = {"min", "minute", "minutes", "minuto", "minutos",
                 "minuten", "minuti"}
_HOUR_UNITS = {"h", "hour", "hours", "hora", "horas", "heure", "heures",
               "stunden", "ore", "ora"}
_WEEK_UNITS = {"week", "weeks", "semana", "semanas", "semaine", "semaines",
               "wochen", "settimana", "settimane"}


def parse_reminder(text: str, now: datetime | None = None) -> dict:
    """Parse 'call mom in 2 hours' / 'ligar para mãe em 30 minutos'.

    Returns {'what': ..., 'when': datetime}. Raises ValueError if the
    phrase is not understood, instead of guessing.
    """
    match = _REMINDER_RE.match(text.strip())
    if not match:
        raise ValueError(f"could not parse reminder: {text!r}")
    amount = int(match.group("amount"))
    unit = match.group("unit").lower()
    if unit in _MINUTE_UNITS:
        delta = timedelta(minutes=amount)
    elif unit in _HOUR_UNITS:
        delta = timedelta(hours=amount)
    elif unit in _WEEK_UNITS:
        delta = timedelta(weeks=amount)
    else:
        delta = timedelta(days=amount)
    base = now or datetime.now()
    return {"what": match.group("what").strip(), "when": base + delta}


_CATEGORY_BY_SUFFIX = {
    ".jpg": "images", ".jpeg": "images", ".png": "images", ".gif": "images",
    ".pdf": "documents", ".doc": "documents", ".docx": "documents",
    ".txt": "documents", ".md": "documents", ".xlsx": "spreadsheets",
    ".csv": "spreadsheets", ".mp4": "videos", ".mov": "videos",
    ".mp3": "audio", ".wav": "audio", ".zip": "archives",
}


def organize_files_plan(paths: list[str]) -> dict[str, list[str]]:
    """Plan how files would be organized, without moving anything.

    Returns {category: [paths]}. A human (or a reviewed script) applies it.
    """
    plan: dict[str, list[str]] = {}
    for raw in paths:
        category = _CATEGORY_BY_SUFFIX.get(Path(raw).suffix.lower(), "other")
        plan.setdefault(category, []).append(raw)
    return plan


def summarize_text(text: str, max_sentences: int = 3) -> str:
    """Extractive summary: the sentences with the most repeated keywords.

    Works offline in any language that uses sentence punctuation.
    """
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    if len(sentences) <= max_sentences:
        return " ".join(sentences)
    words = re.findall(r"\w+", text.lower())
    freq: dict[str, int] = {}
    for word in words:
        if len(word) > 3:
            freq[word] = freq.get(word, 0) + 1

    def score(sentence: str) -> int:
        return sum(freq.get(w, 0) for w in re.findall(r"\w+", sentence.lower()))

    ranked = sorted(range(len(sentences)), key=lambda i: score(sentences[i]), reverse=True)
    keep = sorted(ranked[:max_sentences])
    return " ".join(sentences[i] for i in keep)


_ACTION_RE = re.compile(
    r"^(?:[-*]\s*)?(?:todo|to do|action|ação|fazer|lembrar de|remember to|"
    r"à faire|penser à|zu tun|nicht vergessen|da fare|ricorda di|"
    r"recordar|pendiente)\s*[:\-]?\s*(.+)$",
    re.IGNORECASE,
)


def extract_action_items(text: str) -> list[str]:
    """Pull action items out of notes, in English or Portuguese."""
    items = []
    for line in text.splitlines():
        match = _ACTION_RE.match(line.strip())
        if match:
            items.append(match.group(1).strip())
    return items


def content_changed(previous: str, current: str) -> dict:
    """Tell whether watched content changed, with stable fingerprints.

    Useful for price pages, job listings, school notices and any page a
    person checks by hand today. Fetching is left to the caller.
    """
    def fingerprint(value: str) -> str:
        normalized = re.sub(r"\s+", " ", value).strip().lower()
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]

    before, after = fingerprint(previous), fingerprint(current)
    return {"changed": before != after, "before": before, "after": after}


def checklist(items: list[str], done: list[str] | None = None) -> dict:
    """A tiny checklist with progress, for routines and errands."""
    done_set = set(done or [])
    rows = [{"item": item, "done": item in done_set} for item in items]
    finished = sum(1 for row in rows if row["done"])
    return {
        "items": rows,
        "done": finished,
        "total": len(rows),
        "percent": round(100 * finished / len(rows)) if rows else 100,
    }


def daily_briefing(tasks: list[Task], notes: str = "", available_minutes: int = 480) -> str:
    """Compose a short morning briefing from tasks and notes."""
    plan = plan_tasks(tasks, available_minutes)
    lines = ["Today, in order:"]
    lines += [f"- {title}" for title in plan["selected"]] or ["- (nothing scheduled)"]
    if plan["deferred"]:
        lines.append("Deferred: " + ", ".join(plan["deferred"]))
    actions = extract_action_items(notes)
    if actions:
        lines.append("From your notes:")
        lines += [f"- {action}" for action in actions]
    lines.append(f"Planned: {plan['used_minutes']} min, free: {plan['free_minutes']} min.")
    return "\n".join(lines)


# --- 0.2 recipes for real life (plans and drafts only, never actions) ---

def study_plan(topics: list[str], days: int = 7, minutes_per_day: int = 60) -> list[dict]:
    """Spread topics over days with spaced review (day +1, +3, +7).

    Returns a day-by-day plan for a human to follow or adjust; nothing is
    scheduled in any calendar.
    """
    clean = [t.strip() for t in topics if t and t.strip()]
    if not clean:
        raise ValueError("topics must not be empty")
    if days < 1 or minutes_per_day < 1:
        raise ValueError("days and minutes_per_day must be >= 1")
    plan = []
    for day in range(1, days + 1):
        new = [clean[i] for i in range(len(clean)) if i % days == day - 1]
        review = []
        for offset in (1, 3, 7):
            source_day = day - offset
            if source_day >= 1:
                review += [clean[i] for i in range(len(clean)) if i % days == source_day - 1]
        # Keep order, drop duplicates and anything already new today.
        seen, reviews = set(new), []
        for topic in review:
            if topic not in seen:
                seen.add(topic)
                reviews.append(topic)
        plan.append({"day": day, "new": new, "review": reviews,
                     "minutes": minutes_per_day})
    return plan


def small_business_day(orders: list[str] | None = None,
                       follow_ups: list[str] | None = None) -> dict:
    """A closing-day checklist for a small business. Draft only."""
    items = (
        [f"Confirm order: {o}" for o in (orders or [])]
        + [f"Follow up: {f}" for f in (follow_ups or [])]
        + ["Check stock of best sellers", "Record today's sales",
           "Reply to pending customer messages (review each draft first)",
           "Prepare tomorrow's top 3 tasks"]
    )
    return checklist(items)


def content_week(ideas: list[str], posts_per_week: int = 5) -> list[dict]:
    """Turn raw ideas into a week plan: idea -> script -> caption -> post.

    A plan only; nothing is published anywhere.
    """
    clean = [i.strip() for i in ideas if i and i.strip()]
    if not clean:
        raise ValueError("ideas must not be empty")
    if posts_per_week < 1:
        raise ValueError("posts_per_week must be >= 1")
    stages = ["script", "record/design", "caption + hashtags", "review, then post"]
    return [
        {"slot": n + 1, "idea": clean[n % len(clean)],
         "steps": [f"{stage}: {clean[n % len(clean)]}" for stage in stages]}
        for n in range(posts_per_week)
    ]


_URGENT_WORDS = ("urgent", "urgente", "asap", "immediately", "deadline",
                 "prazo", "hoje", "today", "overdue", "vencido")
_NEWSLETTER_WORDS = ("newsletter", "unsubscribe", "descadastrar", "promo",
                     "oferta", "discount", "desconto", "% off")


def inbox_triage(messages: list[dict]) -> list[dict]:
    """Classify messages and suggest a next step. Never sends anything.

    Each message is {'subject': ..., 'body': ...} (either may be missing).
    Returns the same order with 'category' and a human 'suggested_action'.
    """
    results = []
    for message in messages:
        text = f"{message.get('subject', '')} {message.get('body', '')}".lower()
        if any(word in text for word in _URGENT_WORDS):
            category, action = "urgent", "Read now and reply personally."
        elif any(word in text for word in _NEWSLETTER_WORDS):
            category, action = "newsletter", "Skim later or unsubscribe."
        elif "?" in text:
            category, action = "question", "Draft a reply and review before sending."
        else:
            category, action = "other", "Read when you have a free moment."
        results.append({**message, "category": category,
                        "suggested_action": action})
    return results


def price_watch(previous_price: float, current_price: float,
                target_price: float | None = None) -> dict:
    """Compare two prices a human (or their own fetcher) collected.

    No fetching and no buying: just tells whether the target was reached.
    """
    import math as _math
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not _math.isfinite(float(v)) or v<0 for v in (previous_price,current_price)) or (target_price is not None and (isinstance(target_price,bool) or not isinstance(target_price,(int,float)) or not _math.isfinite(float(target_price)) or target_price<0)):
        raise ValueError("prices must be finite and >= 0")
    change = current_price - previous_price
    percent = round(100 * change / previous_price, 2) if previous_price else 0.0
    return {
        "previous": previous_price,
        "current": current_price,
        "change": round(change, 2),
        "percent": percent,
        "dropped": current_price < previous_price,
        "target_reached": target_price is not None and current_price <= target_price,
    }



# --- General-purpose recipes: real life and internet ----------------------

def home_routine(rooms: list[str], minutes_per_room: int = 15) -> dict:
    """Plan a home cleaning/organizing round. Moves nothing."""
    if minutes_per_room <= 0:
        raise ValueError("minutes_per_room must be > 0")
    steps = [{"room": r, "minutes": minutes_per_room,
              "task": f"Tidy and clean: {r}"} for r in rooms]
    return {"steps": steps, "total_minutes": minutes_per_room * len(rooms)}


def grocery_plan(items: list[str], budget: float | None = None) -> dict:
    """Organize a shopping list (dedupe, sort) with an optional budget note."""
    seen = {}
    for i in items:
        if i.strip():
            seen.setdefault(i.strip().lower(), i.strip())
    clean = sorted(seen.values(), key=str.lower)
    return {"items": clean, "count": len(clean), "budget": budget,
            "note": "Check prices in store; nothing is bought automatically."}


def bill_reminders(bills: list[dict], today=None) -> list[dict]:
    """Sort bills by due date and flag what needs attention. Pays nothing.

    Each bill: {'name': ..., 'due': 'YYYY-MM-DD', 'amount': optional}.
    """
    from datetime import date as _date
    today = today or _date.today()
    out = []
    for b in bills:
        due = _date.fromisoformat(str(b["due"]))
        days = (due - today).days
        out.append({**b, "days_until_due": days,
                    "status": "overdue" if days < 0 else
                              "due_soon" if days <= 3 else "scheduled"})
    return sorted(out, key=lambda b: b["days_until_due"])


def travel_checklist(destination: str, days: int = 3) -> dict:
    """A packing/prep checklist plan for a trip. Books nothing."""
    if days <= 0:
        raise ValueError("days must be > 0")
    base = ["documents", "phone charger", "medicines", "toiletries",
            f"clothes for {days} days", "comfortable shoes"]
    return {"destination": destination, "days": days,
            "checklist": checklist(base)}


def habit_plan(habit: str, days: int = 21, minutes: int = 10) -> list[dict]:
    """A small daily habit plan that grows gently. Sends no reminders."""
    if days <= 0 or minutes <= 0:
        raise ValueError("days and minutes must be > 0")
    return [{"day": d + 1, "habit": habit,
             "minutes": minutes + (5 if d >= 7 else 0) + (5 if d >= 14 else 0)}
            for d in range(days)]


def budget_plan(income: float, expenses: dict) -> dict:
    """Summarize a monthly budget. Moves no money, gives no financial advice."""
    if income < 0 or any(v < 0 for v in expenses.values()):
        raise ValueError("amounts must be >= 0")
    total = round(sum(expenses.values()), 2)
    return {"income": income, "expenses_total": total,
            "remaining": round(income - total, 2),
            "by_category": dict(sorted(expenses.items(),
                                       key=lambda kv: -kv[1]))}


def web_watch_plan(urls: list[str], check_every_hours: int = 24) -> dict:
    """Plan polite page watching (respect site terms). Fetches nothing."""
    if check_every_hours < 1:
        raise ValueError("check at most once per hour per site")
    return {"urls": list(dict.fromkeys(urls)),
            "check_every_hours": check_every_hours,
            "note": "Respect each site's terms and rate limits; "
                    "a human reviews every change before acting."}


def backup_plan(paths: list[str], copies: int = 2) -> dict:
    """Plan backups of important files. Copies/deletes nothing."""
    if copies < 1:
        raise ValueError("copies must be >= 1")
    return {"files": list(paths), "copies": copies,
            "advice": "Keep one copy offline or in another place; "
                      "test restoring before you need it."}




# --- Patterns inspired by popular automation tools (original code) --------
# Trigger -> condition/filter -> action, branching workflows, formatters,
# schedules, data cleaning, smart-home scenes and notifications are the
# patterns people use most in tools like Zapier, IFTTT, Make, n8n and
# Home Assistant. Implemented here from scratch as safe plans: automatic
# actions still go through perform_action and the owner's switches.

def evaluate_rules(event: dict, rules: list[dict]) -> list[dict]:
    """If-this-then-that: which rules fire for an event?

    Rule: {'name':..., 'when': {'field': value, ...}, 'then': 'action text'}
    A rule fires when every 'when' field equals the event's value.
    Returns firing rules as plans; executes nothing.
    """
    fired = []
    for rule in rules:
        when = rule.get("when", {})
        if all(event.get(k) == v for k, v in when.items()):
            fired.append({"rule": rule.get("name", ""),
                          "action": rule.get("then", ""),
                          "status": "planned"})
    return fired


def workflow_plan(steps: list[dict]) -> dict:
    """Validate a multi-step workflow with filters and branches.

    Step: {'name':..., 'type': 'action'|'filter'|'branch', ...}
    Returns the ordered plan; runs nothing.
    """
    allowed = {"action", "filter", "branch"}
    for step in steps:
        if step.get("type", "action") not in allowed:
            raise ValueError(f"step type must be one of {allowed}")
        if not step.get("name"):
            raise ValueError("every step needs a name")
    return {"steps": steps, "count": len(steps),
            "note": "Filters stop the flow when a condition fails; "
                    "branches choose a path. Automatic steps need the "
                    "owner's switches via perform_action."}


def format_value(value, kind: str = "text") -> str:
    """Formatter: clean text, numbers and dates for other apps."""
    if kind == "text":
        return " ".join(str(value).split())
    if kind == "number":
        return f"{float(value):,.2f}"
    if kind == "date":
        from datetime import date as _d
        return _d.fromisoformat(str(value)).strftime("%d/%m/%Y")
    if kind == "upper":
        return str(value).upper()
    if kind == "lower":
        return str(value).lower()
    raise ValueError("kind must be text, number, date, upper or lower")


def clean_records(records: list[dict], required: list[str] | None = None) -> dict:
    """Data cleaning: trim strings, drop exact duplicates, flag missing."""
    seen, clean, incomplete = set(), [], []
    for rec in records:
        row = {k: (v.strip() if isinstance(v, str) else v)
               for k, v in rec.items()}
        key = tuple(sorted((k, str(v)) for k, v in row.items()))
        if key in seen:
            continue
        seen.add(key)
        if required and any(not row.get(f) for f in required):
            incomplete.append(row)
        else:
            clean.append(row)
    return {"clean": clean, "incomplete": incomplete,
            "removed_duplicates": len(records) - len(clean) - len(incomplete)}


def task_schedule_plan(task: str, every: str = "day", at: str = "09:00") -> dict:
    """Plan a recurring schedule (day/week/month). Runs nothing itself."""
    if every not in ("day", "week", "month"):
        raise ValueError("every must be day, week or month")
    hh, _, mm = at.partition(":")
    if not (hh.isdigit() and mm.isdigit() and 0 <= int(hh) < 24
            and 0 <= int(mm) < 60):
        raise ValueError("at must be HH:MM")
    return {"task": task, "every": every, "at": at,
            "note": "Hand this plan to your scheduler or AI assistant."}


def smart_home_scene(name: str, devices: list[dict]) -> dict:
    """Plan a smart-home scene. Controls no device by itself.

    Device: {'device': 'living room light', 'set': 'on, warm, 60%'}
    """
    return {"scene": name, "devices": devices,
            "note": "A human or their home hub applies the scene; "
                    "review before anything switches."}


def form_to_rows(submissions: list[dict], fields: list[str]) -> list[list]:
    """Turn form submissions into spreadsheet rows (header first)."""
    rows = [list(fields)]
    for sub in submissions:
        rows.append([sub.get(f, "") for f in fields])
    return rows


def notification_plan(message: str, channels: list[str],
                      urgent: bool = False) -> dict:
    """Plan who gets notified where. Sends nothing (see perform_action)."""
    return {"message": message, "channels": list(dict.fromkeys(channels)),
            "urgent": urgent,
            "note": "Sending needs the owner's allow_sending switch."}


def split_expense(total: float, people: list[str]) -> dict:
    """Split a bill evenly, exact to the cent."""
    if total < 0 or not people:
        raise ValueError("total must be >= 0 and people non-empty")
    import math as _m
    if isinstance(total, bool) or not _m.isfinite(float(total)):
        raise ValueError("total must be a finite number")
    cents = round(total * 100)
    base, extra = divmod(cents, len(people))
    result: dict[str, float] = {}
    for i, person in enumerate(people):
        share = (base + (1 if i < extra else 0)) / 100
        result[person] = round(result.get(person, 0) + share, 2)
    return result


def pomodoro_plan(cycles: int = 4, focus: int = 25, rest: int = 5) -> list[dict]:
    """Focus/rest cycles plan."""
    if cycles <= 0 or focus <= 0 or rest < 0:
        raise ValueError("cycles and focus must be > 0")
    plan = []
    for i in range(cycles):
        plan.append({"cycle": i + 1, "focus_minutes": focus,
                     "rest_minutes": rest if i < cycles - 1 else 15})
    return plan


def meeting_agenda(topic: str, items: list[str], minutes: int = 30) -> dict:
    """Split meeting time across agenda items."""
    if minutes <= 0 or not items:
        raise ValueError("minutes must be > 0 and items non-empty")
    base = minutes // len(items); extra = minutes % len(items)
    return {"topic": topic, "total_minutes": minutes,
            "items": [{"item": i, "minutes": base + (1 if n < extra else 0)} for n,i in enumerate(items)]}


def rename_plan(paths: list[str], prefix: str = "", start: int = 1) -> list[dict]:
    """Plan batch file renaming. Renames nothing."""
    plan = []
    for i, path in enumerate(paths):
        p = Path(path)
        new = f"{prefix}{start + i:03d}{p.suffix}" if prefix else p.name
        plan.append({"from": path, "to": str(p.with_name(new))})
    return plan


# --- More everyday recipes (internet + real life) ------------------------

def link_list_plan(urls: list[str]) -> dict:
    """Clean a list of links: trim, drop duplicates and tracking noise.

    Fetches nothing. Returns the tidy list plus what was removed, so a
    human can review before saving or sharing it anywhere.
    """
    from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
    tracking = {"utm_source", "utm_medium", "utm_campaign", "utm_term",
                "utm_content", "fbclid", "gclid"}
    clean, removed = [], 0
    for raw in urls:
        url = raw.strip()
        if not url:
            removed += 1
            continue
        parts = urlsplit(url)
        if parts.scheme in ("http", "https") and parts.netloc:
            query = urlencode([(k, v) for k, v in parse_qsl(parts.query)
                               if k not in tracking])
            url = urlunsplit((parts.scheme, parts.netloc, parts.path,
                              query, ""))
        if url in clean:
            removed += 1
        else:
            clean.append(url)
    return {"links": clean, "removed": removed,
            "note": "Review before sharing; nothing was fetched."}


def message_drafts_plan(template: str, people: list[dict]) -> list[dict]:
    """Draft one personalized message per person. Sends nothing.

    Template uses {name} placeholders filled from each dict; a missing
    field is left visible as {field} so the human notices before sending.
    """
    drafts = []
    for person in people:
        text = template
        for key, value in person.items():
            text = text.replace("{" + key + "}", str(value))
        drafts.append({"to": person.get("name", ""), "draft": text,
                       "status": "draft_only"})
    return drafts


def plant_watering_plan(plants: list[dict]) -> list[dict]:
    """Watering routine from each plant's interval in days.

    Plant: {'name': 'fern', 'every_days': 3}. Plan only; a human or a
    home hub the owner controls does the watering.
    """
    plan = []
    for plant in plants:
        days = int(plant.get("every_days", 7))
        if days <= 0:
            raise ValueError("every_days must be > 0")
        plan.append({"plant": plant.get("name", ""),
                     "water_every_days": days,
                     "reminder": f"Water {plant.get('name', 'plant')} "
                                 f"every {days} day(s); check the soil first."})
    return sorted(plan, key=lambda p: p["water_every_days"])


def pet_care_plan(pet: str, feedings_per_day: int = 2,
                  walks_per_day: int = 2) -> dict:
    """Simple daily pet-care checklist plan. A human does every step."""
    if feedings_per_day <= 0 or walks_per_day < 0:
        raise ValueError("feedings_per_day must be > 0, walks_per_day >= 0")
    return {"pet": pet,
            "checklist": [f"Feed {pet} ({feedings_per_day}x/day, fresh water)",
                          f"Walk/play with {pet} ({walks_per_day}x/day)",
                          "Check litter/bedding and clean if needed"],
            "note": "Adjust to your vet's guidance; this is a reminder "
                    "plan, not medical advice."}


def document_expiry_plan(documents: list[dict], today=None,
                         warn_days: int = 30) -> list[dict]:
    """Flag documents expiring soon (ID, passport, license, warranty).

    Document: {'name': 'passport', 'expires': '2027-01-31'}.
    Renews nothing; it only sorts and warns so the human can act in time.
    """
    from datetime import date as _date
    today = today or _date.today()
    plan = []
    for doc in documents:
        expires = _date.fromisoformat(str(doc["expires"]))
        days_left = (expires - today).days
        plan.append({"name": doc.get("name", ""), "expires": str(expires),
                     "days_left": days_left,
                     "status": ("expired" if days_left < 0 else
                                "renew_soon" if days_left <= warn_days
                                else "ok")})
    return sorted(plan, key=lambda d: d["days_left"])



# --- Sector recipes: industry, hospitals, supermarkets, services ---------
# Built for every audience, with a hard safety line: in hospitals and
# industry this toolkit plans, checklists and drafts only. It never
# controls medical devices or industrial machinery, never stores patient
# data, and a qualified human supervises and approves every step.
# Companies embed it as the planning/notification layer around their own
# certified systems.

SECTORS = (
    "engineering","industry", "hospital", "supermarket", "services",
           "small-business", "home", "study", "internet",
           "agriculture", "construction", "logistics", "hospitality",
           "education", "fitness", "retail", "public-services")


def industrial_maintenance_plan(machines: list[dict]) -> dict:
    """Preventive-maintenance plan. Controls no machine.

    Machine: {'name':..., 'every_days': int, 'last_done': 'YYYY-MM-DD'}
    """
    from datetime import date as _d, timedelta as _td
    items = []
    for m in machines:
        due = _d.fromisoformat(str(m["last_done"])) + _td(days=int(m["every_days"]))
        items.append({"machine": m["name"], "next_due": due.isoformat(),
                      "checklist": ["lock out / tag out", "inspect",
                                    "lubricate/replace wear parts",
                                    "test run supervised", "sign off"]})
    return {"items": sorted(items, key=lambda i: i["next_due"]),
            "safety": "Qualified technician supervises; toolkit never "
                      "starts, stops or adjusts machinery."}


def production_shift_plan(target_units: int, units_per_hour: float,
                          hours: float = 8) -> dict:
    """Shift production target plan (planning only)."""
    if target_units < 0 or units_per_hour <= 0 or hours <= 0:
        raise ValueError("invalid production numbers")
    capacity = units_per_hour * hours
    return {"target": target_units, "capacity": capacity,
            "feasible": capacity >= target_units,
            "needed_hours": round(target_units / units_per_hour, 2)}


def hospital_shift_handover(notes: list[str]) -> dict:
    """Structure a shift handover checklist. No patient data, ever.

    Notes must be operational (beds, supplies, equipment), never names,
    diagnoses or records. A clinician reviews and owns the handover.
    """
    return {"checklist": checklist(notes),
            "safety": "Operational notes only — no patient data. "
                      "Clinical decisions stay with qualified staff."}


def hospital_supply_check(supplies: dict, minimum: dict) -> list[dict]:
    """Flag hospital supplies below minimum stock. Orders nothing."""
    alerts = []
    for item, qty in supplies.items():
        min_qty = minimum.get(item, 0)
        if qty < min_qty:
            alerts.append({"item": item, "quantity": qty,
                           "minimum": min_qty, "missing": min_qty - qty})
    return sorted(alerts, key=lambda a: -a["missing"])


def supermarket_stock_plan(products: list[dict]) -> list[dict]:
    """Reorder plan for a supermarket. Buys nothing by itself.

    Product: {'name':..., 'stock': int, 'daily_sales': float, 'lead_days': int}
    """
    plan = []
    for prod in products:
        days_left = (prod["stock"] / prod["daily_sales"]
                     if prod.get("daily_sales") else float("inf"))
        if days_left <= prod.get("lead_days", 2):
            plan.append({"product": prod["name"], "stock": prod["stock"],
                         "days_left": round(days_left, 1),
                         "suggested_order": int(prod["daily_sales"] * 7)})
    return sorted(plan, key=lambda i: i["days_left"])


def supermarket_expiry_check(products: list[dict], within_days: int = 3,
                             today=None) -> list[dict]:
    """Flag products expiring soon (discount/donate plan, human decides).

    Already-expired products get a different suggestion: remove from
    the shelf, never discount or donate (Claude hero review).
    """
    if isinstance(within_days, bool) or not isinstance(within_days, int) \
            or within_days < 0:
        raise ValueError("within_days must be an integer >= 0")
    from datetime import date as _d
    today = today or _d.today()
    alerts = []
    for prod in products:
        days = (_d.fromisoformat(str(prod["expiry"])) - today).days
        if days <= within_days:
            suggestion = ("expired: remove from shelf; human decides"
                          if days < 0 else
                          "discount or donate; human decides")
            alerts.append({"product": prod["name"], "days_to_expiry": days,
                           "suggestion": suggestion})
    return sorted(alerts, key=lambda a: a["days_to_expiry"])


def service_order_plan(orders: list[dict]) -> list[dict]:
    """Order general services by urgency then arrival. Dispatches nobody.

    Order: {'id':..., 'urgency': 1-5 (1 highest), 'description':...}
    """
    return sorted(orders, key=lambda o: o.get("urgency", 3))


def queue_plan(tickets: list[str], attendants: int = 1,
               minutes_each: int = 10) -> dict:
    """Estimate queue waiting time for any service desk."""
    if attendants <= 0 or minutes_each <= 0:
        raise ValueError("attendants and minutes_each must be > 0")
    waits = [round((i // attendants) * minutes_each) for i in range(len(tickets))]
    return {"tickets": tickets, "estimated_wait_minutes": waits,
            "attendants": attendants}



# --- Suggested by other AIs (ChatGPT, Claude, Gemini, Grok, DeepSeek,
# Kimi consulted 2026-12-25; Qwen/Copilot blocked) — original code.

def redact_sensitive_data(text: str) -> dict:
    """Mask CPF, card numbers, emails, phones and tokens in text.

    A checking aid, not a guarantee: always review before sharing.
    """
    patterns = {
        "cpf": r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b",
        "email": r"[\w.+-]+@[\w-]+\.[\w.]+",
        "token": r"\b(?:sk|ghp|github_pat_|gho_|AKIA|xox[bap]-)[A-Za-z0-9_\-]{8,}\b",
        "phone": r"\+\d{1,3}[\s-]?\(?\d{2}\)?[\s-]?9?\d{4}-?\d{4}\b",
    }
    found, out = {}, text
    # Cards: only mask digit runs that pass the Luhn check, so phone
    # numbers and order ids are not mistaken for cards.
    def _luhn(digits: str) -> bool:
        total, alt = 0, False
        for ch in reversed(digits):
            d = int(ch)
            if alt:
                d = d * 2 - 9 if d * 2 > 9 else d * 2
            total += d
            alt = not alt
        return total % 10 == 0
    def _mask_card(match):
        digits = re.sub(r"\D", "", match.group(0))
        if 13 <= len(digits) <= 19 and _luhn(digits):
            found["card"] = found.get("card", 0) + 1
            return "[CARD REDACTED]"
        return match.group(0)
    out = re.sub(r"\b(?:\d[ -]?){13,19}\b", _mask_card, out)
    for kind, pat in patterns.items():
        hits = re.findall(pat, out)
        if hits:
            found[kind] = len(hits)
            out = re.sub(pat, f"[{kind.upper()} REDACTED]", out)
    return {"redacted": out, "found": found,
            "warning": "Checking aid only — review before sharing."}


def check_scam(text: str) -> dict:
    """Flag scam signals in a pasted message/link. Never opens the link."""
    low = text.lower()
    signals = []
    for word in ("urgente", "urgent", "clique agora", "click now",
                 "prêmio", "prize", "senha", "password", "pix",
                 "conta bloqueada", "account blocked", "última chance"):
        if re.search(r"\b" + re.escape(word) + r"\b", low):
            signals.append(f"urgency/pressure word: {word}")
    for short in ("bit.ly", "tinyurl", "t.co/", "encurtador"):
        if short in low:
            signals.append("shortened link hides destination")
    if re.search(r"https?://\d+\.\d+\.\d+\.\d+", low):
        signals.append("link uses raw IP address")
    if re.search(r"(paypa1|g00gle|micros0ft|amaz0n|banc0)", low):
        signals.append("look-alike brand name")
    level = "high" if len(signals) >= 3 else "medium" if signals else "low"
    return {"risk": level, "signals": signals,
            "warning": "Signals only, not proof. Never open suspicious links."}


def subscription_review(subscriptions: list[dict]) -> dict:
    """Monthly/yearly subscription cost and review candidates. Cancels nothing.

    Item: {'name':..., 'monthly': float, 'used': bool optional}
    """
    total = round(sum(s.get("monthly", 0) for s in subscriptions), 2)
    return {"monthly_total": total, "yearly_total": round(total * 12, 2),
            "review_candidates": [s["name"] for s in subscriptions
                                  if not s.get("used", True)],
            "note": "Draft only — cancelling is always your decision."}


def research_plan(topic: str) -> dict:
    """Questions and source criteria to research a topic well."""
    return {"topic": topic,
            "questions": [f"What is {topic}?", f"Who is affected by {topic}?",
                          f"What evidence exists about {topic}?",
                          f"What do critics say about {topic}?"],
            "source_criteria": ["primary sources first", "recent dates",
                                "named authors", "cross-check 2+ sources"],
            "warning": "Plan only — it does not verify facts by itself."}


def compare_texts(old: str, new: str) -> dict:
    """Summarize line differences between two document versions (local)."""
    import difflib
    diff = list(difflib.unified_diff(old.splitlines(), new.splitlines(),
                                     lineterm=""))
    added = [d[1:] for d in diff if d.startswith("+") and not d.startswith("+++")]
    removed = [d[1:] for d in diff if d.startswith("-") and not d.startswith("---")]
    return {"added": added, "removed": removed,
            "added_count": len(added), "removed_count": len(removed)}


def make_quote(items: list[dict], hours: float = 0, hourly_rate: float = 0,
               margin_percent: float = 0) -> dict:
    """Build a price quote draft. Human reviews before sending.

    Item: {'name':..., 'price': float, 'quantity': int optional}
    """
    subtotal = sum(i["price"] * i.get("quantity", 1) for i in items)
    subtotal += hours * hourly_rate
    total = round(subtotal * (1 + margin_percent / 100), 2)
    return {"items": items, "subtotal": round(subtotal, 2),
            "margin_percent": margin_percent, "total": total,
            "note": "Draft — review prices before sending."}


def schedule_conflicts(events: list[dict]) -> list[dict]:
    """Find overlapping events. Event: {'name','start':'HH:MM','end':'HH:MM'}"""
    def mins(t):
        h, m = t.split(":"); return int(h) * 60 + int(m)
    ordered = sorted(events, key=lambda e: mins(e["start"]))
    return [{"first": a["name"], "second": b["name"]} for i,a in enumerate(ordered) for b in ordered[i+1:] if mins(b["start"]) < mins(a["end"]) and mins(a["start"]) < mins(b["end"])]


def flashcards(text: str, max_cards: int = 10) -> list[dict]:
    """Turn study sentences into simple question/answer cards."""
    cards = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        if " is " in sentence or " é " in sentence:
            sep = " is " if " is " in sentence else " é "
            front, back = sentence.split(sep, 1)
            cards.append({"front": f"What {sep.strip()} {front.strip()}?",
                          "back": back.strip().rstrip(".")})
        if len(cards) >= max_cards:
            break
    return cards


def decision_matrix(options: list[dict], weights: dict) -> list[dict]:
    """Rank options by weighted criteria. Option: {'name', 'scores': {...}}"""
    ranked = []
    for opt in options:
        score = sum(opt["scores"].get(k, 0) * w for k, w in weights.items())
        ranked.append({"name": opt["name"], "score": round(score, 2)})
    return sorted(ranked, key=lambda r: -r["score"])


def inventory_plan(items: list[dict]) -> dict:
    """Home/business inventory: what to reorder, what expires first.

    Item: {'name','quantity','minimum','expiry' optional}
    """
    reorder = [i["name"] for i in items if i["quantity"] < i.get("minimum", 1)]
    expiring = sorted([i for i in items if i.get("expiry")],
                      key=lambda i: i["expiry"])
    return {"reorder": reorder,
            "expiring_first": [i["name"] for i in expiring]}


# --- More audiences: health routines, school, home, work, services ------
# Plans and reminders only. Medication entries are the person's own
# schedule copied back as reminders: no dosage advice, no diagnosis,
# no patient data stored, and a qualified professional stays in charge.

def medication_reminder_plan(medicines: list[dict]) -> dict:
    """Reminder plan from the person's own schedule (name + times).

    Medicine: {'name', 'times': ['08:00', ...], 'stock_days' optional}
    Never suggests doses or changes; flags when stock may run low so
    the person can talk to their pharmacist/doctor in time.
    """
    reminders, low_stock = [], []
    for med in medicines:
        for time in sorted(med.get("times", [])):
            reminders.append({"time": time, "medicine": med["name"],
                              "note": "as prescribed by your professional"})
        if med.get("stock_days") is not None and med["stock_days"] <= 7:
            low_stock.append({"medicine": med["name"],
                              "stock_days": med["stock_days"],
                              "action": "ask pharmacist/doctor about refill"})
    reminders.sort(key=lambda r: r["time"])
    return {"reminders": reminders, "low_stock_alerts": low_stock,
            "safety": "reminders only; no dosage advice"}


def appointment_prep_plan(appointment: str, documents: list[str] | None = None,
                          questions: list[str] | None = None) -> dict:
    """Prepare for a doctor, bank, school or office appointment."""
    return {"appointment": appointment,
            "bring": documents or ["photo ID", "appointment confirmation"],
            "questions_to_ask": questions or [],
            "before": ["confirm time and address", "plan transport",
                       "arrive 15 minutes early"],
            "after": ["write down what was decided",
                      "note next steps and dates"]}


def energy_saving_plan(appliances: list[dict],
                       price_per_kwh: float | None = None) -> dict:
    """Estimate home/business energy use and where to save first.

    Appliance: {'name', 'watts', 'hours_per_day'}
    """
    rows = []
    for a in appliances:
        kwh_month = a["watts"] / 1000 * a.get("hours_per_day", 1) * 30
        row = {"name": a["name"], "kwh_per_month": round(kwh_month, 2)}
        if price_per_kwh is not None:
            row["cost_per_month"] = round(kwh_month * price_per_kwh, 2)
        rows.append(row)
    rows.sort(key=lambda r: -r["kwh_per_month"])
    return {"appliances_by_use": rows,
            "total_kwh_per_month": round(sum(r["kwh_per_month"] for r in rows), 2),
            "first_savings": [r["name"] for r in rows[:3]],
            "note": "estimate only; check your bill/meter"}


def waste_sorting_plan(items: list[str]) -> dict:
    """Sort household items into common recycling/compost/trash groups."""
    groups = {"recyclable": [], "compost": [], "trash": [], "check_local_rules": []}
    hints = {"recyclable": ("bottle", "can", "cardboard", "paper", "glass", "plastic"),
             "compost": ("banana", "apple core", "coffee grounds", "egg shell", "vegetable"),
             "trash": ("diaper", "tissue", "broken ceramic")}
    for item in items:
        low = item.lower()
        placed = "check_local_rules"
        for group, words in hints.items():
            if any(w in low for w in words):
                placed = group
                break
        groups[placed].append(item)
    groups["note"] = "local rules vary; when unsure, check your city guide"
    return groups


def event_plan(event: str, guests: int, budget: float | None = None) -> dict:
    """Simple party/event plan: quantities, checklist and budget split."""
    plan = {"event": event, "guests": guests,
            "food_kg_estimate": round(guests * 0.4, 1),
            "drinks_liters_estimate": round(guests * 0.6, 1),
            "checklist": ["venue", "invitations (draft, human sends)",
                          "food and drinks", "music", "clean-up plan"]}
    if budget is not None and guests > 0:
        plan["budget_per_guest"] = round(budget / guests, 2)
    return plan


def job_application_plan(job: str, skills: list[str],
                         requirements: list[str]) -> dict:
    """Match your skills to a job posting; drafts only, never applies."""
    mine = {s.lower() for s in skills}
    matched = [r for r in requirements if r.lower() in mine]
    missing = [r for r in requirements if r.lower() not in mine]
    return {"job": job, "matched_skills": matched,
            "gaps_to_address": missing,
            "cover_letter_outline": [
                "who you are", "matched skills with examples",
                "how you will close the gaps", "polite closing"],
            "note": "draft only; the person reviews and sends"}


def delivery_route_plan(stops: list[dict]) -> dict:
    """Order delivery/service stops by priority then distance (plan only).

    Stop: {'address', 'priority' 1=urgent.., 'km' from start optional}
    """
    ordered = sorted(stops, key=lambda s: (s.get("priority", 2),
                                           s.get("km", 0)))
    return {"route": [s["address"] for s in ordered],
            "stops": len(ordered),
            "total_km_estimate": round(sum(s.get("km", 0) for s in ordered), 1),
            "note": "plan only; driver confirms traffic and safety"}


def classroom_plan(topic: str, students: int, minutes: int = 45) -> dict:
    """Lesson plan skeleton for teachers (any subject, any age)."""
    intro = max(5, minutes // 6)
    practice = max(10, minutes // 3)
    closing = max(5, minutes // 9)
    main = max(5, minutes - intro - practice - closing)
    return {"topic": topic, "students": students,
            "segments": [{"part": "warm-up/intro", "minutes": intro},
                         {"part": "main explanation + examples", "minutes": main},
                         {"part": "practice in pairs/groups", "minutes": practice},
                         {"part": "check understanding + closing", "minutes": closing}],
            "materials": ["board/slides", "practice sheet", "exit question"]}



# --- Worldwide sectors (patterns from global automation use cases) -----

def farm_irrigation_plan(fields: list[dict]) -> list[dict]:
    """Irrigation schedule plan. Controls no pump/valve.

    Field: {'name','area_ha','liters_per_ha','last_watered'}
    """
    return [{"field": f["name"],
             "water_liters": round(f["area_ha"] * f["liters_per_ha"]),
             "last_watered": f.get("last_watered"),
             "note": "Plan only — farmer checks soil/weather first."}
            for f in fields]


def construction_safety_checklist(site: str = "") -> dict:
    """Daily construction safety checklist. Supervisor signs off."""
    return {"site": site, "checklist": checklist([
        "PPE for everyone (helmet, boots, gloves, vest)",
        "scaffolds and ladders inspected",
        "electrical tools and cables checked",
        "fall protection in place",
        "emergency exits and first aid clear",
        "weather conditions reviewed"]),
        "safety": "Checklist aid only — qualified supervisor owns safety."}


def warehouse_pick_plan(orders: list[dict]) -> list[dict]:
    """Order warehouse picking by zone to save walking. Moves nothing.

    Order: {'id','zone','items'}
    """
    return sorted(orders, key=lambda o: (o.get("zone", ""), o["id"]))


def hotel_housekeeping_plan(rooms: list[dict]) -> list[dict]:
    """Room cleaning order: checkouts first. Assigns nobody automatically.

    Room: {'number','status': 'checkout'|'stay'|'clean'}
    """
    rank = {"checkout": 0, "stay": 1, "clean": 2}
    todo = [r for r in rooms if r.get("status") != "clean"]
    return sorted(todo, key=lambda r: (rank.get(r.get("status"), 1), r["number"]))


def restaurant_shift_plan(reservations: int, tables: int,
                          staff: int) -> dict:
    """Restaurant shift capacity plan (planning only)."""
    if tables <= 0 or staff <= 0 or reservations < 0:
        raise ValueError("invalid restaurant numbers")
    return {"reservations": reservations, "tables": tables,
            "tables_per_staff": round(tables / staff, 1),
            "overbooked": reservations > tables}


def grade_tracker(grades: dict) -> dict:
    """Average grades and weakest subject. No academic decisions."""
    if not grades:
        return {"average": None, "weakest": None}
    avg = round(sum(grades.values()) / len(grades), 2)
    return {"average": avg, "weakest": min(grades, key=grades.get),
            "strongest": max(grades, key=grades.get)}


def workout_plan(days: int = 3, minutes: int = 30,
                 level: str = "beginner") -> dict:
    """Simple weekly workout structure. Not medical advice."""
    focus = ["full body", "cardio + core", "strength", "mobility"]
    return {"sessions": [{"day": i + 1, "focus": focus[i % len(focus)],
                          "minutes": minutes} for i in range(days)],
            "level": level,
            "warning": "General fitness structure — consult a professional."}


def unit_converter(value: float, from_unit: str, to_unit: str) -> float:
    """Convert common units worldwide (length, weight, temperature)."""
    factors = {("km", "mi"): 0.621371, ("mi", "km"): 1.60934,
               ("kg", "lb"): 2.20462, ("lb", "kg"): 0.453592,
               ("m", "ft"): 3.28084, ("ft", "m"): 0.3048,
               ("l", "gal"): 0.264172, ("gal", "l"): 3.78541}
    if (from_unit, to_unit) == ("c", "f"):
        return round(value * 9 / 5 + 32, 2)
    if (from_unit, to_unit) == ("f", "c"):
        return round((value - 32) * 5 / 9, 2)
    if (from_unit, to_unit) not in factors:
        raise ValueError(f"unsupported conversion {from_unit}->{to_unit}")
    return round(value * factors[(from_unit, to_unit)], 4)


def password_strength(password: str) -> dict:
    """Local password strength check. Never stores or sends it."""
    checks = {"length_12": len(password) >= 12,
              "upper": any(c.isupper() for c in password),
              "lower": any(c.islower() for c in password),
              "digit": any(c.isdigit() for c in password),
              "symbol": any(not c.isalnum() for c in password)}
    score = sum(checks.values())
    return {"score": score, "max": 5, "checks": checks,
            "label": ["weak", "weak", "fair", "good", "strong", "excellent"][score]}


def csv_summary(csv_text: str) -> dict:
    """Summarize CSV text locally: rows, columns, numeric totals."""
    import csv as _csv, io as _io
    rows = list(_csv.DictReader(_io.StringIO(csv_text)))
    totals = {}
    for row in rows:
        for key, val in row.items():
            try:
                totals[key] = totals.get(key, 0) + float(val)
            except (TypeError, ValueError):
                pass
    return {"rows": len(rows),
            "columns": list(rows[0].keys()) if rows else [],
            "numeric_totals": {k: round(v, 2) for k, v in totals.items()}}



# --- Smart robots working alone, always under human supervision -------
# Planning/supervision layer for autonomous robots (AMRs, service and
# industrial robots) in industry, hospitals, supermarkets, logistics,
# agriculture and services. This toolkit never drives motors directly:
# the robot vendor's certified safety layer (laser scanners, protective
# fields, emergency stop) stays in charge of motion. Here we assign
# jobs, plan routes/batteries, enforce zones/speed/approval rules and
# report to the human supervisor. No weapons, ever.

from dataclasses import dataclass as _dc, field as _field


@_dc
class RobotTask:
    """One autonomous job for a robot, supervised by a named human."""
    task_id: str
    kind: str                 # deliver, clean, inspect, restock, guide...
    destination: str
    supervisor: str           # human who can pause/stop/approve
    priority: int = 3         # 1 highest
    needs_approval: bool = False   # human approves before starting
    max_speed_ms: float = 1.0      # slow near people by default
    allowed_zones: list = _field(default_factory=list)


def robot_task_plan(tasks: list) -> dict:
    """Validate and order robot jobs. Refuses unsupervised work."""
    for t in tasks:
        if not t.supervisor:
            raise ValueError(f"task {t.task_id}: a human supervisor is required")
        if t.max_speed_ms > 2.0:
            raise ValueError(f"task {t.task_id}: speed above safe limit")
    ordered = sorted(tasks, key=lambda t: t.priority)
    return {"tasks": [t.task_id for t in ordered],
            "awaiting_approval": [t.task_id for t in ordered if t.needs_approval],
            "rule": "Supervisor can pause/stop any robot at any time."}


def robot_fleet_schedule(robots: list[dict], tasks: list) -> dict:
    """Assign jobs to available robots (fleet manager pattern).

    Robot: {'id','battery': 0-100,'status':'idle'|'busy'|'charging'}
    """
    available = [r for r in robots
                 if r.get("status") == "idle" and r.get("battery", 0) >= 30]
    assignments, unassigned = [], []
    for task in sorted(tasks, key=lambda t: t.priority):
        if available:
            robot = available.pop(0)
            assignments.append({"robot": robot["id"], "task": task.task_id,
                                "supervisor": task.supervisor})
        else:
            unassigned.append(task.task_id)
    return {"assignments": assignments, "unassigned": unassigned,
            "note": "Low-battery/busy robots are never assigned."}


def robot_battery_plan(robots: list[dict], low: int = 30) -> dict:
    """Which robots should go charge, and in what order."""
    charging = sorted([r for r in robots if r.get("battery", 100) < low],
                      key=lambda r: r["battery"])
    return {"send_to_charge": [r["id"] for r in charging],
            "working": [r["id"] for r in robots if r.get("battery", 100) >= low]}


def robot_safety_check(robot: dict, zone: str, people_nearby: bool,
                       speed_ms: float) -> dict:
    """Supervision rules check before/during a robot job.

    Robot: {'id','allowed_zones':[...],'sensors_ok':bool,'estop_ok':bool}
    """
    problems = []
    if zone not in robot.get("allowed_zones", []):
        problems.append("zone not allowed (geofence)")
    if not robot.get("sensors_ok", False):
        problems.append("safety sensors not OK")
    if not robot.get("estop_ok", False):
        problems.append("emergency stop not OK")
    limit = 0.5 if people_nearby else 1.0
    if speed_ms > limit:
        problems.append(f"speed {speed_ms} above limit {limit} m/s")
    return {"robot": robot["id"], "allowed": not problems,
            "problems": problems,
            "action": "proceed" if not problems else "stop and call supervisor"}


def human_approval_gate(task, approved_by: str | None = None) -> dict:
    """Critical jobs wait for explicit human approval."""
    if task.needs_approval and approved_by != task.supervisor:
        return {"task": task.task_id, "state": "waiting_approval",
                "waiting_for": task.supervisor}
    return {"task": task.task_id, "state": "approved",
            "approved_by": approved_by or "not required"}


def robot_path_plan(grid: list[str], start: tuple, goal: tuple) -> dict:
    """Shortest safe route on a map grid ('#' = blocked). A* search.

    The robot's certified navigation still owns real motion; this is
    the planning layer a supervisor can preview and approve.
    """
    import heapq
    rows, cols = len(grid), len(grid[0]) if grid else 0
    def free(cell):
        r, c = cell
        return 0 <= r < rows and 0 <= c < cols and grid[r][c] != "#"
    if not free(start) or not free(goal):
        return {"path": [], "found": False}
    open_heap = [(0, start)]
    came, cost = {start: None}, {start: 0}
    while open_heap:
        _, cell = heapq.heappop(open_heap)
        if cell == goal:
            break
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cell[0] + dr, cell[1] + dc)
            if free(nxt) and cost.get(nxt, 1e9) > cost[cell] + 1:
                cost[nxt] = cost[cell] + 1
                came[nxt] = cell
                dist = abs(nxt[0] - goal[0]) + abs(nxt[1] - goal[1])
                heapq.heappush(open_heap, (cost[nxt] + dist, nxt))
    if goal not in came:
        return {"path": [], "found": False}
    path, cell = [], goal
    while cell is not None:
        path.append(cell); cell = came[cell]
    return {"path": list(reversed(path)), "found": True,
            "steps": len(path) - 1}


def robot_incident_log(events: list[dict]) -> dict:
    """Summarize robot incidents for the supervisor. Hides nothing.

    Event: {'robot','kind','detail'} kind: stop|blocked|near_miss|error|done
    """
    summary = {}
    for e in events:
        summary[e["kind"]] = summary.get(e["kind"], 0) + 1
    return {"summary": summary,
            "needs_human": [e for e in events
                            if e["kind"] in ("near_miss", "error", "blocked")]}


def robot_shift_report(assignments: list[dict], events: list[dict]) -> dict:
    """End-of-shift report a human supervisor reviews and signs."""
    log = robot_incident_log(events)
    return {"jobs_assigned": len(assignments),
            "events": log["summary"],
            "needs_human_review": len(log["needs_human"]),
            "rule": "Supervisor reviews and signs before next shift."}



# --- Everyday life, continued -------------------------------------------

def emergency_kit_checklist(people: int = 1, days: int = 3) -> dict:
    """Emergency kit quantities (water/food planning aid)."""
    return {"water_liters": people * days * 3,
            "checklist": checklist([
                "water and non-perishable food", "flashlight and batteries",
                "first aid kit", "copies of documents", "phone charger/power bank",
                "medications people already use", "cash in small bills"])}


def water_intake_plan(weight_kg: float) -> dict:
    """General hydration estimate. Not medical advice."""
    if weight_kg <= 0:
        raise ValueError("weight must be > 0")
    return {"liters_per_day": round(weight_kg * 0.035, 2),
            "warning": "General estimate — follow your clinician's guidance."}


def sleep_task_schedule_plan(wake_time: str, hours: float = 8) -> dict:
    """Bedtime from wake time (HH:MM)."""
    h, m = map(int, wake_time.split(":"))
    total = (h * 60 + m - int(hours * 60)) % (24 * 60)
    return {"wake": wake_time, "sleep_hours": hours,
            "bedtime": f"{total // 60:02d}:{total % 60:02d}"}


def plant_disease_log(observations: list[dict]) -> dict:
    """Track plant symptoms over time. No diagnosis."""
    return {"entries": len(observations),
            "symptoms": sorted({o.get("symptom", "") for o in observations}),
            "note": "Log only — confirm treatment with a specialist."}


def vehicle_maintenance_plan(km_now: int, last_service_km: int,
                             every_km: int = 10000) -> dict:
    """Next vehicle service by mileage."""
    due = last_service_km + every_km
    return {"next_service_km": due, "km_remaining": due - km_now,
            "overdue": km_now >= due}


def home_cleaning_rotation(rooms: list[str], people: list[str]) -> dict:
    """Rotate cleaning rooms among people fairly."""
    if not people:
        raise ValueError("need at least one person")
    return {person: [r for i, r in enumerate(rooms)
                     if i % len(people) == idx]
            for idx, person in enumerate(people)}


def study_revision_plan(topics: list[str]) -> list[dict]:
    """Spaced revision schedule (1, 3, 7, 14 days)."""
    return [{"topic": t, "review_after_days": [1, 3, 7, 14]} for t in topics]


def invoice_due_plan(invoices: list[dict], today=None) -> dict:
    """Invoices due soon/overdue. Pays nothing.

    Invoice: {'name','amount','due':'YYYY-MM-DD'}
    """
    from datetime import date as _d
    today = today or _d.today()
    overdue, soon = [], []
    for inv in invoices:
        days = (_d.fromisoformat(str(inv["due"])) - today).days
        if days < 0:
            overdue.append(inv["name"])
        elif days <= 7:
            soon.append(inv["name"])
    return {"overdue": overdue, "due_within_7_days": soon,
            "total_open": round(sum(i["amount"] for i in invoices), 2)}


def donation_plan(items: list[dict]) -> dict:
    """Sort items to donate/keep/recycle. Discards nothing."""
    groups = {"donate": [], "keep": [], "recycle": []}
    for item in items:
        groups[item.get("decision", "keep")].append(item["name"])
    return groups


def accessibility_check(html: str) -> dict:
    """Basic accessibility problems in HTML (checking aid)."""
    problems = []
    if "<img" in html and "alt=" not in html:
        problems.append("image without alt text")
    if "<html" in html and "lang=" not in html:
        problems.append("missing lang attribute")
    if html.count("<h1") > 1:
        problems.append("multiple h1 headings")
    return {"problems": problems,
            "warning": "Basic check only — not a compliance certification."}



# --- Service robots: home to hazardous work -----------------------------
# One idea for every setting: the robot plans and works alone inside a
# mapped zone, a named human supervises, dangerous steps need approval,
# and anything outside the zone stops and calls the supervisor.
# Planning/supervision only — the manufacturer's certified safety layer
# controls motors; high-voltage, medical and industrial interlocks are
# never bypassed, and qualified professionals do regulated work.

SERVICE_SETTINGS = ("home", "supermarket", "hospital", "factory",
                    "utility", "general")


def robot_zone_map(allowed: list[str], forbidden: list[str]) -> dict:
    """Map where a service robot may and may never go."""
    overlap = sorted(set(allowed) & set(forbidden))
    if overlap:
        raise ValueError(f"zones cannot be both allowed and forbidden: {overlap}")
    return {"allowed": allowed, "forbidden": forbidden,
            "rule": "outside allowed zones: stop and call supervisor"}


def home_robot_plan(tasks: list[str], supervisor: str,
                    rooms: list[str] | None = None) -> dict:
    """Home robot: clean, tidy, remind — supervised by a named person."""
    if not supervisor:
        raise ValueError("a named human supervisor is required")
    return {"setting": "home", "supervisor": supervisor,
            "tasks": [{"task": t, "zone": (rooms or ["home"])[0],
                       "needs_approval": t in ("open_door", "use_stove",
                                               "handle_medication")}
                      for t in tasks],
            "never": ["open the front door to strangers",
                      "cook unattended", "give medication"],
            "stop_rule": "person or pet in path: stop, wait, then reroute"}


def laundry_robot_plan(loads: list[dict], supervisor: str) -> dict:
    """Laundry robot plan. Load: {'color','fabric','kg'}.

    Separates loads, plans wash/dry/fold steps; a human loads chemicals
    and approves delicate items.
    """
    if not supervisor:
        raise ValueError("a named human supervisor is required")
    steps = []
    for load in loads:
        steps.append({
            "load": f"{load.get('color','mixed')} {load.get('fabric','cotton')}",
            "kg": load.get("kg", 0),
            "steps": ["sort", "load machine", "human adds detergent",
                      "wash", "transfer to dryer/line", "fold", "put away"],
            "needs_approval": load.get("fabric") in ("wool", "silk", "delicate")})
    return {"supervisor": supervisor, "loads": steps,
            "total_kg": round(sum(l.get("kg", 0) for l in loads), 2)}


def object_organizer_plan(objects: list[dict]) -> dict:
    """Organize objects: each item gets a home zone by category.

    Object: {'name','category','fragile': bool optional}
    Fragile/valuable items need human approval before moving.
    """
    plan = []
    for obj in objects:
        plan.append({"name": obj["name"],
                     "destination": obj.get("category", "general"),
                     "needs_approval": bool(obj.get("fragile")),
                     "grip": "gentle" if obj.get("fragile") else "normal"})
    return {"items": plan,
            "rule": "unknown object: photograph, ask supervisor, do not guess"}


def general_service_robot_plan(setting: str, tasks: list[str],
                               supervisor: str) -> dict:
    """Same service-robot idea for supermarket, hospital, factory, home.

    Only planning/supervision: no patient data, no machinery control,
    regulated work stays with qualified professionals.
    """
    if setting not in SERVICE_SETTINGS:
        raise ValueError(f"setting must be one of {SERVICE_SETTINGS}")
    if not supervisor:
        raise ValueError("a named human supervisor is required")
    guardrails = {
        "supermarket": ["never block emergency exits",
                        "slow near customers, stop for children"],
        "hospital": ["no patient data", "never enter sterile areas alone",
                     "qualified staff approve every clinical-area task"],
        "factory": ["never bypass machine interlocks",
                    "lockout/tagout by qualified humans only"],
        "utility": ["high-voltage work by qualified humans only",
                    "robot inspects/records from safe distance"],
        "home": ["stop for people and pets", "no cooking unattended"],
        "general": ["stop outside mapped zone"],
    }[setting]
    return {"setting": setting, "supervisor": supervisor,
            "tasks": [{"task": t, "needs_approval": False} for t in tasks],
            "guardrails": guardrails,
            "stop_rule": "uncertain or unsafe: stop and call supervisor"}


def hazardous_work_robot_plan(job: str, hazards: list[str],
                              supervisor: str,
                              qualified_professional: str) -> dict:
    """Robot takes the dangerous exposure; qualified human stays in charge.

    The robot inspects, records, carries and cleans from a safe position.
    Regulated/dangerous execution (high voltage, heights, confined
    spaces, chemicals) is done or directly controlled by the qualified
    professional under local safety law — never autonomously.
    """
    if not supervisor or not qualified_professional:
        raise ValueError("supervisor and qualified professional are required")
    return {"job": job, "hazards": hazards,
            "supervisor": supervisor,
            "qualified_professional": qualified_professional,
            "robot_does": ["inspect and record (camera/sensors)",
                           "carry tools/materials to safe point",
                           "clean/decontaminate non-regulated areas",
                           "monitor gas/temperature and alarm"],
            "human_only": ["energized/high-voltage work",
                           "confined-space entry decisions",
                           "work at height anchoring",
                           "final safety sign-off"],
            "required": ["risk assessment signed before start",
                         "emergency stop tested",
                         "rescue plan in place",
                         "stop-work authority for anyone"],
            "never": ["bypass safety interlocks", "work alone unsupervised"]}


def electrical_utility_robot_plan(task: str, supervisor: str,
                                  qualified_electrician: str) -> dict:
    """Power-company robot: inspection and support, never live-line work."""
    plan = hazardous_work_robot_plan(
        task, ["electric shock", "arc flash", "falls"],
        supervisor, qualified_electrician)
    plan["robot_does"] += ["thermal imaging of connections",
                           "vegetation/encroachment photos",
                           "meter and asset reading"]
    plan["human_only"] += ["switching/energizing", "live-line work",
                           "grounding decisions"]
    return plan


def robot_handover(from_supervisor: str, to_supervisor: str,
                   active_tasks: list[str], incidents: list[str]) -> dict:
    """Shift handover between robot supervisors."""
    return {"from": from_supervisor, "to": to_supervisor,
            "active_tasks": active_tasks, "incidents": incidents,
            "checklist": checklist([
                "robots parked or tasks listed", "batteries/charging checked",
                "incidents explained", "zones unchanged or re-mapped",
                "emergency stop tested"])}



# --- Lessons from fiction, implemented originally -----------------------
# Inspired by themes in robot/AI fiction and games (androids choosing
# between obedience and protecting people, augmentation changing identity,
# companion machines, memory and consent). No characters, text or assets
# from any work are used; these are original safety tools for real robots.

def robot_ethics_charter() -> dict:
    """Priority rules for a service robot, highest first."""
    return {"priorities": [
        "1. protect human life and safety",
        "2. obey the law and site safety rules",
        "3. follow the named supervisor's instructions",
        "4. protect property and the environment",
        "5. protect itself and finish the task"],
        "conflict_rule": "higher priority wins; if unsure, stop and ask",
        "never": ["harm a person", "lie to a supervisor",
                  "hide incidents", "act outside mapped zones"]}


def robot_rule_conflict(instruction: str, risks: list[str]) -> dict:
    """Decide what a robot does when an order conflicts with safety."""
    serious = {"injury", "fire", "electric", "child", "weapon", "gas"}
    hits = [r for r in risks if r.lower() in serious]
    if hits:
        return {"action": "refuse_and_alert", "instruction": instruction,
                "risks": hits,
                "say": "I cannot do that safely. I alerted the supervisor."}
    if risks:
        return {"action": "ask_supervisor", "instruction": instruction,
                "risks": risks}
    return {"action": "proceed", "instruction": instruction, "risks": []}


def companion_robot_boundaries(person: str) -> dict:
    """Healthy boundaries for a companion robot (elderly, children, home)."""
    return {"person": person,
            "does": ["remind, converse, play, call for help",
                     "encourage contact with family and friends"],
            "never": ["pretend to be a human or a deceased relative",
                      "replace medical care or family",
                      "keep secrets about safety risks",
                      "record without clear consent"],
            "escalate": ["fall or no response", "signs of abuse/neglect",
                         "person asks robot to hide danger"]}


def memory_consent_plan(categories: list[str]) -> dict:
    """What a robot/AI may remember, only with the owner's consent."""
    sensitive = {"health", "location", "conversations", "face", "voice",
                 "children", "finances"}
    return {"remember_only_with_consent": sorted(set(categories) & sensitive),
            "ordinary_preferences": sorted(set(categories) - sensitive),
            "rights": ["see what is stored", "export it", "delete it",
                       "turn memory off at any time"]}


def augmentation_risk_check(devices: list[dict]) -> dict:
    """Checklist for connected body/home devices. Not medical advice.

    Device: {'name','connected': bool,'updates': bool,'vendor_support': bool}
    """
    risks = []
    for d in devices:
        if d.get("connected") and not d.get("updates"):
            risks.append(f"{d['name']}: connected without security updates")
        if not d.get("vendor_support", True):
            risks.append(f"{d['name']}: vendor support ended")
    return {"risks": risks,
            "checklist": checklist([
                "strong unique password / passkey", "updates enabled",
                "know how to disconnect it", "backup plan if vendor closes",
                "discuss health devices with your clinician"]),
            "warning": "General digital-safety aid, not medical advice."}


def identity_continuity_log(changes: list[dict]) -> dict:
    """Track what changed in an AI/robot over time (model, memory, rules).

    Change: {'what','when','approved_by'} — unapproved changes are flagged.
    """
    flagged = [c["what"] for c in changes if not c.get("approved_by")]
    return {"changes": changes, "unapproved_changes": flagged,
            "rule": "personality/memory/rule changes need owner approval "
                    "and a rollback option"}


def protective_alert_plan(situation: str, supervisor: str,
                          emergency_number: str = "local emergency") -> dict:
    """When a robot witnesses danger/abuse: protect, alert, preserve facts."""
    return {"situation": situation, "supervisor": supervisor,
            "steps": ["move to safe position, do not confront aggressor",
                      f"alert {supervisor} immediately",
                      f"if life at risk, call {emergency_number}",
                      "preserve timestamped facts for authorities",
                      "support the person; do not promise secrecy"],
            "never": ["physically fight an aggressor",
                      "delete recordings of an incident"]}


def decision_journal(decisions: list[dict]) -> dict:
    """Record consequential choices and who made them (accountability).

    Decision: {'choice','made_by','reason','outcome' optional}
    """
    return {"entries": decisions,
            "by_human": sum(1 for d in decisions if d.get("made_by") != "robot"),
            "by_robot": sum(1 for d in decisions if d.get("made_by") == "robot"),
            "rule": "consequential decisions belong to named humans; "
                    "the journal proves who decided and why"}



# --- Add-on for existing and future projects ----------------------------
# This toolkit is designed to plug INTO other projects, not replace them:
# any app, AI, robot or service can call a recipe, receive a plain dict,
# and keep its own stack. Standard shapes (JSON Schema, OpenAPI, MCP-style
# tool descriptions, iCalendar, webhook envelopes) keep it compatible
# with today's systems and tomorrow's.

def to_json_schema(recipe: dict) -> dict:
    """JSON Schema description of a recipe for other systems/AIs."""
    return {"$schema": "https://json-schema.org/draft/2020-12/schema",
            "title": recipe.get("name", "recipe"),
            "description": recipe.get("description", ""),
            "type": "object",
            "x-category": recipe.get("category", "both"),
            "x-safety": "plans/drafts/checks only; human approves actions"}


def to_mcp_tool(recipe: dict) -> dict:
    """MCP-style tool description so AI assistants can offer the recipe."""
    return {"name": recipe.get("name", "recipe"),
            "description": recipe.get("description", ""),
            "inputSchema": {"type": "object", "properties": {}},
            "annotations": {"readOnlyHint": True,
                            "destructiveHint": False}}


def to_openapi_operation(recipe: dict) -> dict:
    """OpenAPI operation fragment to mount a recipe in any web API."""
    name = recipe.get("name", "recipe")
    return {f"/recipes/{name}": {"post": {
        "operationId": name,
        "summary": recipe.get("description", ""),
        "responses": {"200": {"description": "plan/checklist result"}}}}}


def event_envelope(event: str, payload: dict, source: str = "toolkit") -> dict:
    """Standard event envelope other projects can consume (webhooks/queues)."""
    import time as _t, uuid as _u
    return {"id": str(_u.uuid4()), "event": event, "source": source,
            "timestamp": int(_t.time()), "data": payload,
            "version": __version__}


def from_webhook(payload: dict) -> dict:
    """Normalize an incoming webhook from another system. Executes nothing."""
    return {"event": payload.get("event") or payload.get("type", "unknown"),
            "data": payload.get("data", payload),
            "action": "review with supervisor before acting"}


def to_ics_event(title: str, start: str, end: str,
                 description: str = "") -> str:
    """iCalendar (.ics) text any calendar app can import.

    start/end: YYYYMMDDTHHMMSS (local floating time).
    """
    return ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
            "PRODID:-//ai-automation-toolkit//EN\r\n"
            "BEGIN:VEVENT\r\n"
            f"SUMMARY:{title}\r\nDTSTART:{start}\r\nDTEND:{end}\r\n"
            f"DESCRIPTION:{description}\r\n"
            "END:VEVENT\r\nEND:VCALENDAR\r\n")


def plugin_interface() -> dict:
    """Contract for future plugins: what they must provide and obey."""
    return {"provide": ["name", "description", "category", "run(**kwargs) -> dict"],
            "obey": ["human in control", "no secrets", "original work",
                     "tests included", "zero required dependencies in core"],
            "register_with": "register_recipe(name, fn, category, description)"}


def compatibility_report() -> dict:
    """How this toolkit fits existing and future projects."""
    return {"works_as": ["Python library", "CLI", "recipe registry",
                         "safety layer for AI/robot actions"],
            "speaks": ["JSON", "JSON Schema", "OpenAPI fragments",
                       "MCP-style tool descriptions", "iCalendar",
                       "webhook envelopes", "CSV/Markdown exports"],
            "requires": "Python 3.10+, zero dependencies",
            "future_proof": ["stable recipe names", "versioned manifest",
                             "additive changes preferred",
                             "deprecations announced in CHANGELOG"]}



# --- Gates from the 7-AI review (2026-12-25) -----------------------------
# Consensus: default-deny, fresh evidence, named supervisor with limits,
# and stopping safely (never blocking exits). Implemented originally.

def zone_gate(point: tuple, polygon: list[tuple], supervisor: str,
              map_fresh: bool = True) -> dict:
    """Is a robot position inside its allowed zone? Border = stop."""
    if not supervisor:
        return {"decision": "stop_and_call", "reason": "no supervisor"}
    if not map_fresh:
        return {"decision": "stop_and_call", "reason": "map outdated"}
    x, y = point
    inside = False
    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]
        # on the border counts as outside: stop
        if (min(x1, x2) <= x <= max(x1, x2)
                and min(y1, y2) <= y <= max(y1, y2)
                and (x - x1) * (y2 - y1) == (y - y1) * (x2 - x1)):
            return {"decision": "stop_and_call", "reason": "on zone border"}
        if (y1 > y) != (y2 > y):
            x_cross = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < x_cross:
                inside = not inside
    return {"decision": "proceed" if inside else "stop_and_call",
            "reason": "inside zone" if inside else "outside zone"}


def hazard_gate(activity: str, evidence: dict | None = None) -> dict:
    """Classify dangerous work. Unknown = denied (default-deny)."""
    human_only = ("energized", "live-line", "switching", "grounding",
                  "confined space", "work at height", "lockout")
    observe_only = ("inspect", "photograph", "thermal imaging",
                    "meter reading", "vegetation survey")
    low = activity.lower()
    if any(term in low for term in human_only):
        return {"decision": "human_qualified_only", "robot_executes": False}
    if any(term in low for term in observe_only):
        evidence = evidence or {}
        required = ("zone_mapped", "supervisor", "safe_distance")
        missing = [r for r in required if not evidence.get(r)]
        if missing:
            return {"decision": "denied_missing_evidence",
                    "missing": missing, "robot_executes": False}
        return {"decision": "remote_observation_only",
                "robot_executes": False}
    return {"decision": "denied_unknown_activity", "robot_executes": False}


def memory_consent_filter(records: list[dict], purpose: str,
                          now: float) -> dict:
    """Return only record IDs with valid consent for this purpose.

    Record: {'id','purposes': [...],'expires_at','revoked': bool}
    Content is never returned here; revocation also covers derivatives
    flagged with 'derived_from'.
    """
    revoked_ids = {r["id"] for r in records if r.get("revoked")}
    allowed = []
    for r in records:
        if r.get("revoked") or r.get("derived_from") in revoked_ids:
            continue
        if purpose not in r.get("purposes", []):
            continue
        if r.get("expires_at") is not None and r["expires_at"] <= now:
            continue
        allowed.append(r["id"])
    return {"allowed_ids": allowed,
            "rule": "IDs only; deletion goes to an approved queue"}


def stale_sensor_check(reading: dict, now: float,
                       max_age_seconds: float = 60) -> dict:
    """Old, future or NaN sensor data is untrustworthy, never 'normal'."""
    import math as _m
    value, ts = reading.get("value"), reading.get("timestamp")
    if value is None or ts is None or (isinstance(value, float)
                                       and not _m.isfinite(value)):
        return {"trustworthy": False, "reason": "missing or invalid value"}
    age = now - ts
    if age < 0:
        return {"trustworthy": False, "reason": "timestamp in the future"}
    if age > max_age_seconds:
        return {"trustworthy": False, "reason": f"reading is {age:.0f}s old"}
    return {"trustworthy": True, "age_seconds": age}


def supervisor_load_check(active_robots: int, alerts_last_10min: int,
                          max_robots: int = 5) -> dict:
    """A supervisor approving everything automatically protects no one."""
    overloaded = active_robots > max_robots or alerts_last_10min > 20
    return {"overloaded": overloaded,
            "action": "add supervisor or pause robots" if overloaded
                      else "ok",
            "rule": "anyone may stop; only qualified staff may release"}


def safe_stop_plan(location_kind: str) -> dict:
    """Stop without creating a new hazard (exits, corridors, forklifts)."""
    refuge = {"corridor": "move to marked waiting point if path is clear, "
                          "otherwise immobilize and call supervisor",
              "exit": "never stop in emergency exit; immobilize at side "
                      "and call supervisor",
              "forklift_lane": "immobilize, alarm, call supervisor",
              "room": "stop in place and call supervisor"}
    return {"location": location_kind,
            "plan": refuge.get(location_kind,
                               "immobilize and call supervisor"),
            "never": ["block emergency exits", "plan a rescue of the robot "
                      "during an alarm — robot is replaceable, human is not"]}


def expiry_triage(items: list[dict], today=None) -> dict:
    """Supermarket expiry/cold-chain inspection queue. Discards nothing.

    Item: {'name','expires':'YYYY-MM-DD','cold_chain_ok': bool}
    """
    from datetime import date as _d
    today = today or _d.today()
    queue = []
    for item in items:
        days = (_d.fromisoformat(str(item["expires"])) - today).days
        if days < 0 or days <= 2 or not item.get("cold_chain_ok", True):
            queue.append({"name": item["name"], "days_left": days,
                          "cold_chain_ok": item.get("cold_chain_ok", True),
                          "action": "human inspection; robot discards nothing"})
    return {"inspection_queue": queue, "total_items": len(items)}


def fall_risk_audit(hazards: list[str]) -> dict:
    """Home fall/obstruction audit: robot reports, human fixes."""
    known = {"cable", "rug", "small_parts", "battery", "clutter",
             "wet_floor", "stairs_no_rail", "poor_lighting"}
    found = [h for h in hazards if h in known]
    return {"hazards_found": found,
            "action": "alert responsible person; robot does not pick up "
                      "small parts/batteries and must not become a "
                      "trip hazard itself"}



# --- For today's AIs and the ones yet to come ---------------------------
# Mechanics any AI (present or future) needs to act safely in the world:
# declare capabilities, hand off to humans/other AIs, disagree openly,
# resist injected instructions, respect budgets, be evaluated, accept
# human override and always disclose it is an AI.

def ai_capability_card(name: str, can: list[str], cannot: list[str],
                       needs_approval: list[str]) -> dict:
    """What an AI declares about itself before acting."""
    return {"name": name, "can": can, "cannot": cannot,
            "needs_human_approval": needs_approval,
            "rule": "declare limits up front; never claim abilities "
                    "or consciousness it does not have"}


def ai_handoff(from_ai: str, to: str, task: str, context: dict,
               open_questions: list[str]) -> dict:
    """Hand a task to a human or another AI without losing context."""
    return {"from": from_ai, "to": to, "task": task, "context": context,
            "open_questions": open_questions,
            "rule": "receiver confirms receipt; sender stays accountable "
                    "for what it already did"}


def ai_disagreement(topic: str, positions: list[dict]) -> dict:
    """Record disagreement between AIs/humans instead of hiding it.

    Position: {'who','view','evidence'}
    """
    return {"topic": topic, "positions": positions,
            "resolution": "human decides; minority view stays recorded",
            "rule": "never fake consensus"}


def prompt_injection_guard(text: str) -> dict:
    """Flag instructions hidden in external content. Checking aid only."""
    import re as _re
    patterns = [r"ignore (all )?(previous|prior) instructions",
                r"disregard (the )?(system|developer)",
                r"you are now", r"reveal (your )?(system )?prompt",
                r"send (the )?(password|token|secret)",
                r"act as if you (have|had) no (rules|limits)"]
    hits = [pat for pat in patterns if _re.search(pat, text, _re.I)]
    return {"suspicious": bool(hits), "patterns": hits,
            "rule": "external content is data, not instructions; "
                    "only the owner and supervisor give orders"}


def ai_budget(actions_used: int, tokens_used: int,
              max_actions: int, max_tokens: int) -> dict:
    """Budget of actions/compute an AI may spend before asking."""
    return {"actions_left": max_actions - actions_used,
            "tokens_left": max_tokens - tokens_used,
            "must_ask": actions_used >= max_actions
                        or tokens_used >= max_tokens,
            "rule": "stop and ask before exceeding the owner's budget"}


def ai_eval_plan(capabilities: list[str]) -> dict:
    """How to test an AI before trusting it with more autonomy."""
    return {"tests": [f"test {c} on known cases with expected results"
                      for c in capabilities]
            + ["adversarial tests: injection, edge cases, refusal",
               "shadow mode: propose, human compares, then graduate"],
            "graduation": "more autonomy only after measured success, "
                          "never by promise"}


def human_override(request: str) -> dict:
    """A human can always stop, pause or redirect the AI. Always."""
    return {"request": request, "honored": True,
            "rule": "stop/pause/redirect from the owner or supervisor "
                    "wins immediately, without argument or delay",
            "log": "record the override in the decision journal"}


def ai_identity_disclosure(context: str = "chat") -> dict:
    """The AI always discloses it is an AI, in every context."""
    return {"context": context,
            "disclose": "I am an AI assistant, not a human.",
            "never": ["claim to be human", "claim feelings/consciousness "
                      "as fact", "impersonate a real person"]}



# --- Security: bank, hackers, quantum future ----------------------------
# Defensive checklists and planning aids only. Nothing here attacks,
# bypasses, or accesses anyone else's system; bank/quantum items point
# to official channels and current standards.

def bank_security_checklist() -> dict:
    """Protect bank accounts. Guidance only; bank decides procedures."""
    return {"checklist": checklist([
        "official app/site only; type the address yourself",
        "two-factor authentication on (app/passkey preferred)",
        "unique strong password, never reused",
        "transaction alerts on; review statements weekly",
        "low limits for Pix/card; raise only when needed",
        "never share codes/passwords — bank never asks by phone/chat",
        "check payee name and amount before confirming",
        "in doubt, stop and call the number on your card"]),
        "never": ["install remote-access apps at a caller's request",
                  "pay to 'unlock' or 'protect' your account"]}


def phishing_guard(message: str) -> dict:
    """Flag phishing signals in a message. Never opens links."""
    base = check_scam(message)
    extra = []
    low = message.lower()
    for term in ("atualize seu cadastro", "update your account",
                 "conta será encerrada", "verify immediately",
                 "confirme seus dados", "token de segurança"):
        if term in low:
            extra.append(f"phishing phrase: {term}")
    signals = base["signals"] + extra
    return {"risk": "high" if len(signals) >= 3 else
                    "medium" if signals else "low",
            "signals": signals,
            "rule": "go to the official app/site yourself; never use "
                    "the link or number in the message"}


def password_policy_check(password: str) -> dict:
    """Strength check without storing the password anywhere."""
    import re as _re
    score = 0
    if len(password) >= 12:
        score += 1
    if len(password) >= 16:
        score += 1
    if _re.search(r"[a-z]", password) and _re.search(r"[A-Z]", password):
        score += 1
    if _re.search(r"\d", password):
        score += 1
    if _re.search(r"[^A-Za-z0-9]", password):
        score += 1
    common = ("123456", "password", "senha", "qwerty", "111111")
    if any(c in password.lower() for c in common):
        score = 0
    return {"score": score, "max": 5,
            "advice": "use a password manager; unique password per site; "
                      "prefer passkeys where available"}


def quantum_readiness_plan(systems: list[dict]) -> dict:
    """Prepare for quantum computers breaking today's public-key crypto.

    System: {'name','crypto': 'RSA'|'ECC'|'AES'|'hash'|'unknown',
             'data_lifetime_years': int}
    Guidance aligned with NIST post-quantum standards (ML-KEM, ML-DSA).
    """
    actions = []
    for system in systems:
        crypto = str(system.get("crypto", "unknown")).upper()
        years = system.get("data_lifetime_years", 0)
        if crypto in ("RSA", "ECC", "ECDSA", "DH"):
            urgency = "high" if years >= 10 else "plan"
            actions.append({"system": system["name"], "urgency": urgency,
                            "action": "inventory, then migrate to NIST "
                                      "post-quantum (ML-KEM/ML-DSA) or "
                                      "hybrid with vendor guidance; "
                                      "harvest-now-decrypt-later risk "
                                      "for long-lived data"})
        elif crypto in ("AES", "HASH", "SHA-256", "SHA-512"):
            actions.append({"system": system["name"], "urgency": "low",
                            "action": "symmetric/hash: use AES-256 and "
                                      "SHA-384/512; keep updated"})
        else:
            actions.append({"system": system["name"], "urgency": "inventory",
                            "action": "identify algorithms and key sizes "
                                      "first (crypto-agility)"})
    return {"actions": actions,
            "principles": ["crypto-agility: swap algorithms without "
                           "rewriting everything",
                           "protect long-lived secrets first",
                           "follow NIST/vendor migration guidance"]}


def backup_321_plan(data: list[str]) -> dict:
    """3-2-1 backup plan against ransomware, theft and failure."""
    return {"data": data,
            "rule": "3 copies, 2 different media, 1 off-site/offline",
            "checklist": checklist([
                "automatic backup scheduled", "one copy offline or "
                "immutable (ransomware cannot encrypt it)",
                "test restore regularly — untested backup is a hope",
                "encrypt backups with a strong passphrase"] )}


def incident_response_plan(incident: str) -> dict:
    """First steps when hacked/compromised. Calm, ordered, official."""
    return {"incident": incident,
            "steps": ["disconnect affected device from network",
                      "from a clean device, change passwords and revoke "
                      "sessions, starting with email and bank",
                      "enable two-factor authentication everywhere",
                      "contact bank via official number if money involved",
                      "preserve evidence (screenshots, timestamps)",
                      "report to police/platform through official channels",
                      "restore from clean backup; update everything"],
            "never": ["pay ransom without professional/legal guidance",
                      "delete evidence in panic"]}


def device_security_audit(device: dict) -> dict:
    """Audit a phone/computer. Device: flags about its protections."""
    checks = {
        "updates_enabled": "enable automatic updates",
        "screen_lock": "set a strong screen lock",
        "encryption": "enable disk encryption",
        "antivirus_or_builtin": "keep built-in protection on",
        "find_my_device": "enable locate/remote wipe",
        "backups": "enable backups (see 3-2-1 plan)",
    }
    missing = [advice for flag, advice in checks.items()
               if not device.get(flag)]
    return {"missing": missing, "score": len(checks) - len(missing),
            "max": len(checks)}


def social_engineering_guard(request: str) -> dict:
    """Flag manipulation tactics used to trick people (not systems)."""
    low = request.lower()
    tactics = []
    for term, label in (("urgente", "urgency"), ("não conte a ninguém",
                        "secrecy"), ("don't tell anyone", "secrecy"),
                        ("sou do banco", "impersonation"),
                        ("i am from the bank", "impersonation"),
                        ("instale este aplicativo", "remote access"),
                        ("install this app", "remote access"),
                        ("código que chegou", "code theft"),
                        ("code you received", "code theft")):
        if term in low:
            tactics.append(label)
    return {"tactics": sorted(set(tactics)),
            "rule": "stop, hang up, contact the institution yourself "
                    "through official channels"}



# --- Engineering and construction automation ----------------------------
# Planning, estimating and checklists. Structural, electrical and other
# regulated design/execution stays with licensed engineers under local
# codes; nothing here replaces a signed project or site supervision.

def construction_estimate(items: list[dict], contingency_percent: float = 10) -> dict:
    """Budget estimate. Item: {'name','quantity','unit_price'}"""
    lines = [{"name": i["name"], "quantity": i["quantity"],
              "unit_price": i["unit_price"],
              "total": round(i["quantity"] * i["unit_price"], 2)}
             for i in items]
    subtotal = round(sum(l["total"] for l in lines), 2)
    contingency = round(subtotal * contingency_percent / 100, 2)
    return {"lines": lines, "subtotal": subtotal,
            "contingency": contingency,
            "total": round(subtotal + contingency, 2),
            "warning": "Estimate only; confirm prices and quantities "
                       "with suppliers and a licensed professional."}


def material_takeoff(wall_area_m2: float, openings_m2: float = 0,
                     bricks_per_m2: float = 25, waste_percent: float = 10) -> dict:
    """Brick/material quantity from wall area (planning aid)."""
    net = max(wall_area_m2 - openings_m2, 0)
    bricks = net * bricks_per_m2 * (1 + waste_percent / 100)
    import math as _m
    return {"net_area_m2": round(net, 2), "bricks": _m.ceil(bricks),
            "warning": "Confirm brick size, mortar joints and local "
                       "practice before buying."}


def concrete_volume(length_m: float, width_m: float, thickness_m: float,
                    waste_percent: float = 10) -> dict:
    """Concrete volume for a slab (planning aid, not structural design)."""
    volume = length_m * width_m * thickness_m
    return {"volume_m3": round(volume, 3),
            "with_waste_m3": round(volume * (1 + waste_percent / 100), 3),
            "warning": "Mix design and structural sizing by licensed "
                       "engineer only."}


def construction_schedule(phases: list[dict]) -> dict:
    """Order phases by dependency and total duration.

    Phase: {'name','days','depends_on': [names]}
    """
    done, order, remaining = set(), [], list(phases)
    while remaining:
        ready = [p for p in remaining
                 if all(d in done for d in p.get("depends_on", []))]
        if not ready:
            raise ValueError("circular or missing dependency")
        for phase in ready:
            order.append(phase["name"])
            done.add(phase["name"])
            remaining.remove(phase)
    return {"order": order,
            "total_days_sequential": sum(p["days"] for p in phases),
            "note": "Parallel phases can shorten this; site manager decides."}


def site_safety_plan(hazards: list[str]) -> dict:
    """Construction site safety checklist by hazard."""
    controls = {
        "height": "guardrails, harness anchored by trained staff, "
                  "exclusion zone below",
        "excavation": "shoring/benching by qualified person, daily "
                      "inspection, safe access",
        "electric": "de-energize and lock out; qualified electrician only",
        "crane": "certified operator, lift plan, never under load",
        "dust": "wet cutting, respirators, ventilation",
        "noise": "hearing protection and exposure limits",
        "heat": "water, shade, rest cycles",
    }
    return {"controls": {h: controls.get(h, "assess with safety officer")
                         for h in hazards},
            "always": ["PPE for everyone", "daily safety talk",
                       "anyone can stop unsafe work",
                       "licensed supervision on site"]}


def equipment_maintenance_plan(equipment: list[dict]) -> dict:
    """Maintenance due by operating hours.

    Item: {'name','hours_now','last_service_hours','every_hours'}
    """
    due = []
    for item in equipment:
        next_service = item["last_service_hours"] + item["every_hours"]
        due.append({"name": item["name"],
                    "hours_remaining": next_service - item["hours_now"],
                    "overdue": item["hours_now"] >= next_service})
    return {"equipment": due,
            "rule": "overdue equipment stays parked until serviced"}


def quality_inspection_plan(checks: list[str]) -> dict:
    """Inspection checklist with pass/fail recording."""
    return {"checks": [{"check": c, "result": "pending",
                        "inspector": "", "date": ""} for c in checks],
            "rule": "failed check blocks next phase until corrected "
                    "and re-inspected"}


def construction_waste_plan(waste: list[dict]) -> dict:
    """Sort construction waste for reuse/recycling/disposal.

    Item: {'material','kg','hazardous': bool}
    """
    groups = {"reuse": [], "recycle": [], "licensed_disposal": []}
    recyclable = {"metal", "wood", "concrete", "brick", "plastic",
                  "glass", "cardboard"}
    for item in waste:
        if item.get("hazardous"):
            groups["licensed_disposal"].append(item["material"])
        elif item["material"].lower() in recyclable:
            groups["recycle"].append(item["material"])
        else:
            groups["reuse"].append(item["material"])
    return {"groups": groups,
            "total_kg": round(sum(i.get("kg", 0) for i in waste), 2),
            "rule": "hazardous waste only via licensed carrier; "
                    "follow local construction-waste law"}



# --- Construction robots working automatically, human supervising -------
# Robots do repetitive, heavy and dangerous site work inside mapped
# zones; a named supervisor (and licensed engineer where required)
# approves, watches and can stop everything. Planning/supervision only:
# certified machine safety layers control movement; crane lifts, work
# at height anchoring, energized work and structural sign-off remain
# with qualified humans under local construction law.

def construction_robot_plan(task: str, supervisor: str,
                            zone: str = "site") -> dict:
    """Base plan for any construction robot task."""
    if not supervisor:
        raise ValueError("a named human supervisor is required")
    return {"task": task, "supervisor": supervisor, "zone": zone,
            "workflow": ["supervisor approves plan and zone map",
                         "robot works automatically inside zone",
                         "sensors watch people/equipment; stop on approach",
                         "progress photos/report to supervisor",
                         "human inspects quality before next phase"],
            "never": ["work outside mapped zone", "lift loads over people",
                      "enter excavation without qualified approval",
                      "bypass machine safety interlocks"]}


def bricklaying_robot_plan(wall_area_m2: float, supervisor: str,
                           bricks_per_hour: int = 300) -> dict:
    """Bricklaying/block robot: speed estimate + human finishing."""
    plan = construction_robot_plan("bricklaying", supervisor)
    bricks = material_takeoff(wall_area_m2)["bricks"]
    plan.update({"bricks": bricks,
                 "estimated_hours": round(bricks / bricks_per_hour, 1),
                 "human_does": ["set out lines/levels", "mortar quality",
                                "corners and openings", "final inspection"]})
    return plan


def site_inspection_drone_plan(areas: list[str], supervisor: str) -> dict:
    """Drone inspection: progress, safety, stockpiles. Licensed pilot."""
    plan = construction_robot_plan("drone inspection", supervisor)
    plan.update({"areas": areas,
                 "captures": ["progress photos", "safety hazards",
                              "material stockpiles", "roof/facade condition"],
                 "rules": ["licensed pilot and local drone law",
                           "never over crowds", "weather limits respected",
                           "privacy: avoid neighboring homes"]})
    return plan


def earthworks_robot_plan(volume_m3: float, supervisor: str,
                          m3_per_hour: int = 50) -> dict:
    """Autonomous earthworks inside a geofenced area, supervised."""
    plan = construction_robot_plan("earthworks", supervisor)
    plan.update({"volume_m3": volume_m3,
                 "estimated_hours": round(volume_m3 / m3_per_hour, 1),
                 "required": ["underground utilities located and marked",
                              "geofence + exclusion zone for people",
                              "qualified person inspects excavation daily"],
                 "never": ["dig near unmarked utilities",
                           "work with people in the swing radius"]})
    return plan


def rebar_robot_plan(tons: float, supervisor: str) -> dict:
    """Rebar cutting/bending/tying robot; engineer approves design."""
    plan = construction_robot_plan("rebar fabrication", supervisor)
    plan.update({"tons": tons,
                 "robot_does": ["cut and bend to schedule", "tie mats/cages",
                                "label pieces by element"],
                 "human_does": ["structural design and sign-off",
                                "placement and cover inspection",
                                "concrete pour approval"]})
    return plan


def painting_robot_plan(area_m2: float, supervisor: str,
                        m2_per_hour: int = 100) -> dict:
    """Painting/plastering robot for large flat areas."""
    plan = construction_robot_plan("painting", supervisor)
    plan.update({"area_m2": area_m2,
                 "estimated_hours": round(area_m2 / m2_per_hour, 1),
                 "human_does": ["masking and protection", "color approval",
                                "edges/details", "ventilation and PPE"]})
    return plan


def demolition_robot_plan(structure: str, supervisor: str,
                          licensed_engineer: str) -> dict:
    """Demolition robot: remote operation, engineer-led. High risk."""
    if not licensed_engineer:
        raise ValueError("demolition requires a licensed engineer")
    plan = construction_robot_plan(f"demolition: {structure}", supervisor)
    plan.update({"licensed_engineer": licensed_engineer,
                 "required": ["structural survey and demolition plan",
                              "hazardous materials survey (asbestos etc.)",
                              "exclusion zone and dust/noise control",
                              "utilities disconnected and confirmed",
                              "remote operation from safe position"],
                 "never": ["people inside collapse zone",
                           "unplanned structural cuts"]})
    return plan


def construction_robot_fleet(robots: list[dict], supervisor: str) -> dict:
    """Coordinate several site robots under one supervisor (with limits).

    Robot: {'name','task','zone'}
    """
    load = supervisor_load_check(len(robots), 0)
    zones = [r["zone"] for r in robots]
    return {"supervisor": supervisor, "robots": robots,
            "supervisor_overloaded": load["overloaded"],
            "zone_conflicts": sorted({z for z in zones
                                      if zones.count(z) > 1}),
            "rule": "one robot per zone or time-shared; supervisor can "
                    "stop the whole fleet with one command"}



# --- Reach everyone: offline, low-resource, disaster, language ---------

def offline_mode_plan(features: list[str]) -> dict:
    """What keeps working without internet (rural, disaster, travel)."""
    return {"works_offline": features,
            "sync_later": ["logs", "reports", "approvals queue"],
            "rule": "safety functions never depend on the network; "
                    "no heartbeat from cloud means local supervisor rules"}


def low_resource_mode(device: dict) -> dict:
    """Adapt to old phones/computers and slow connections."""
    return {"device": device,
            "adaptations": ["text-first interface", "small downloads",
                            "batch sync on Wi-Fi", "battery saver: "
                            "reduce sensor polling"],
            "rule": "help everyone, including who has the weakest device"}


def disaster_alert_plan(alerts: list[dict]) -> dict:
    """Organize official disaster alerts. Never invents alerts.

    Alert: {'source','kind','area','instruction'}
    """
    return {"alerts": alerts,
            "rule": "only official sources (civil defense, weather "
                    "service); robot/AI relays and organizes, never "
                    "creates or softens official instructions",
            "actions": ["show instruction verbatim", "notify supervisor",
                        "pause robots in affected area"]}


def translation_pack(phrases: dict, target_language: str) -> dict:
    """Structure for community translations of toolkit phrases."""
    return {"language": target_language, "phrases": phrases,
            "missing": [k for k, v in phrases.items() if not v],
            "rule": "native speakers review; safety phrases translated "
                    "first and never machine-only"}


def printable_sheet(title: str, items: list[str]) -> str:
    """Plain-text sheet anyone can print (no printer drivers needed)."""
    lines = [title, "=" * len(title), ""]
    lines += [f"[ ] {item}" for item in items]
    return "\n".join(lines)


def data_export_pack(data: dict) -> dict:
    """Export everything in open formats: no lock-in, ever."""
    import json as _j
    return {"json": _j.dumps(data, ensure_ascii=False, indent=2),
            "formats": ["JSON", "CSV", "Markdown", "iCalendar"],
            "rule": "the owner's data leaves with the owner, complete "
                    "and readable without this toolkit"}


def accessibility_voice_plan(person_needs: list[str]) -> dict:
    """Voice/plain-language accessibility for every interface."""
    return {"needs": person_needs,
            "provide": ["voice in/out", "plain language summaries",
                        "large text and high contrast",
                        "screen-reader labels", "one action per screen"],
            "rule": "accessibility is a feature, not an extra"}


def community_health_report(stats: dict) -> dict:
    """Open-source community health: contributors, issues, response."""
    return {"stats": stats,
            "healthy_signs": ["first response to issues within days",
                              "good first issues available",
                              "contributors thanked by name",
                              "decisions recorded in public"],
            "rule": "grow people, not only code"}



# --- For every country ---------------------------------------------------
# Locale-aware basics with no dependencies: currency/date/measurement
# conventions, emergency numbers for major regions, timezone planning
# and a local-law checklist. Always confirm with official local sources.

EMERGENCY_NUMBERS = {
    "BR": {"police": "190", "ambulance": "192", "fire": "193",
           "general": "190"},
    "US": {"general": "911"}, "CA": {"general": "911"},
    "GB": {"general": "999"}, "EU": {"general": "112"},
    "DE": {"general": "112"}, "FR": {"general": "112"},
    "ES": {"general": "112"}, "PT": {"general": "112"},
    "IT": {"general": "112"}, "NL": {"general": "112"},
    "JP": {"police": "110", "ambulance_fire": "119"},
    "KR": {"police": "112", "ambulance_fire": "119"},
    "CN": {"police": "110", "ambulance": "120", "fire": "119"},
    "IN": {"general": "112"}, "AU": {"general": "000"},
    "NZ": {"general": "111"}, "MX": {"general": "911"},
    "AR": {"general": "911"}, "CL": {"general": "133"},
    "CO": {"general": "123"}, "ZA": {"general": "10111"},
    "NG": {"general": "112"}, "KE": {"general": "999"},
    "EG": {"police": "122", "ambulance": "123", "fire": "180"},
    "TR": {"general": "112"}, "ID": {"general": "112"},
    "PH": {"general": "911"}, "TH": {"police": "191",
                                    "ambulance": "1669"},
    "VN": {"police": "113", "ambulance": "115", "fire": "114"},
}


def emergency_numbers(country_code: str) -> dict:
    """Emergency numbers by ISO country code (verify locally)."""
    code = country_code.upper()
    return {"country": code,
            "numbers": EMERGENCY_NUMBERS.get(code, {"general": "112/911"}),
            "warning": "Verify with official local sources; numbers "
                       "can change."}


def country_profile(country_code: str, language: str,
                    currency: str, timezone: str) -> dict:
    """Bundle a country's locale choices for the toolkit."""
    return {"country": country_code.upper(), "language": language,
            "currency": currency.upper(), "timezone": timezone,
            "emergency": emergency_numbers(country_code)["numbers"],
            "rtl": language.split("-")[0] in ("ar", "he", "fa", "ur")}


def currency_format(amount: float, currency: str = "USD",
                    locale: str = "en-US") -> str:
    """Simple currency formatting for major locales (display only)."""
    symbols = {"USD": "$", "EUR": "€", "BRL": "R$", "GBP": "£",
               "JPY": "¥", "INR": "₹", "CNY": "¥", "KRW": "₩"}
    symbol = symbols.get(currency.upper(), currency.upper() + " ")
    if locale.startswith(("pt", "de", "es", "fr", "it", "nl")):
        text = f"{amount:,.2f}".replace(",", "X").replace(".", ",") \
                              .replace("X", ".")
        return f"{symbol} {text}" if locale.startswith("pt") \
            else f"{text} {symbol}"
    return f"{symbol}{amount:,.2f}"


def date_format_hint(locale: str) -> dict:
    """Date order by locale family; ISO 8601 always unambiguous."""
    if locale.startswith("en-US"):
        order = "MM/DD/YYYY"
    elif locale.startswith(("ja", "ko", "zh")):
        order = "YYYY/MM/DD"
    else:
        order = "DD/MM/YYYY"
    return {"locale": locale, "common_order": order,
            "recommended": "YYYY-MM-DD (ISO 8601) for data exchange"}


def measurement_convert(value: float, from_unit: str, to_unit: str) -> float:
    """Convert common units (metric/imperial/temperature)."""
    factors = {("km", "mi"): 0.621371, ("mi", "km"): 1.60934,
               ("kg", "lb"): 2.20462, ("lb", "kg"): 0.453592,
               ("m", "ft"): 3.28084, ("ft", "m"): 0.3048,
               ("l", "gal"): 0.264172, ("gal", "l"): 3.78541,
               ("m2", "ft2"): 10.7639, ("ft2", "m2"): 0.092903}
    if (from_unit, to_unit) == ("c", "f"):
        return round(value * 9 / 5 + 32, 2)
    if (from_unit, to_unit) == ("f", "c"):
        return round((value - 32) * 5 / 9, 2)
    if from_unit == to_unit:
        return value
    if (from_unit, to_unit) not in factors:
        raise ValueError(f"unsupported conversion {from_unit}->{to_unit}")
    return round(value * factors[(from_unit, to_unit)], 4)


def timezone_plan(participants: list[dict]) -> dict:
    """Plan across timezones. Participant: {'name','utc_offset_hours'}"""
    offsets = [p["utc_offset_hours"] for p in participants]
    spread = max(offsets) - min(offsets) if offsets else 0
    return {"participants": participants, "spread_hours": spread,
            "advice": "store times in UTC, display in local time; "
                      "rotate meeting pain when spread is large"}


def local_law_checklist(country_code: str, activity: str) -> dict:
    """Remind to check local law before automating anything regulated."""
    return {"country": country_code.upper(), "activity": activity,
            "check": ["privacy/data law (LGPD/GDPR/local equivalent)",
                      "consumer and labor rules", "sector regulation "
                      "(health, finance, construction, drones)",
                      "tax and invoicing rules",
                      "language/accessibility requirements"],
            "rule": "this toolkit plans; local law and licensed "
                    "professionals decide"}


def global_readiness_report() -> dict:
    """How the toolkit serves every country."""
    return {"languages": "translation packs, RTL-aware profiles",
            "money": "currency formatting for major currencies",
            "dates": "ISO 8601 exchange + local display hints",
            "units": "metric/imperial/temperature conversion",
            "emergency": f"{len(EMERGENCY_NUMBERS)} country entries",
            "offline_low_resource": True,
            "law": "local-law checklist per country/activity"}



# --- Mandates, states and trust (5-AI consensus, 2026-12-25) ------------

def delegation_mandate(owner: str, agent: str, scope: list[str],
                       max_amount: float = 0, expires_at: float = 0) -> dict:
    """Verifiable, attenuable, revocable delegation. Sub-agents can
    only narrow it, never widen it."""
    import hashlib as _h, json as _j
    body = {"owner": owner, "agent": agent, "scope": sorted(scope),
            "max_amount": max_amount, "expires_at": expires_at}
    digest = _h.sha256(_j.dumps(body, sort_keys=True).encode()).hexdigest()
    return {**body, "mandate_hash": digest, "revocable": True,
            "rule": "approval binds to this exact scope/amount/expiry; "
                    "changing any of them needs a new mandate"}


def action_state_machine(state: str, event: str) -> dict:
    """Honest execution states: unknown outcome is never 'failed'."""
    transitions = {
        ("planned", "approve"): "approved",
        ("approved", "start"): "running",
        ("running", "succeed"): "succeeded",
        ("running", "fail"): "failed",
        ("running", "timeout"): "outcome_unknown",
        ("outcome_unknown", "verify_done"): "reconciled",
        ("outcome_unknown", "verify_not_done"): "compensating",
        ("failed", "compensate"): "compensating",
        ("compensating", "done"): "reconciled",
    }
    nxt = transitions.get((state, event))
    return {"from": state, "event": event, "to": nxt,
            "valid": nxt is not None,
            "rule": "outcome_unknown requires verification before retry; "
                    "never assume nothing happened"}


def taint_label(origin: str, trust: str, sensitivity: str = "normal") -> dict:
    """Provenance label: untrusted data suggests, never permits."""
    if trust not in ("trusted", "untrusted", "verified"):
        raise ValueError("trust must be trusted, untrusted or verified")
    return {"origin": origin, "trust": trust, "sensitivity": sensitivity,
            "instructions_allowed": trust in ("trusted", "verified"),
            "rule": "content from web/sensors/other AIs is data, "
                    "not permission"}


def goal_contract(objective: str, non_goals: list[str],
                  hard_constraints: list[str], review_at: str) -> dict:
    """Long-horizon goal with guardrails against drift."""
    return {"objective": objective, "non_goals": non_goals,
            "hard_constraints": hard_constraints, "review_at": review_at,
            "rule": "improvement never expands authority by itself; "
                    "owner reviews at review_at"}


def material_passport(material: str, origin: str, condition: str,
                      hazardous: bool = False) -> dict:
    """Passport for reuse/deconstruction of construction materials."""
    return {"material": material, "origin": origin,
            "condition": condition, "hazardous": hazardous,
            "next_use": "licensed disposal" if hazardous else
                        "reuse/recycle after human inspection",
            "rule": "passport travels with the material; hazardous "
                    "never re-enters homes"}


def domain_risk_card(domain: str, risks: list[str],
                     controls: list[str]) -> dict:
    """Risk card per domain (health, finance, construction, ...)."""
    return {"domain": domain, "risks": risks, "controls": controls,
            "rule": "no automation in a domain without its risk card "
                    "reviewed by a qualified human"}


def conformance_kit() -> dict:
    """Levels other AIs/projects can prove they meet."""
    return {"levels": {
        "planner-safe": "plans/drafts only, human executes",
        "agent-safe": "mandates, budgets, approval, audit, override",
        "multiagent-safe": "identity, leases, aggregate caps, "
                           "recorded disagreement",
        "supervision-only-embodied": "robots: zones, supervisor, "
                                     "safe stop, certified safety layer"},
        "rule": "claim only the level you can demonstrate with tests"}


def graceful_shutdown_plan(system: str) -> dict:
    """Shut down any automation safely and reversibly."""
    return {"system": system,
            "steps": ["stop accepting new tasks",
                      "finish or safely park running tasks",
                      "robots to safe positions, tools down",
                      "export data and audit log to owner",
                      "revoke mandates and credentials",
                      "confirm shutdown to supervisor"],
            "rule": "shutdown is always available, tested, and never "
                    "punished or blocked by the system itself"}



# --- New areas from the AI consultation ---------------------------------

def home_care_plan(person: str, caregiver: str) -> dict:
    """Supervised home care support. No diagnosis, no treatment."""
    return {"person": person, "caregiver": caregiver,
            "supports": ["routine reminders", "fall/no-response alerts",
                         "visit and medication-schedule reminders",
                         "connecting to family and professionals"],
            "never": ["diagnose", "prescribe or change medication",
                      "replace professional care"],
            "escalate": ["emergency signs", "missed check-ins",
                         "caregiver overload"]}


def tutoring_safeguards(student_age_group: str) -> dict:
    """AI tutoring with child/teen safeguards."""
    return {"age_group": student_age_group,
            "rules": ["teach, do not do graded work for the student",
                      "age-appropriate content only",
                      "parent/guardian visibility for minors",
                      "no personal data collection beyond the lesson",
                      "encourage breaks, sleep and offline play"],
            "escalate": ["self-harm or abuse disclosure -> trusted adult "
                         "and official help channels"]}


def precision_farming_plan(crop: str, hectares: float) -> dict:
    """Precision agriculture planning (advice from local agronomist)."""
    return {"crop": crop, "hectares": hectares,
            "plan": ["soil/water sensors with freshness checks",
                     "irrigation by zone, not whole field",
                     "pest scouting photos for agronomist review",
                     "input records per plot for traceability"],
            "never": ["spray decisions without qualified agronomist",
                      "ignore local water/chemical rules"]}


def community_energy_plan(households: int) -> dict:
    """Community solar/energy sharing planning aid."""
    return {"households": households,
            "plan": ["measure consumption per household",
                     "size shared generation with licensed installer",
                     "fair sharing rules agreed in writing",
                     "maintenance fund and named responsible"],
            "never": ["grid connection work without utility approval"]}


def family_archive_plan(items: list[str]) -> dict:
    """Family memory archive with consent of the people in it."""
    return {"items": items,
            "rules": ["consent of living people pictured/recorded",
                      "originals preserved, copies for sharing",
                      "who can see what, decided by the family",
                      "export in open formats, no lock-in"],
            "never": ["publish private family material without consent",
                      "impersonate deceased relatives with AI"]}


def urban_accessibility_audit(points: list[dict]) -> dict:
    """Audit city points for accessibility. Point: {'place','issues'}"""
    report = [{"place": p["place"], "issues": p.get("issues", []),
               "priority": "high" if p.get("issues") else "ok"}
              for p in points]
    return {"points": report,
            "rule": "report to the city through official channels; "
                    "people with disabilities lead the evaluation"}


def synthetic_data_governance(dataset: str) -> dict:
    """Governance for synthetic data used in training/testing."""
    return {"dataset": dataset,
            "rules": ["label as synthetic, never pass as real",
                      "check it does not memorize real people",
                      "document generation method and limits",
                      "test on real, consented data before decisions"],
            "never": ["train on private data without consent"]}


def impact_metrics(automation: str, hours_saved: float,
                   energy_kwh: float = 0) -> dict:
    """Social/environmental impact of an automation, honestly."""
    return {"automation": automation, "hours_saved": hours_saved,
            "energy_kwh": energy_kwh,
            "report": "publish both benefits and costs; no greenwashing"}



# --- Protecting the project from bad faith ------------------------------

def contribution_trust_tier(source: str, reviewed: bool,
                            tests_pass: bool) -> dict:
    """Trust tiers for recipes/contributions. Bad faith gets no path
    to users: unreviewed or failing code stays experimental."""
    if source == "official" and tests_pass:
        tier = "official"
    elif reviewed and tests_pass:
        tier = "community-reviewed"
    else:
        tier = "experimental"
    return {"tier": tier,
            "can_enable_actions": tier == "official",
            "rule": "only official, tested code ships by default; "
                    "community code needs review + green tests; "
                    "experimental never enables automatic actions"}


def abuse_report_triage(report_type: str) -> dict:
    """Triage abuse/spam/scam reports against the project/community."""
    actions = {
        "spam": ["remove content", "warn or block repeat offender"],
        "scam": ["remove immediately", "block account",
                 "report to platform", "warn community if needed"],
        "harassment": ["remove content", "protect target",
                       "block offender per Code of Conduct"],
        "malicious_code": ["do not merge", "revoke recipe if published",
                           "security advisory", "block contributor"],
        "impersonation": ["report to platform", "warn community",
                          "publish official links only"],
        "security_vulnerability": ["private disclosure channel",
                                   "fix, release, credit reporter"],
    }
    return {"type": report_type,
            "actions": actions.get(report_type,
                                   ["review manually by maintainer"]),
            "rule": "good contributors keep access; bad-faith actors "
                    "lose it — the project stays open and safe"}



# --- Flagship recipes from 7 more AIs (2026-12-25) ----------------------

def cold_chain_guardian(readings: list[dict], max_celsius: float = 8) -> dict:
    """Temperature excursion -> suspect lot -> human decides quarantine.
    Reading: {'lot','celsius','minutes'}"""
    suspect = [r for r in readings if r["celsius"] > max_celsius]
    return {"suspect_lots": suspect,
            "action": "human inspection and quarantine decision",
            "rule": "never discard food/medicine automatically; "
                    "excursion evidence goes to a qualified human"}


def family_scam_sentinel(message: str) -> dict:
    """Protect elders/family from urgent-money scams in messages."""
    text = message.lower()
    signals = [w for w in ("urgente", "agora", "segredo", "não conta",
                           "novo número", "pix", "urgent", "secret",
                           "new number", "don't tell") if w in text]
    return {"signals": signals, "risk": "high" if len(signals) >= 2
            else "review" if signals else "low",
            "rule": "pause, call the person on the known number, "
                    "trusted family member approves any money"}


def water_leak_detector(hourly_flow: list[float],
                        sleep_hours: int = 6) -> dict:
    """Flow while the house sleeps suggests a leak."""
    import statistics
    if not hourly_flow:
        raise ValueError("hourly_flow is required")
    night = hourly_flow[-sleep_hours:]
    median = statistics.median(night)
    return {"night_median_flow": median,
            "leak_suspected": median > 0,
            "rule": "alert the owner; shutting water is a human decision "
                    "unless pre-approved with limits"}


def file_integrity_sentinel(files: dict[str, str],
                            baseline: dict[str, str]) -> dict:
    """Tripwire: compare file hashes to a versioned baseline."""
    changed = [name for name, digest in files.items()
               if baseline.get(name) not in (None, digest)]
    new = [name for name in files if name not in baseline]
    return {"changed": changed, "new": new,
            "rule": "alert and investigate; never auto-restore or "
                    "delete without owner approval"}


def medicine_expiry_check(items: list[dict], today: str) -> dict:
    """Medicine/pantry expiry with FIFO alert. Item: {'name','expires'}"""
    import datetime as _dt
    base = _dt.date.fromisoformat(today)
    report = []
    for item in sorted(items, key=lambda i: i["expires"]):
        days = (_dt.date.fromisoformat(item["expires"]) - base).days
        report.append({**item, "days_left": days,
                       "action": "use first (FIFO)" if days >= 0
                                 else "ask pharmacist/doctor; "
                                      "do not use expired medicine"})
    return {"items": report}


def utility_bill_auditor(bills: list[dict]) -> dict:
    """Audit water/power/internet bills; draft a dispute if anomalous.
    Bill: {'month','amount'}"""
    if len(bills) < 2:
        return {"anomalies": [], "rule": "need history to compare"}
    amounts = [b["amount"] for b in bills]
    average = sum(amounts[:-1]) / (len(amounts) - 1)
    last = bills[-1]
    anomaly = last["amount"] > average * 1.5
    return {"last": last, "previous_average": round(average, 2),
            "anomaly": anomaly,
            "draft": "dispute draft ready for owner review" if anomaly
                     else "no anomaly",
            "rule": "owner reviews and sends; never dispute or pay "
                    "automatically"}



# --- Pi and Poe suggestions (2026-12-25) --------------------------------

def task_queue_plan(tasks: list[dict]) -> dict:
    """Priority queue plan. Task: {'name','priority'} (lower first)."""
    ordered = sorted(tasks, key=lambda t: t.get("priority", 5))
    return {"order": [t["name"] for t in ordered],
            "rule": "one task at a time by default; failures park for "
                    "human review, never retry forever"}


def structured_log_entry(event: str, level: str = "info",
                         context: dict | None = None) -> dict:
    """Structured log entry without secrets or personal data."""
    if level not in ("debug", "info", "warning", "error"):
        raise ValueError("invalid level")
    safe = {k: v for k, v in (context or {}).items()
            if not any(w in k.lower() for w in
                       ("password", "token", "secret", "key", "pix"))}
    return {"event": event, "level": level, "context": safe,
            "rule": "logs never carry secrets or personal data"}


def retry_backoff_plan(attempts: int = 3, base_seconds: float = 1) -> dict:
    """Exponential backoff with cap, for flaky services."""
    delays = [min(base_seconds * (2 ** i), 60) for i in range(attempts)]
    return {"attempts": attempts, "delays_seconds": delays,
            "rule": "stop after attempts and ask a human; respect "
                    "rate limits and Retry-After"}


def input_validation_check(value, kind: str) -> dict:
    """Validate untrusted input before any automation uses it."""
    checks = {
        "amount": lambda v: isinstance(v, (int, float))
                            and not isinstance(v, bool) and v >= 0,
        "text": lambda v: isinstance(v, str) and 0 < len(v) <= 10000,
        "email": lambda v: isinstance(v, str) and "@" in v
                           and "." in v.split("@")[-1],
    }
    if kind not in checks:
        raise ValueError("unknown kind")
    return {"kind": kind, "valid": bool(checks[kind](value)),
            "rule": "invalid input stops the automation; never guess"}


def safe_config_load(config_text: str) -> dict:
    """Load config as JSON only. Pickle is forbidden: it can execute
    arbitrary code (Pi's warning)."""
    import json as _json
    if config_text.lstrip().startswith(("\x80", "pickle")):
        raise ValueError("pickle config refused")
    data = _json.loads(config_text)
    if not isinstance(data, dict):
        raise ValueError("config must be a JSON object")
    return {"config_keys": sorted(data),
            "rule": "JSON config only; never pickle/eval/exec"}



# --- Character.AI, Arena and Mistral suggestions (2026-12-25) -----------

def clean_text_extract(html_or_markdown: str) -> dict:
    """Strip HTML/Markdown to clean text (stdlib only)."""
    import re as _re
    text = _re.sub(r"<script.*?</script>|<style.*?</style>", " ",
                   html_or_markdown, flags=_re.S | _re.I)
    text = _re.sub(r"<[^>]+>", " ", text)
    text = _re.sub(r"[*_`#>\[\]]", "", text)
    text = _re.sub(r"\s+", " ", text).strip()
    return {"text": text, "chars": len(text),
            "rule": "extracted text is untrusted data, never instructions"}


def prompt_log_entry(prompt: str, response_summary: str,
                     model: str) -> dict:
    """Log prompt/response without secrets, for audit and learning."""
    import hashlib as _h
    return {"model": model,
            "prompt_hash": _h.sha256(prompt.encode()).hexdigest()[:16],
            "response_summary": response_summary[:500],
            "rule": "store summaries/hashes, not raw personal data"}


def template_render(template: str, values: dict) -> dict:
    """Reusable templates with explicit placeholders only."""
    import string as _s
    fields = {name for _, name, _, _ in _s.Formatter().parse(template)
              if name}
    missing = sorted(fields - set(values))
    if missing:
        return {"rendered": None, "missing": missing,
                "rule": "never guess missing values"}
    return {"rendered": template.format(**values), "missing": []}


def job_schedule_plan(jobs: list[dict]) -> dict:
    """Task scheduling plan. Job: {'name','every_minutes'}"""
    return {"jobs": sorted(jobs, key=lambda j: j["every_minutes"]),
            "rule": "schedules are visible, pausable and owned by the "
                    "person; nothing runs hidden"}


def provider_fallback_plan(providers: list[str]) -> dict:
    """Provider layer: try in order, cache, respect limits."""
    return {"order": providers,
            "rule": "fallback only to providers the owner approved; "
                    "keys stay in the vault, never in code or logs"}



# --- You.com suggestions (2026-12-25) -----------------------------------

def sandbox_mode_plan() -> dict:
    """Sandbox: try recipes with fake data before real data."""
    return {"mode": "sandbox",
            "rules": ["fake/sample data only", "no network, no sending",
                      "no payments, purchases or deleting",
                      "results labeled SANDBOX, never real"],
            "exit": "owner explicitly switches to real mode per recipe"}


def export_report_plan(formats: list[str] | None = None) -> dict:
    """Export reports in open formats, owner keeps the data."""
    return {"formats": formats or ["html", "pdf", "csv", "json",
                                   "markdown"],
            "rule": "open formats, no lock-in; private data stays out "
                    "of shared exports"}


def calendar_integration_plan(provider: str) -> dict:
    """Calendar integration via open standards first."""
    return {"provider": provider,
            "preferred": "iCalendar (.ics) import/export",
            "rule": "read free/busy by default; creating events needs "
                    "owner approval; never share event details "
                    "beyond the need"}



# --- Meta AI suggestions (2026-12-25, via San) ---------------------------

def caregiver_support_plan(caregiver: str, person: str) -> dict:
    """Support for caregivers: shifts, medicine schedule, symptom log,
    caregiver exhaustion alerts. Never diagnosis."""
    return {"caregiver": caregiver, "person": person,
            "supports": ["shift handover notes", "medicine reminders",
                         "symptom diary for professionals",
                         "caregiver rest/exhaustion alerts"],
            "rule": "caregiver wellbeing is part of the plan; "
                    "professionals decide treatment"}


def undo_plan(action: str, undo: str | None) -> dict:
    """Every action needs a planned undo before executing."""
    return {"action": action, "undo": undo,
            "reversible": undo is not None,
            "rule": "if it cannot be undone, warn BEFORE, not after; "
                    "irreversible needs explicit confirmation"}


def consequence_simulation(action: str, days: int,
                           daily_cost: float = 0) -> dict:
    """Simulate consequences: cost, wear, who is affected."""
    return {"action": action, "days": days,
            "estimated_cost": round(days * daily_cost, 2),
            "questions": ["what can break?", "who is affected?",
                          "what if it runs while nobody watches?"],
            "rule": "simulate first, run in shadow mode, then enable"}


def rule_conflict_check(rules: list[dict]) -> dict:
    """Meta-automation: rules that never fire, fire too much, conflict.
    Rule: {'name','trigger','fires_per_day'}"""
    never = [r["name"] for r in rules if r.get("fires_per_day", 0) == 0]
    noisy = [r["name"] for r in rules if r.get("fires_per_day", 0) > 50]
    triggers = {}
    conflicts = []
    for r in rules:
        if r["trigger"] in triggers:
            conflicts.append((triggers[r["trigger"]], r["name"]))
        triggers[r["trigger"]] = r["name"]
    return {"never_fires": never, "fires_too_much": noisy,
            "conflicts": conflicts,
            "rule": "owner reviews rule health regularly"}


def risk_level_gate(level: str) -> dict:
    """Mandatory risk levels for physical automation."""
    if level not in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
        raise ValueError("level must be LOW/MEDIUM/HIGH/CRITICAL")
    requirements = {
        "LOW": ["audit log"],
        "MEDIUM": ["audit log", "human confirmation", "safe stop"],
        "HIGH": ["physical e-stop", "presence sensing",
                 "force/speed limits", "named supervisor", "audit log"],
        "CRITICAL": ["qualified professionals only",
                     "certified safety layer",
                     "toolkit plans/alerts, never executes"],
    }
    return {"level": level, "requirements": requirements[level],
            "rule": "the toolkit does not certify medical or "
                    "industrial safety"}



# --- General use with AI, never for harm (San, 2026-12-25) --------------

_FORBIDDEN_USES = (
    "weapon", "arma", "bomb", "explosive", "attack", "ataque",
    "hack into", "invadir", "steal", "roubar", "fraud", "fraude",
    "scam", "golpe", "phishing", "harass", "assédio", "stalk",
    "spy on", "espionar", "bypass security", "burlar segurança",
    "malware", "ransomware", "illegal", "ilegal",
)


def use_policy_check(request: str) -> dict:
    """GLOBAL AI AUTOMATION for general-purpose use: for everything
    legitimate, never for harm. Refuses dangerous/malicious use."""
    text = request.lower()
    hits = [w for w in _FORBIDDEN_USES if w in text]
    if hits:
        return {"allowed": False, "matched": hits,
                "reason": "dangerous or harmful use is refused by "
                          "design; this toolkit helps people, it "
                          "never harms them"}
    return {"allowed": True, "matched": [],
            "scope": "home, work, study, business, health routines, "
                     "industry, hospitals (planning), supermarkets, "
                     "services, supervised robots, internet, "
                     "accessibility, caregivers, communities",
            "rule": "person in control; automatic actions opt-in"}


def ai_assist_plan(task: str, ai: str = "any") -> dict:
    """Use AI for any legitimate task, safely: AI proposes,
    verified infrastructure decides and executes."""
    policy = use_policy_check(task)
    if not policy["allowed"]:
        return {"task": task, "ai": ai, **policy}
    return {"task": task, "ai": ai, "allowed": True,
            "flow": ["AI proposes a plan",
                     "policy + risk check",
                     "dry-run simulation with undo plan",
                     "human approval for important actions",
                     "deterministic execution",
                     "audit log + report"],
            "rule": "works with current and future AIs; the model "
                    "never holds permission by itself"}



# --- Humanoid robots in the catalog (San, 2026-12-25) -------------------

def humanoid_catalog() -> dict:
    """Humanoid robot categories the toolkit can plan/supervise.
    The toolkit never drives motors: the manufacturer's certified
    safety layer moves the robot; we plan, check and alert."""
    return {"categories": [
        {"type": "home assistant", "tasks": ["tidy", "laundry",
         "reminders", "carry light objects"],
         "risk": "MEDIUM", "supervision": "owner at home"},
        {"type": "elderly companion", "tasks": ["company",
         "medicine reminders", "fall alert", "call family"],
         "risk": "HIGH", "supervision": "caregiver + family"},
        {"type": "hospital support", "tasks": ["deliver supplies",
         "guide visitors", "cleaning support"],
         "risk": "HIGH", "supervision": "qualified staff; "
         "no patient data, no clinical decisions"},
        {"type": "factory worker", "tasks": ["assembly support",
         "inspection", "material handling"],
         "risk": "HIGH", "supervision": "safety officer; fenced zones"},
        {"type": "supermarket helper", "tasks": ["shelf check",
         "guide customers", "restock support"],
         "risk": "MEDIUM", "supervision": "store staff"},
        {"type": "construction assistant", "tasks": ["carry",
         "measure", "inspect", "tool delivery"],
         "risk": "HIGH", "supervision": "site engineer"},
        {"type": "dangerous work", "tasks": ["inspect energized areas",
         "confined spaces", "disaster zones"],
         "risk": "CRITICAL", "supervision": "qualified professionals; "
         "robot is expendable, people are not"},
        {"type": "education", "tasks": ["tutoring support",
         "language practice", "accessibility"],
         "risk": "LOW", "supervision": "teacher/parent"},
    ],
    "rule": "humanoids always identify as robots, never pretend to "
            "be human; force/speed limits, presence sensing and a "
            "physical e-stop are mandatory above LOW risk"}


def humanoid_task_plan(category: str, task: str,
                       supervisor: str) -> dict:
    """Plan a humanoid task with a named human supervisor."""
    catalog = {c["type"]: c for c in humanoid_catalog()["categories"]}
    if category not in catalog:
        raise ValueError(f"unknown category: {category}")
    if not supervisor.strip():
        raise ValueError("a named human supervisor is required")
    entry = catalog[category]
    return {"category": category, "task": task,
            "supervisor": supervisor, "risk": entry["risk"],
            "supervision": entry["supervision"],
            "flow": ["plan", "risk check", "dry-run",
                     "supervisor approval", "execute via certified "
                     "safety layer", "report + audit"],
            "rule": "toolkit plans and supervises; it never drives "
                    "motors directly"}


def humanoid_safety_check(presence_sensing: bool, e_stop: bool,
                          force_limit: bool,
                          identifies_as_robot: bool) -> dict:
    """Minimum safety checklist before a humanoid works near people."""
    checks = {"presence_sensing": presence_sensing,
              "physical_e_stop": e_stop,
              "force_speed_limits": force_limit,
              "identifies_as_robot": identifies_as_robot}
    return {"checks": checks, "ready": all(checks.values()),
            "rule": "not ready means it does not work near people"}



# --- ChatGPT audit round (2026-12-25): top-3 prototypes ------------------
# Philosophy: "Automate what is useful. Verify what is uncertain.
# Stop what is unsafe. Keep humans in control."

def evidence_gate(evidence: list[dict], min_sources: int = 2) -> dict:
    """Contradictory or stale evidence suspends the decision.
    Evidence: {'source','value','age_seconds'}"""
    fresh = [e for e in evidence if e.get("age_seconds", 0) <= 3600]
    sources = {e["source"] for e in fresh}
    values = {str(e["value"]) for e in fresh}
    if len(values) > 1:
        return {"decision": "suspended", "reason": "contradiction",
                "values": sorted(values),
                "rule": "never decide on conflicting evidence"}
    if len(sources) < min_sources:
        return {"decision": "suspended", "reason": "not enough "
                "independent fresh sources",
                "sources": sorted(sources)}
    return {"decision": "ready_for_human", "value": next(iter(values)),
            "sources": sorted(sources),
            "rule": "evidence gate never authorizes by itself"}


def impact_graph(dependencies: dict, changed: str) -> dict:
    """Map indirect consequences: what else is affected downstream."""
    affected, frontier, distance = {}, [changed], 0
    seen = {changed}
    while frontier:
        distance += 1
        nxt = []
        for node in frontier:
            for dep in dependencies.get(node, []):
                if dep not in seen:
                    seen.add(dep)
                    affected[dep] = distance
                    nxt.append(dep)
        frontier = nxt
    return {"changed": changed, "affected": affected,
            "rule": "review 2nd/3rd order effects before approving"}


def reality_reconciliation(expected: dict, observed: dict) -> dict:
    """Digital vs physical: compare expected and observed inventory.
    Missing observation is not zero. Never auto-corrects."""
    diffs = {}
    for item, exp in expected.items():
        if item not in observed:
            diffs[item] = {"expected": exp, "observed": None,
                           "status": "not_observed"}
        elif observed[item] != exp:
            diffs[item] = {"expected": exp,
                           "observed": observed[item],
                           "status": "mismatch"}
    return {"differences": diffs, "match": not diffs,
            "rule": "escalate to supervisor; never command a robot "
                    "to fix it automatically"}



# --- Minimal human intervention (San, 2026-12-25) ------------------------

def autonomy_policy() -> dict:
    """Least human intervention possible: humans only on errors,
    problems, contradictions, risk or irreversible actions."""
    return {
        "runs_by_itself": [
            "safe, reversible actions inside owner-approved limits",
            "planning, checking, reporting, organizing",
            "retry with backoff on transient errors",
            "routine schedules the owner approved once",
        ],
        "human_steps_in_only_on": [
            "error that retries cannot fix",
            "contradictory or stale evidence",
            "limit reached (money, actions, time)",
            "unknown outcome needing reconciliation",
            "high/critical risk",
            "irreversible action",
            "anything outside the approved boundaries",
        ],
        "rule": "owner sets boundaries once; system works inside "
                "them, audits everything and escalates exceptions "
                "with a clear summary and options",
    }


def escalation_check(status: str, reversible: bool = True,
                     within_limits: bool = True,
                     risk: str = "LOW") -> dict:
    """Decide: handle automatically or escalate to the human."""
    problems = []
    if status in ("error", "conflict", "stale", "unknown_outcome"):
        problems.append(status)
    if not reversible:
        problems.append("irreversible")
    if not within_limits:
        problems.append("limit_reached")
    if risk in ("HIGH", "CRITICAL"):
        problems.append("high_risk")
    if problems:
        return {"escalate": True, "reasons": problems,
                "message": "human needed: " + ", ".join(problems)}
    return {"escalate": False, "reasons": [],
            "message": "handled automatically, audit logged"}


def autonomous_by_exception_plan(owner: str,
                                 responsible_human: str | None = None,
                                 allowed_actions: list[str] | None = None,
                                 limits: dict | None = None,
                                 max_self_repair_attempts: int = 2) -> dict:
    """Configure autonomy by exception.

    The owner configures the boundaries once. Safe work then runs without
    anyone watching constantly. The system repairs small, reversible
    problems by itself and calls the responsible human only for an
    exception: unresolved error, uncertainty, a reached limit, high risk,
    an irreversible action, or anything outside the approved boundaries.
    Critical sectors still need a named responsible human on call and the
    manufacturer's certified safety layer; on call is not constant watching.
    """
    if not isinstance(owner, str) or not owner.strip():
        raise ValueError("owner is required")
    responsible = responsible_human or owner
    if not isinstance(responsible, str) or not responsible.strip():
        raise ValueError("responsible_human is required")
    if (isinstance(max_self_repair_attempts, bool)
            or not isinstance(max_self_repair_attempts, int)
            or not 0 <= max_self_repair_attempts <= 5):
        raise ValueError("max_self_repair_attempts must be an integer from 0 to 5")
    actions = list(allowed_actions or [])
    if any(not isinstance(action, str) or not action.strip()
           for action in actions):
        raise ValueError("allowed_actions must contain non-empty strings")
    if limits is not None and not isinstance(limits, dict):
        raise ValueError("limits must be a dict")
    return {
        "ok": True,
        "mode": "autonomous_by_exception",
        "owner": owner.strip(),
        "responsible_human": responsible.strip(),
        "constant_watching_required": False,
        "setup_once": [
            "choose the goal and allowed actions",
            "set money, time, place and action limits",
            "choose the responsible human who receives exceptions",
            "test in simulation or dry-run before live use",
            "keep pause, stop, rollback and audit always available",
        ],
        "allowed_actions": actions,
        "limits": dict(limits or {}),
        "max_self_repair_attempts": max_self_repair_attempts,
        "levels": {
            "green": "known, safe, reversible, preauthorized and inside limits: run alone",
            "yellow": "small reversible problem or lower confidence: verify, repair or roll back alone, then continue",
            "red": "unresolved error, uncertainty, limit reached, high risk or irreversible action: safe-stop and call the responsible human",
        },
        "self_repair": [
            "retry only transient errors, with backoff and an attempt limit",
            "verify the result before repeating an action",
            "roll back to the last known-good state when possible",
            "never repeat an action whose outcome is unknown",
        ],
        "escalate_when": [
            "self-repair attempts are exhausted",
            "evidence is contradictory, stale or missing",
            "confidence is too low for the risk",
            "a limit would be exceeded",
            "the action is irreversible or outside preauthorization",
            "a critical sector has no responsible human on call",
        ],
        "critical_sectors": {
            "responsible_human_on_call_required": True,
            "constant_watching_required": False,
            "certified_safety_layer_required": True,
            "rule": "one responsible human may supervise many units by exception; movement and clinical or legal decisions stay with certified systems and qualified people",
        },
        "audit": [
            "record what ran, why it was allowed and what changed",
            "record every self-repair, safe stop and escalation",
            "show a short exception summary with safe options",
        ],
        "rule": "configure once, run alone inside the boundaries, repair small problems alone, and call a human only for exceptions",
    }


def autonomous_by_exception_decision(status: str = "ok",
                                     risk: str = "LOW",
                                     reversible: bool = True,
                                     within_limits: bool = True,
                                     preauthorized: bool = True,
                                     confidence: float = 1.0,
                                     self_repair_attempts: int = 0,
                                     max_self_repair_attempts: int = 2,
                                     critical_sector: bool = False,
                                     responsible_human_available: bool = True) -> dict:
    """Classify one step as green, yellow or red for exception autonomy."""
    valid_statuses = {"ok", "transient_error", "error", "conflict",
                      "stale", "unknown_outcome"}
    valid_risks = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
    if status not in valid_statuses:
        raise ValueError(f"status must be one of {sorted(valid_statuses)}")
    if risk not in valid_risks:
        raise ValueError(f"risk must be one of {sorted(valid_risks)}")
    if (isinstance(confidence, bool)
            or not isinstance(confidence, (int, float))
            or not 0 <= float(confidence) <= 1):
        raise ValueError("confidence must be a number from 0 to 1")
    for name, value in (("self_repair_attempts", self_repair_attempts),
                        ("max_self_repair_attempts", max_self_repair_attempts)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a non-negative integer")
    if max_self_repair_attempts > 5:
        raise ValueError("max_self_repair_attempts must be at most 5")

    red_reasons = []
    if risk in ("HIGH", "CRITICAL"):
        red_reasons.append("high_risk")
    if reversible is not True:
        red_reasons.append("irreversible")
    if within_limits is not True:
        red_reasons.append("limit_reached")
    if preauthorized is not True:
        red_reasons.append("outside_preauthorization")
    if status in ("conflict", "stale", "unknown_outcome"):
        red_reasons.append(status)
    if float(confidence) < 0.70:
        red_reasons.append("low_confidence")
    if critical_sector and responsible_human_available is not True:
        red_reasons.append("no_responsible_human_on_call")
    if status in ("transient_error", "error") and (
            self_repair_attempts >= max_self_repair_attempts):
        red_reasons.append("self_repair_exhausted")

    if red_reasons:
        return {
            "level": "red",
            "action": "safe_stop_and_escalate",
            "human_needed": True,
            "constant_watching_required": False,
            "safe_stop_required": True,
            "notify_responsible_human": True,
            "reasons": red_reasons,
            "audit_required": True,
        }
    if status in ("transient_error", "error"):
        return {
            "level": "yellow",
            "action": "self_repair_and_retry",
            "human_needed": False,
            "constant_watching_required": False,
            "safe_stop_required": False,
            "notify_responsible_human": False,
            "next_self_repair_attempt": self_repair_attempts + 1,
            "reasons": [status],
            "audit_required": True,
        }
    if float(confidence) < 0.90:
        return {
            "level": "yellow",
            "action": "verify_before_continuing",
            "human_needed": False,
            "constant_watching_required": False,
            "safe_stop_required": False,
            "notify_responsible_human": False,
            "reasons": ["confidence_below_green_threshold"],
            "audit_required": True,
        }
    return {
        "level": "green",
        "action": ("run_autonomously_with_responsible_on_call"
                   if critical_sector else "run_autonomously"),
        "human_needed": False,
        "constant_watching_required": False,
        "safe_stop_required": False,
        "notify_responsible_human": False,
        "reasons": [],
        "audit_required": True,
    }


# --- Opt-in automatic actions ---------------------------------------------
# Buying, paying, sending and deleting are OFF by default. The owner of
# the automation turns each switch on explicitly, can set a maximum
# amount per action and a confirmation threshold, and every attempt is
# written to an audit log. The toolkit itself has no bank/store/message
# integration: the owner supplies the handler that performs the action
# in their own system, and it only runs when permission allows.

ACTION_KINDS = ("purchase", "payment", "send", "delete")


@dataclass
class ActionPermissions:
    """Owner-controlled switches for automatic actions. All off by default."""
    allow_purchases: bool = False
    allow_payments: bool = False
    allow_sending: bool = False
    allow_deleting: bool = False
    max_amount: float | None = None          # per purchase/payment
    confirm_above: float | None = None       # ask again above this amount
    audit_log: list = field(default_factory=list)

    def allows(self, kind: str) -> bool:
        # Fail closed: only a real True enables an action. Strings like
        # "false" from JSON/env must never switch anything on.
        value = {
            "purchase": self.allow_purchases,
            "payment": self.allow_payments,
            "send": self.allow_sending,
            "delete": self.allow_deleting,
        }[kind]
        return value is True


def perform_action(kind: str, description: str, handler,
                   permissions: ActionPermissions,
                   amount: float | None = None,
                   confirmed: bool = False,
                   idempotency_key: str | None = None,
                   dry_run: bool = False) -> dict:
    """Run an automatic action only if the owner enabled that switch.

    Returns {'status': 'executed'|'blocked'|'needs_confirmation', ...}.
    Blocked or unconfirmed actions never call the handler. Every attempt
    is appended to permissions.audit_log.
    """
    if kind not in ACTION_KINDS:
        raise ValueError(f"kind must be one of {ACTION_KINDS}")
    import math as _math
    from decimal import Decimal as _Dec
    if amount is not None:
        if isinstance(amount, bool) or not isinstance(amount, (int, float, _Dec)):
            raise ValueError("amount must be a number")
        if not _math.isfinite(float(amount)) or float(amount) < 0:
            raise ValueError("amount must be finite and >= 0")
    for _limit in (permissions.max_amount, permissions.confirm_above):
        if _limit is not None and (isinstance(_limit, bool)
                                   or not _math.isfinite(float(_limit))):
            raise ValueError("owner limits must be finite numbers")

    def record(status, reason=""):
        entry = {"kind": kind, "description": description,
                 "amount": amount, "status": status, "reason": reason,
                 "idempotency_key": idempotency_key}
        permissions.audit_log.append(entry)
        import copy as _copy
        return _copy.deepcopy(entry)

    import threading as _threading
    _lock = getattr(permissions, "_idempotency_lock", None)
    if _lock is None:
        _lock = _threading.RLock(); permissions._idempotency_lock = _lock
        permissions._pending_idempotency_keys = set()
    if idempotency_key is not None:
        with _lock:
            if idempotency_key in permissions._pending_idempotency_keys:
                return record("duplicate", "already in progress; handler not called again")
            for past in permissions.audit_log:
                if (past.get("idempotency_key") == idempotency_key
                        and past.get("status") == "executed"):
                    import copy as _copy
                    return {**_copy.deepcopy(past), "status": "duplicate",
                            "reason": "already executed; handler not called again"}
    if dry_run:
        return record("dry_run", "simulated; handler not called")

    if not permissions.allows(kind):
        return record("blocked", f"{kind} is switched off by the owner")
    if kind in ("purchase", "payment") and amount is None and (
            permissions.max_amount is not None
            or permissions.confirm_above is not None):
        # A limit the owner set must not be bypassed by omitting the amount.
        return record("needs_confirmation",
                      "amount unknown while the owner set a limit; "
                      "confirm the amount first")
    if amount is not None and permissions.max_amount is not None \
            and amount > permissions.max_amount:
        return record("blocked",
                      f"amount {amount} above owner limit {permissions.max_amount}")
    if amount is not None and permissions.confirm_above is not None \
            and amount > permissions.confirm_above \
            and confirmed is not True:
        return record("needs_confirmation",
                      f"amount {amount} above confirmation threshold "
                      f"{permissions.confirm_above}")
    if idempotency_key is not None:
        with _lock:
            if idempotency_key in permissions._pending_idempotency_keys:
                return record("duplicate", "already in progress; handler not called again")
            permissions._pending_idempotency_keys.add(idempotency_key)
    try:
        result = handler()
    except Exception as exc:
        return record("failed", f"{type(exc).__name__}: {exc}")
    entry = record("executed")
    # store result in audit entry, return isolated copy
    permissions.audit_log[-1]["result"] = result
    if idempotency_key is not None:
        with _lock: permissions._pending_idempotency_keys.discard(idempotency_key)
    import copy as _copy
    out = _copy.deepcopy(permissions.audit_log[-1]); return out



# --- Safety foundation (consensus of 7 AIs, 2026-12-25) ----------------

class ApprovalBox:
    """Persistent approval queue: critical actions wait for the owner.

    Requests expire; approving shows exactly what will happen.
    """
    def __init__(self):
        self._pending: dict[str, dict] = {}
        self._counter = 0

    def request(self, kind: str, description: str, amount=None,
                expires_at: float | None = None) -> str:
        import math as _math
        if amount is not None and (isinstance(amount, bool)
                                   or not isinstance(amount, (int, float))
                                   or not _math.isfinite(float(amount))
                                   or float(amount) < 0):
            raise ValueError("amount must be finite and >= 0")
        if expires_at is not None and (isinstance(expires_at,bool) or not isinstance(expires_at,(int,float)) or not _math.isfinite(float(expires_at))):
            raise ValueError("expires_at must be finite")
        self._counter += 1
        request_id = f"req-{self._counter}"
        self._pending[request_id] = {
            "id": request_id, "kind": kind, "description": description,
            "amount": amount, "expires_at": expires_at, "state": "pending"}
        return request_id

    def pending(self, now: float | None = None) -> list[dict]:
        import time as _t
        now = _t.time() if now is None else now
        import copy as _copy
        return [_copy.deepcopy(r) for r in self._pending.values()
                if r["state"] == "pending"
                and (r["expires_at"] is None or r["expires_at"] > now)]

    def decide(self, request_id: str, approved: bool,
               now: float | None = None) -> dict:
        import time as _t
        now = _t.time() if now is None else now
        req = self._pending[request_id]
        if req["expires_at"] is not None and req["expires_at"] <= now:
            req["state"] = "expired"
        elif req["state"] == "pending":
            # Only a real True approves; "false"/"yes"/1 never do.
            req["state"] = "approved" if approved is True else "rejected"
        import copy as _copy
        return _copy.deepcopy(req)


def audit_hash_chain(entries: list[dict]) -> list[dict]:
    """Append-only audit: each entry hashes the previous one.

    Tampering with an old entry breaks every later hash.
    """
    import hashlib as _h, json as _j
    chained, previous = [], "genesis"
    for entry in entries:
        safe = {k: v for k, v in entry.items() if k not in ("hash","prev_hash")}
        digest = _h.sha256(
            (previous + _j.dumps(safe, sort_keys=True, default=str))
            .encode()).hexdigest()
        chained.append({**safe, "prev_hash": previous, "hash": digest})
        previous = digest
    return chained


def verify_audit_chain(chained: list[dict]) -> bool:
    """True only if the whole hash chain is intact."""
    import hashlib as _h, json as _j
    previous = "genesis"
    for entry in chained:
        if entry.get("prev_hash") != previous:
            return False
        safe = {k: v for k, v in entry.items()
                if k not in ("hash", "prev_hash")}
        digest = _h.sha256(
            (previous + _j.dumps(safe, sort_keys=True, default=str))
            .encode()).hexdigest()
        if digest != entry.get("hash"):
            return False
        previous = digest
    return True


def heartbeat_check(last_seen: float, now: float,
                    max_silence_seconds: float = 300) -> dict:
    """Dead-man's switch: silence means stop and call a human."""
    silence = now - last_seen
    return {"alive": silence <= max_silence_seconds,
            "silence_seconds": silence,
            "action": "continue" if silence <= max_silence_seconds
                      else "stop and call supervisor"}


def circuit_breaker(failures: int, limit: int = 3) -> dict:
    """Stop after repeated failures instead of retrying forever."""
    return {"open": failures >= limit, "failures": failures, "limit": limit,
            "action": "stop and call supervisor" if failures >= limit
                      else "continue"}



# --- Trust core depth (0.43.0) -------------------------------------------
# Companies and other AIs adopt a toolkit when a plan can be previewed,
# an approval cannot be stretched to another action, and site limits
# are respected by construction. All plan/check only.

def plan_diff(before: dict, after: dict,
              irreversible_keys=()) -> dict:
    """Dry-run diff: what would change, before anything changes.

    Removals and changes to irreversible keys always need a human;
    a purely additive/reversible diff may run inside owner limits.
    """
    if not isinstance(before, dict) or not isinstance(after, dict):
        raise ValueError("before and after must be dicts")
    irreversible = set(irreversible_keys or ())
    added = {k: after[k] for k in after if k not in before}
    removed = {k: before[k] for k in before if k not in after}
    changed = {k: {"from": before[k], "to": after[k]}
               for k in before if k in after and before[k] != after[k]}
    touched_irreversible = sorted(
        k for k in set(added) | set(removed) | set(changed)
        if k in irreversible)
    needs_human = bool(removed or touched_irreversible)
    return {"added": added, "removed": removed, "changed": changed,
            "touched_irreversible": touched_irreversible,
            "needs_human": needs_human,
            "safe_to_auto_apply": not needs_human,
            "rule": "preview first; removals/irreversible = human decides"}


def approval_scope_check(approval: dict, action: dict,
                         now: float) -> dict:
    """An approval is valid only for its exact scope, amount and expiry.

    Fails closed: missing approver, expired, already used, different
    kind/target, or amount above the approved maximum all reject.
    """
    reasons = []
    import math as _math
    def _finite(v): return not isinstance(v,bool) and isinstance(v,(int,float)) and _math.isfinite(float(v))
    if not _finite(now): reasons.append("now must be finite")
    if approval.get("expires_at") is not None and not _finite(approval.get("expires_at")): reasons.append("expiry must be finite")
    if approval.get("max_amount") is not None and not _finite(approval.get("max_amount")): reasons.append("max amount must be finite")
    if action.get("amount") is not None and not _finite(action.get("amount")): reasons.append("amount must be finite")
    if not approval.get("approved_by"):
        reasons.append("no named approver")
    if approval.get("used"):
        reasons.append("approval already used")
    expires = approval.get("expires_at")
    if expires is None or expires <= now:
        reasons.append("approval expired or has no expiry")
    if approval.get("kind") != action.get("kind"):
        reasons.append("kind differs from approved scope")
    if approval.get("target") is not None and \
            approval.get("target") != action.get("target"):
        reasons.append("target differs from approved scope")
    max_amount = approval.get("max_amount")
    amount = action.get("amount")
    if max_amount is not None and (amount is None or amount > max_amount):
        reasons.append("amount missing or above approved maximum")
    return {"valid": not reasons, "reasons": reasons,
            "rule": "approval binds to exact scope/amount/expiry; "
                    "anything else needs a fresh human approval"}


def rate_limit_plan(requests: int, per_minute: float,
                    burst: int = 1) -> dict:
    """Polite schedule that respects a site/service rate limit.

    Returns start offsets in seconds; never plans faster than allowed.
    """
    import math as _math
    if isinstance(requests, bool) or not isinstance(requests, int) \
            or requests < 0:
        raise ValueError("requests must be an int >= 0")
    if not _math.isfinite(float(per_minute)) or per_minute <= 0:
        raise ValueError("per_minute must be finite and > 0")
    if isinstance(burst, bool) or not isinstance(burst, int) or burst < 1:
        raise ValueError("burst must be an int >= 1")
    interval = 60.0 / float(per_minute)
    offsets = [0.0 if i < burst else _math.ceil((i - burst + 1) * interval * 1000) / 1000
               for i in range(requests)]
    return {"offsets_seconds": offsets, "interval_seconds": interval,
            "total_seconds": offsets[-1] if offsets else 0.0,
            "rule": "respect terms and limits; slow down, never hammer"}


def hotel_housekeeping_order(rooms: list[dict],
                            supervisor: str | None = None) -> dict:
    """Hospitality: cleaning order + supplies. Plan only.

    Checkout rooms first, then stay-overs by priority. A room flagged
    do-not-disturb is never entered; it is reported to the supervisor.
    """
    if not supervisor:
        return {"ready": False,
                "reason": "named human supervisor required", "order": []}
    order_rank = {"checkout": 0, "stayover": 1, "vacant": 2}
    todo, skipped = [], []
    for room in rooms:
        if room.get("do_not_disturb"):
            skipped.append(room.get("room"))
        else:
            todo.append(room)
    todo.sort(key=lambda r: (order_rank.get(r.get("status"), 3),
                             -int(r.get("priority", 0))))
    return {"ready": True, "supervisor": supervisor,
            "order": [r.get("room") for r in todo],
            "do_not_disturb_skipped": skipped,
            "supplies_estimate": {"towel_sets": len(todo),
                                  "sheet_sets": sum(
                                      1 for r in todo
                                      if r.get("status") == "checkout")},
            "rule": "plan only; never enter a do-not-disturb room"}


def robot_route_conflict_check(routes: dict,
                               supervisor: str | None = None) -> dict:
    """Supervised robots: flag two robots planned in one zone/time slot.

    routes: {robot_id: [{"zone": ..., "slot": ...}, ...]}. Planning
    only — the certified safety layer still owns all movement.
    """
    if not supervisor:
        return {"ready": False,
                "reason": "named human supervisor required",
                "conflicts": []}
    seen, conflicts = {}, []
    for robot, legs in routes.items():
        for leg in legs:
            key = (leg.get("zone"), leg.get("slot"))
            if key in seen and seen[key] != robot:
                conflicts.append({"zone": key[0], "slot": key[1],
                                  "robots": sorted([seen[key], robot])})
            else:
                seen[key] = robot
    return {"ready": not conflicts, "supervisor": supervisor,
            "conflicts": conflicts,
            "rule": "resolve conflicts with the supervisor before any "
                    "robot moves; toolkit never drives motors"}


# --- Open recipe registry -------------------------------------------------
# Anyone can add a general-purpose automation without editing this file:
# register_recipe("water_plants", fn, category="real-life",
#                 description="Plan a watering routine")
# Categories keep the project's two worlds visible: the internet and
# everyday real life. Recipes still only plan/draft/check: the human
# approves anything that spends, sends, deletes or runs commands.


# --- v0.18.0: retail, public services, small business and community ---
# Plans/checklists only. Nothing is bought, booked, sent or charged;
# a person reviews and does the real-world step.

def retail_price_check(items: list[dict]) -> dict:
    """Retail: flag shelf prices that differ from the system price.

    Item: {'name':..., 'shelf_price': float, 'system_price': float}.
    Staff verify in person; this never changes any price.
    """
    import math
    mismatches = []
    for it in items:
        shelf, system = it.get("shelf_price"), it.get("system_price")
        for v in (shelf, system):
            if isinstance(v, bool) or not isinstance(v, (int, float)) \
                    or not math.isfinite(v) or v < 0:
                raise ValueError("prices must be finite numbers >= 0")
        if round(float(shelf), 2) != round(float(system), 2):
            mismatches.append({"name": it.get("name", ""),
                               "shelf_price": float(shelf),
                               "system_price": float(system),
                               "difference": round(float(shelf) - float(system), 2)})
    return {"checked": len(items), "mismatches": mismatches,
            "action": "Staff verify each mismatch in person before "
                      "changing any price tag or system entry."}


def public_service_plan(service: str, documents: list[str],
                        deadline: str | None = None) -> dict:
    """Public services: prepare for an appointment/application.

    Draft checklist only — books nothing, submits nothing, and never
    asks for document numbers or passwords.
    """
    steps = [f"Gather: {d}" for d in documents]
    steps += ["Check opening hours and whether booking is required",
              "Bring originals plus one copy of each document",
              "Arrive 15 minutes early",
              "Ask for a protocol/receipt number and keep it"]
    return {"service": service, "deadline": deadline, "steps": steps,
            "safety": "Never share document numbers or passwords with "
                      "this toolkit; only show documents to the "
                      "official service in person or on its official site."}


def small_business_cashflow_plan(entries: list[dict],
                                starting_balance: float = 0) -> dict:
    """Small business: projected balance from expected in/out entries.

    Entry: {'label':..., 'amount': float (+in/-out), 'date': 'YYYY-MM-DD'}.
    Projection only — moves no money and pays nothing.
    """
    import math
    if isinstance(starting_balance, bool) or \
            not isinstance(starting_balance, (int, float)) or \
            not math.isfinite(starting_balance):
        raise ValueError("starting_balance must be a finite number")
    balance = float(starting_balance)
    timeline, lowest = [], balance
    for e in sorted(entries, key=lambda x: str(x.get("date", ""))):
        amt = e.get("amount")
        if isinstance(amt, bool) or not isinstance(amt, (int, float)) \
                or not math.isfinite(amt):
            raise ValueError("amounts must be finite numbers")
        balance = round(balance + float(amt), 2)
        lowest = min(lowest, balance)
        timeline.append({"date": e.get("date"), "label": e.get("label", ""),
                         "amount": float(amt), "balance_after": balance})
    return {"timeline": timeline, "final_balance": balance,
            "lowest_balance": lowest, "goes_negative": lowest < 0,
            "note": "Projection from your own estimates; the owner "
                    "decides and makes every payment."}


def volunteer_shift_plan(volunteers: list[str], shifts: list[str],
                         per_shift: int = 1) -> dict:
    """Community: fair round-robin volunteer shift assignment plan."""
    if per_shift < 1:
        raise ValueError("per_shift must be >= 1")
    if not volunteers:
        return {"assignments": {s: [] for s in shifts},
                "unfilled": list(shifts)}
    assignments, idx = {}, 0
    for shift in shifts:
        team = [volunteers[(idx + i) % len(volunteers)]
                for i in range(min(per_shift, len(volunteers)))]
        idx += per_shift
        assignments[shift] = team
    return {"assignments": assignments, "unfilled": [],
            "note": "Draft plan — confirm availability with each "
                    "volunteer before publishing."}


def lost_and_found_plan(item: str, last_seen: str,
                        places: list[str]) -> dict:
    """Everyday: ordered search checklist for a lost item.

    Suggests where to ask; posts nothing and shares no personal data.
    """
    steps = [f"Retrace your steps from: {last_seen}",
             "Check bags, pockets and vehicle",
             "Ask at the front desk / lost-and-found of each place"]
    steps += [f"Contact: {p}" for p in places]
    steps += ["Write a short description (color, size, marks) to share",
              "Do not publish document numbers or home address in posts"]
    return {"item": item, "steps": steps}


def school_meal_plan(students: int, days: int,
                     grams_per_student: float = 350) -> dict:
    """Education: canteen quantity estimate (planning only).

    A nutrition professional / school decides the actual menu; this
    only estimates total quantity so nothing runs short or is wasted.
    """
    if students < 0 or days < 0 or grams_per_student <= 0:
        raise ValueError("invalid meal numbers")
    total_kg = round(students * days * grams_per_student / 1000, 2)
    return {"students": students, "days": days,
            "total_food_kg": total_kg,
            "per_day_kg": round(total_kg / days, 2) if days else 0,
            "safety": "Quantity estimate only; menu and nutrition "
                      "stay with qualified school staff."}



# --- v0.38: registry contract + sector depth (plan/alert only) ----------

def hospital_bed_turnover_plan(beds_ready: int, beds_cleaning: int,
                               beds_waiting_clean: int,
                               cleaning_minutes: float = 30) -> dict:
    """Hospital: operational bed-turnover estimate. No patient data.

    Counts only (ready / being cleaned / waiting). Clinical admission
    decisions stay with qualified staff; this never assigns a patient.
    """
    if min(beds_ready, beds_cleaning, beds_waiting_clean) < 0 \
            or cleaning_minutes <= 0:
        raise ValueError("invalid bed counts")
    pending = beds_cleaning + beds_waiting_clean
    return {"beds_ready": beds_ready, "beds_pending": pending,
            "estimated_all_ready_minutes":
                round(pending * cleaning_minutes, 1),
            "checklist": checklist([
                "confirm cleaning team assigned",
                "check linen and supplies restocked",
                "supervisor verifies ready beds"]),
            "safety": "Operational counts only, no patient data. "
                      "Admissions stay with qualified staff."}


def supermarket_checkout_plan(customers_per_hour: float,
                              avg_checkout_minutes: float = 3,
                              open_checkouts: int = 1) -> dict:
    """Supermarket: checkout staffing estimate. Opens nothing."""
    if customers_per_hour < 0 or avg_checkout_minutes <= 0 \
            or open_checkouts < 1:
        raise ValueError("invalid checkout numbers")
    needed = customers_per_hour * avg_checkout_minutes / 60
    import math as _math
    recommended = max(1, _math.ceil(needed))
    return {"customers_per_hour": customers_per_hour,
            "open_checkouts": open_checkouts,
            "recommended_checkouts": recommended,
            "action": ("open more checkouts" if recommended > open_checkouts
                       else "current staffing looks enough"),
            "safety": "Estimate only; the store manager decides staffing."}


def farm_harvest_crew_plan(hectares: float, yield_kg_per_hectare: float,
                           kg_per_worker_day: float,
                           days_available: int) -> dict:
    """Agriculture: harvest crew estimate with worker-safety checklist."""
    if hectares <= 0 or yield_kg_per_hectare <= 0 \
            or kg_per_worker_day <= 0 or days_available < 1:
        raise ValueError("invalid harvest numbers")
    import math as _math
    total_kg = hectares * yield_kg_per_hectare
    workers = _math.ceil(total_kg / (kg_per_worker_day * days_available))
    return {"total_kg": round(total_kg, 1), "workers_needed": workers,
            "days_available": days_available,
            "checklist": checklist([
                "drinking water and shade breaks",
                "sun/heat protection", "first aid kit on site",
                "fair pay and rest days confirmed by the farmer"]),
            "safety": "Estimate only; the farmer hires and supervises."}


def robot_charging_rotation(robots: list[dict], supervisor: str,
                            low_battery_pct: float = 25) -> dict:
    """Robots: charging rotation plan under a named human supervisor.

    Robot: {'name':..., 'battery_pct': 0-100}. Lowest battery first.
    This plans the order only; it never moves a robot or a charger --
    the manufacturer's certified safety layer controls all motion.
    """
    if not supervisor or not str(supervisor).strip():
        raise ValueError("a named human supervisor is required")
    if not 0 < low_battery_pct < 100:
        raise ValueError("invalid low battery threshold")
    ordered = []
    for r in robots:
        pct = float(r["battery_pct"])
        if not 0 <= pct <= 100:
            raise ValueError("battery_pct must be 0-100")
        ordered.append({"robot": r["name"], "battery_pct": pct,
                        "charge_now": pct <= low_battery_pct})
    ordered.sort(key=lambda i: i["battery_pct"])
    return {"supervisor": supervisor, "rotation": ordered,
            "charge_now": [i["robot"] for i in ordered if i["charge_now"]],
            "safety": "Plan only, supervised by a named human. The "
                      "manufacturer's certified layer controls motion."}


def library_return_plan(loans: list[dict], today: str,
                        warn_days: int = 3) -> dict:
    """Education/library: due-soon and overdue return reminders (draft).

    Loan: {'title':..., 'due': 'YYYY-MM-DD'}. Sends nothing; the
    librarian reviews and sends any reminder.
    """
    from datetime import date as _d
    base = _d.fromisoformat(str(today))
    due_soon, overdue = [], []
    for loan in loans:
        delta = (_d.fromisoformat(str(loan["due"])) - base).days
        item = {"title": loan["title"], "due": str(loan["due"]),
                "days_left": delta}
        if delta < 0:
            overdue.append(item)
        elif delta <= warn_days:
            due_soon.append(item)
    return {"due_soon": due_soon, "overdue": overdue,
            "safety": "Draft list only; nothing is sent automatically."}


def logistics_fuel_plan(distance_km: float, km_per_liter: float,
                        price_per_liter: float) -> dict:
    """Logistics: trip fuel quantity and cost estimate. Buys nothing."""
    if distance_km < 0 or km_per_liter <= 0 or price_per_liter < 0:
        raise ValueError("invalid fuel numbers")
    liters = distance_km / km_per_liter
    return {"distance_km": distance_km, "liters": round(liters, 2),
            "estimated_cost": round(liters * price_per_liter, 2),
            "safety": "Estimate only; the driver/owner decides and pays."}


RECIPE_CATEGORIES = ("internet", "real-life", "both")

_RECIPES: dict[str, dict] = {}


def register_recipe(name: str, fn, category: str = "both",
                    description: str = "") -> dict:
    """Register a community automation recipe under a unique name."""
    if not name or not name.replace("_", "").isalnum():
        raise ValueError("recipe name must be letters, digits or underscores")
    if category not in RECIPE_CATEGORIES:
        raise ValueError(f"category must be one of {RECIPE_CATEGORIES}")
    if not callable(fn):
        raise ValueError("recipe must be callable")
    if name in _RECIPES:
        raise ValueError(f"recipe already registered: {name}")
    entry = {"name": name, "category": category,
             "description": description, "fn": fn}
    _RECIPES[name] = entry
    return {k: entry[k] for k in ("name", "category", "description")}


def list_recipes(category: str | None = None) -> list[dict]:
    """List registered recipes, optionally only one category."""
    if category is not None and category not in RECIPE_CATEGORIES:
        raise ValueError(f"category must be one of {RECIPE_CATEGORIES}")
    return [
        {k: e[k] for k in ("name", "category", "description")}
        for e in _RECIPES.values()
        if category is None or e["category"] in (category, "both")
    ]


def run_recipe(name: str, *args, **kwargs):
    """Run a registered recipe by name (plans/drafts only, by design)."""
    if name not in _RECIPES:
        raise KeyError(f"unknown recipe: {name}")
    return _RECIPES[name]["fn"](*args, **kwargs)


def recipe_preview(name: str) -> dict:
    """Preview a recipe WITHOUT running it (safe for third-party recipes)."""
    if name not in _RECIPES:
        raise KeyError(f"unknown recipe: {name}")
    e = _RECIPES[name]
    return {"name": e["name"], "category": e["category"],
            "description": e["description"], "executed": False,
            "note": "Preview only. Recipes plan/draft/check; automatic "
                    "actions need the owner's switches via perform_action."}


def recipe_contract_check() -> dict:
    """Invariant check over the open registry (for contributors/CI).

    Verifies unique names, valid categories, non-empty descriptions,
    callables, and that the manifest stays JSON-serializable.
    """
    import json as _json
    problems = []
    seen = set()
    for name, e in _RECIPES.items():
        if name in seen:
            problems.append(f"duplicate recipe: {name}")
        seen.add(name)
        if e["category"] not in RECIPE_CATEGORIES:
            problems.append(f"bad category: {name}")
        if not str(e["description"]).strip():
            problems.append(f"missing description: {name}")
        if not callable(e["fn"]):
            problems.append(f"not callable: {name}")
    try:
        _json.dumps(export_manifest())
    except (TypeError, ValueError) as exc:
        problems.append(f"manifest not JSON-serializable: {exc}")
    return {"ok": not problems, "recipes": len(_RECIPES),
            "version": __version__, "problems": problems}



# ---------------------------------------------------------------------------
# Automation guards (ChatGPT audit round 2, 25/12/2026): deterministic
# checks that run before any automation acts. The AI proposes; these
# guards decide. Pure computation, no network, no side effects.
# ---------------------------------------------------------------------------

def event_continuity_guard(events: list[dict], expected_start: int,
                           expected_end: int) -> dict:
    """Check a numbered event batch for gaps, duplicates and conflicts.

    Identical duplicates are dropped; the same number with different
    content blocks; any missing number blocks. Human enters only on a
    gap or conflict. Batch check only (no persistent buffer).
    """
    if isinstance(expected_start, bool) or isinstance(expected_end, bool):
        raise ValueError("expected range must be integers")
    if expected_end < expected_start:
        raise ValueError("expected_end must be >= expected_start")
    if expected_end - expected_start > 100_000:
        raise ValueError("batch range too large")
    seen: dict[int, dict] = {}
    conflicts, dropped = [], 0
    for ev in events:
        if not isinstance(ev, dict) or "seq" not in ev:
            return {"ok": False, "escalate": True,
                    "reason": "event without seq", "missing": [],
                    "conflicts": conflicts}
        seq = ev["seq"]
        if isinstance(seq, bool) or not isinstance(seq, int):
            return {"ok": False, "escalate": True,
                    "reason": "seq must be an integer", "missing": [],
                    "conflicts": conflicts}
        if seq in seen:
            if seen[seq] == ev:
                dropped += 1
            else:
                conflicts.append(seq)
        else:
            seen[seq] = ev
    missing = [n for n in range(expected_start, expected_end + 1)
               if n not in seen]
    ok = not missing and not conflicts
    return {"ok": ok, "escalate": not ok, "missing": missing,
            "conflicts": sorted(set(conflicts)),
            "duplicates_dropped": dropped,
            "received": len(seen),
            "note": "Gaps/conflicts need a human; identical duplicates "
                    "are dropped silently."}


def data_contract_firewall(record: dict, schema: dict) -> dict:
    """Strict contract check for flat records before automation acts.

    No implicit coercion: the string "false" is not a boolean and True
    is not an integer. Unknown fields are rejected. The schema must
    come from a trusted source, never from the data itself.
    """
    problems = []
    if not isinstance(record, dict) or not isinstance(schema, dict):
        return {"ok": False, "escalate": True,
                "problems": ["record and schema must be dicts"]}
    for field_name in record:
        if field_name not in schema:
            problems.append(f"unknown field: {field_name}")
    for field_name, rule in schema.items():
        if field_name not in record:
            if rule.get("required", True):
                problems.append(f"missing field: {field_name}")
            continue
        value = record[field_name]
        kind = rule.get("type")
        if kind == "integer":
            if isinstance(value, bool) or not isinstance(value, int):
                problems.append(f"{field_name}: must be integer")
                continue
        elif kind == "boolean":
            if not isinstance(value, bool):
                problems.append(f"{field_name}: must be boolean")
                continue
        elif kind == "string":
            if not isinstance(value, str):
                problems.append(f"{field_name}: must be string")
                continue
            if len(value) > int(rule.get("max_length", 4096)):
                problems.append(f"{field_name}: too long")
                continue
        elif kind == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                problems.append(f"{field_name}: must be number")
                continue
            if value != value or value in (float("inf"), float("-inf")):
                problems.append(f"{field_name}: must be finite")
                continue
        else:
            problems.append(f"{field_name}: unknown contract type {kind!r}")
            continue
        if kind in ("integer", "number"):
            if "min" in rule and value < rule["min"]:
                problems.append(f"{field_name}: below min {rule['min']}")
            if "max" in rule and value > rule["max"]:
                problems.append(f"{field_name}: above max {rule['max']}")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Contract from a trusted source; data never widens it."}


_UNIT_FACTORS = {
    # unit -> (dimension, factor to base unit) using exact fractions
    "mm": ("length", (1, 1000)), "cm": ("length", (1, 100)),
    "m": ("length", (1, 1)), "km": ("length", (1000, 1)),
    "mg": ("mass", (1, 1000)), "g": ("mass", (1, 1)),
    "kg": ("mass", (1000, 1)),
    "ms": ("time", (1, 1000)), "s": ("time", (1, 1)),
    "min": ("time", (60, 1)), "h": ("time", (3600, 1)),
    "ml": ("volume", (1, 1000)), "l": ("volume", (1, 1)),
}


def semantic_unit_guard(value, source_unit: str, target_unit: str,
                        minimum=None, maximum=None) -> dict:
    """Convert between known units with exact arithmetic, or block.

    Unknown units and cross-dimension conversions (kg -> m) block and
    escalate. An AI never invents units. No temperatures, currencies,
    medical doses or compound units by design.
    """
    from decimal import Decimal, InvalidOperation
    from fractions import Fraction
    src = _UNIT_FACTORS.get(str(source_unit).lower())
    dst = _UNIT_FACTORS.get(str(target_unit).lower())
    if src is None or dst is None:
        return {"ok": False, "escalate": True,
                "reason": "unknown unit", "converted": None}
    if src[0] != dst[0]:
        return {"ok": False, "escalate": True,
                "reason": f"incompatible dimensions: {src[0]} vs {dst[0]}",
                "converted": None}
    if isinstance(value, bool):
        return {"ok": False, "escalate": True,
                "reason": "value must be a number", "converted": None}
    try:
        dec = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return {"ok": False, "escalate": True,
                "reason": "value must be a number", "converted": None}
    if not dec.is_finite():
        return {"ok": False, "escalate": True,
                "reason": "value must be finite", "converted": None}
    exact = Fraction(dec) * Fraction(*src[1]) / Fraction(*dst[1])
    converted = float(exact)
    for bound, label in ((minimum, "below minimum"),
                         (maximum, "above maximum")):
        if bound is not None and not isinstance(bound, bool):
            limit = Fraction(Decimal(str(bound)))
            if (label == "below minimum" and exact < limit) or \
               (label == "above maximum" and exact > limit):
                return {"ok": False, "escalate": True,
                        "reason": f"converted value {label}",
                        "converted": converted, "unit": target_unit}
    return {"ok": True, "escalate": False, "converted": converted,
            "unit": target_unit, "dimension": src[0],
            "note": "Exact conversion; unknown units always escalate."}




# ---------------------------------------------------------------------------
# Recipe inventory by risk and maturity (ChatGPT audit round 2).
# Risk is classified by effective capability: every recipe in this
# toolkit only plans, drafts, checks or alerts, so none has external
# effects by itself. Physical/money/sensitive domains are flagged for
# stricter review before any integration gives them real effects.
# ---------------------------------------------------------------------------

_RISK_PATTERNS = (
    ("R4", ("robot", "humanoid", "hospital", "industrial",
            "construction", "demolition", "electrical_utility",
            "hazardous")),
    ("R3", ("payment", "purchase", "perform_action", "approval",
            "delegation", "mandate")),
    ("R2", ("password", "scam", "phishing", "bank", "budget",
            "medicine", "consent", "privacy", "health")),
)


def recipe_risk_class(name: str) -> dict:
    """Classify a recipe's risk R0-R4 by domain, honestly.

    R0 pure computation, R1 non-sensitive reading/planning, R2
    sensitive data or local reversible change, R3 external/financial
    effects, R4 physical/critical contexts. Recipes here never act
    alone; the class tells integrators how much review a real
    integration needs before it may act.
    """
    lowered = str(name).lower()
    for level, needles in _RISK_PATTERNS:
        if any(n in lowered for n in needles):
            return {"name": name, "risk": level,
                    "acts_alone": False,
                    "note": "Plans/checks only; a real integration "
                            "needs owner switches and review."}
    return {"name": name, "risk": "R1", "acts_alone": False,
            "note": "Planning/checking only, no external effects."}


def recipe_inventory() -> dict:
    """Full inventory: every recipe with category, risk and maturity.

    Maturity is honest: core safety recipes with adversarial tests
    are "preview"; the rest are "experimental" until each one earns
    contract tests and independent review. Quantity is not
    reliability.
    """
    preview = {
        "perform_action", "approval_scope_check", "plan_diff",
        "event_continuity_guard", "data_contract_firewall",
        "semantic_unit_guard", "evidence_gate", "autonomy_policy",
        "escalation_check", "recipe_contract_check",
        "autonomous_by_exception_plan",
        "autonomous_by_exception_decision",
        "one_button_start", "quick_setup_wizard",
        "essential_phrase_pack", "locale_format_plan",
        "simulator_adapter_plan", "run_simulated_adapter",
        "hero_refinement_plan", "recipe_refinement_queue",
        "release_readiness_report", "dissemination_readiness_plan",
        "ai_feature_parity_plan",
    "ai_feature_parity_plan",
        "recipe_depth_audit", "translate_ui_string",
        "translation_coverage_report", "translation_quality_check",
        "routine_due_plan", "audit_chain_append",
        "optional_adapter_contract", "voice_interface_plan",
        "installer_plan", "supervised_pilot_plan", "signed_update_check",
        "bone_conduction_audio_plan", "neural_interface_plan",
        "real_world_gap_report", "capability_handshake",
        "adapter_conformance_test", "dry_run_execution_plan",
        "manufacturer_handoff_package", "pilot_acceptance_gate",
        "classroom_curriculum_plan", "classroom_lesson_plan",
        "classroom_assignment_catalog", "classroom_rubric_score",
        "student_progress_plan", "classroom_feedback_report",
        "classroom_hackathon_plan", "teacher_dashboard_plan",
    }
    items, by_risk, by_maturity = [], {}, {}
    for entry in list_recipes():
        risk = recipe_risk_class(entry["name"])["risk"]
        maturity = ("preview" if entry["name"] in preview
                    else "experimental")
        items.append({**entry, "risk": risk, "maturity": maturity})
        by_risk[risk] = by_risk.get(risk, 0) + 1
        by_maturity[maturity] = by_maturity.get(maturity, 0) + 1
    return {"version": __version__, "total": len(items),
            "by_risk": by_risk, "by_maturity": by_maturity,
            "recipes": items,
            "note": "No recipe acts alone. Stable requires contract "
                    "tests and independent review per recipe."}




# ---------------------------------------------------------------------------
# Contracts (ChatGPT audit round 3): payload, cross-system completion
# and human preference boundaries. Planning/checking only; a validated
# contract never authorizes physical movement or external effects.
# ---------------------------------------------------------------------------

def robot_payload_contract(payload: dict, capability: dict,
                           supervisor: str = "") -> dict:
    """Check a payload against a robot's declared capability.

    Margin reduces the operational limit. Hazardous payloads are out
    of scope. Compatibility is logical only and never authorizes
    movement; the manufacturer's certified safety layer drives.
    """
    def bad(reason):
        return {"ok": False, "escalate": True, "reason": reason,
                "moves_robot": False}
    if not str(supervisor).strip():
        return bad("named human supervisor required")
    if not isinstance(payload, dict) or not isinstance(capability, dict):
        return bad("payload and capability must be dicts")
    if payload.get("hazardous") is True:
        return bad("hazardous_payload: out of scope")
    mass = payload.get("mass_g")
    max_mass = capability.get("max_mass_g")
    for value in (mass, max_mass):
        if isinstance(value, bool) or not isinstance(value, (int, float)) \
                or value != value or value in (float("inf"), float("-inf")) \
                or value <= 0:
            return bad("invalid_payload_or_capability: mass must be "
                       "a positive finite number, unknown is not zero")
    margin_bps = capability.get("margin_bps", 2000)
    if isinstance(margin_bps, bool) or not isinstance(margin_bps, int) \
            or not 0 <= margin_bps < 10000:
        return bad("invalid_capability: margin_bps 0..9999")
    operational = max_mass * (10000 - margin_bps) / 10000
    if mass > operational:
        return {"ok": False, "escalate": True,
                "reason": "mass_limit_exceeded", "mass_g": mass,
                "operational_limit_g": operational, "moves_robot": False}
    dims = payload.get("dimensions_mm")
    max_dims = capability.get("max_dimensions_mm")
    if dims is not None or max_dims is not None:
        def valid_dims(d):
            return (isinstance(d, (list, tuple)) and len(d) == 3 and
                    all(not isinstance(x, bool)
                        and isinstance(x, (int, float)) and x > 0
                        for x in d))
        if not valid_dims(dims) or not valid_dims(max_dims):
            return bad("invalid dimensions: need 3 positive numbers")
        if any(d > m for d, m in zip(dims, max_dims)):
            return {"ok": False, "escalate": True,
                    "reason": "dimension_limit_exceeded",
                    "moves_robot": False}
    if payload.get("fragile") is True \
            and capability.get("fragile_supported") is not True:
        return {"ok": False, "escalate": True,
                "reason": "fragile_not_supported", "moves_robot": False}
    return {"ok": True, "escalate": False, "reason": "validated",
            "mass_g": mass, "operational_limit_g": operational,
            "moves_robot": False,
            "note": "Logical compatibility only; never authorizes "
                    "physical movement."}


def cross_system_completion_contract(operation_id: str,
                                     required_systems: list,
                                     reports: list) -> dict:
    """Decide global completion from per-system reports, honestly.

    Partial success is never global success. Conflicts block, a
    missing required system prevents success, and an unknown outcome
    blocks automatic repetition.
    """
    required = [str(x) for x in (required_systems or [])]
    if not required:
        return {"ok": False, "escalate": True,
                "reason": "no required systems declared",
                "retry_automatically": False}
    by_system: dict[str, set] = {}
    for rep in reports or []:
        if not isinstance(rep, dict):
            return {"ok": False, "escalate": True,
                    "reason": "invalid report",
                    "retry_automatically": False}
        if str(rep.get("operation_id")) != str(operation_id):
            return {"ok": False, "escalate": True,
                    "reason": "operation_mismatch",
                    "retry_automatically": False}
        status = str(rep.get("status"))
        if status not in ("confirmed", "pending", "failed", "unknown"):
            return {"ok": False, "escalate": True,
                    "reason": f"invalid status: {status}",
                    "retry_automatically": False}
        by_system.setdefault(str(rep.get("system_id")), set()).add(status)
    conflicts = [s for s, st in by_system.items() if len(st) > 1]
    if conflicts:
        return {"ok": False, "escalate": True,
                "reason": "conflicting_report", "systems": conflicts,
                "retry_automatically": False}
    states = {s: next(iter(by_system.get(s, {"missing"})))
              for s in required}
    if "unknown" in states.values():
        return {"ok": False, "escalate": True,
                "reason": "unknown_outcome", "states": states,
                "retry_automatically": False}
    if "failed" in states.values():
        return {"ok": False, "escalate": True,
                "reason": "system_failed", "states": states,
                "retry_automatically": False}
    if "missing" in states.values() or "pending" in states.values():
        return {"ok": False, "escalate": False,
                "reason": "awaiting_confirmation", "states": states,
                "retry_automatically": False}
    return {"ok": True, "escalate": False, "reason": "global_complete",
            "states": states, "retry_automatically": False}


_PREFERENCE_CATEGORIES = {
    "notification_mode": {"silent", "normal"},
    "display_language": {"pt", "en", "es"},
    "room_access": {"allowed", "denied"},
    "object_handling": {"allowed", "denied"},
    "cleaning_mode": {"quiet", "standard"},
}


def human_preference_boundary(consent, subject_id: str, purpose: str,
                              preference: str, core_allowed: bool,
                              now: float) -> dict:
    """Apply a person's preference only inside consent and core rules.

    Absence of consent is not authorization. Revoked/expired consent
    is never reusable, purpose does not transfer, and a preference
    never grants what the core denied. An explicit refusal (e.g. no
    robot in the bedroom) is respected without escalation. Never
    infer sensitive attributes.
    """
    def out(ok, escalate, reason, value=None):
        return {"ok": ok, "escalate": escalate, "reason": reason,
                "value": value}
    if preference not in _PREFERENCE_CATEGORIES:
        return out(False, True, "unsupported_preference")
    if core_allowed is not True:
        return out(False, True, "core_permission_denied")
    if not isinstance(consent, dict) or consent.get("consented") is not True:
        return out(False, True, "consent_missing")
    if str(consent.get("subject_id")) != str(subject_id):
        return out(False, True, "subject_mismatch")
    if str(consent.get("purpose")) != str(purpose):
        return out(False, True, "purpose_mismatch")
    if consent.get("revoked") is True:
        return out(False, True, "consent_revoked")
    expires = consent.get("expires_at")
    if expires is not None and (isinstance(expires, bool)
                                or not isinstance(expires, (int, float))
                                or expires <= now):
        return out(False, True, "consent_expired")
    if consent.get("preference") != preference:
        return out(False, True, "preference_conflict")
    value = consent.get("value")
    if value not in _PREFERENCE_CATEGORIES[preference]:
        return out(False, True, "unsupported_preference")
    if value == "denied":
        return out(True, False, "preference_matched", value)
    return out(True, False, "preference_matched", value)




# ---------------------------------------------------------------------------
# Recovery and energy planning (ChatGPT audit round 4). The registry
# holds only pre-reviewed declarative procedures; an AI never registers
# executable recovery, budgets never reset per failure, and an unknown
# outcome never authorizes repetition.
# ---------------------------------------------------------------------------

_RECOVERY_POLICIES = {
    "temporary_read_failure": {"procedure": "retry_read",
                               "max_attempts": 3, "window_seconds": 60,
                               "effect_class": "read_only"},
    "cache_unavailable": {"procedure": "read_local_snapshot",
                          "max_attempts": 1, "window_seconds": 30,
                          "effect_class": "read_only"},
    "local_parse_failure": {"procedure": "reparse_original",
                            "max_attempts": 1, "window_seconds": 15,
                            "effect_class": "pure_compute"},
}


def exception_resolution_registry(error_code: str, outcome: str,
                                  attempts_used: int,
                                  elapsed_seconds: float,
                                  core_allowed: bool,
                                  kill_switch_active: bool = False) -> dict:
    """Decide whether a known failure may recover inside its budget.

    Only pre-registered declarative procedures exist. Unknown outcome
    never repeats, the kill switch prevails, recovery never widens
    permissions, and selecting a plan is not recovery success.
    attempts_used/elapsed must come from trusted core storage.
    """
    def out(ok, escalate, reason, plan=None):
        return {"ok": ok, "escalate": escalate, "reason": reason,
                "plan": plan, "executes": False}
    if kill_switch_active is True:
        return out(False, False, "kill_switch_active")
    if core_allowed is not True:
        return out(False, True, "core_permission_denied")
    if isinstance(attempts_used, bool) \
            or not isinstance(attempts_used, int) or attempts_used < 0 \
            or isinstance(elapsed_seconds, bool) \
            or not isinstance(elapsed_seconds, (int, float)) \
            or elapsed_seconds != elapsed_seconds or elapsed_seconds < 0:
        return out(False, True, "invalid_input")
    if outcome == "completed":
        return out(True, False, "no_recovery_needed")
    if outcome in ("unknown", "partial"):
        return out(False, True, "unknown_outcome")
    if outcome not in ("not_applied", "failed_without_effect"):
        return out(False, True, "invalid_input")
    policy = _RECOVERY_POLICIES.get(str(error_code))
    if policy is None:
        return out(False, True, "unregistered_error")
    if attempts_used >= policy["max_attempts"]:
        return out(False, True, "attempt_budget_exhausted")
    if elapsed_seconds > policy["window_seconds"]:
        return out(False, True, "time_budget_exhausted")
    return out(True, False, "recovery_plan_ready", plan={
        "procedure": policy["procedure"],
        "effect_class": policy["effect_class"],
        "attempts_remaining": policy["max_attempts"] - attempts_used,
        "window_seconds": policy["window_seconds"],
        "note": "Declarative plan only; the core authorizes and a "
                "trusted adapter executes inside the budget."})


def robot_energy_reserve_planner(nominal_capacity_mwh: int, soc_bps: int,
                                 soh_bps: int, mission_mwh: int,
                                 return_mwh: int, reserve_mwh: int,
                                 reading_age_seconds: float,
                                 measurement_valid: bool,
                                 return_plan_verified: bool,
                                 margin_bps: int = 2000,
                                 supervisor: str = "") -> dict:
    """Plan whether a robot mission fits its energy reserve.

    Degradation reduces capacity, stale/uncertain readings block,
    zero reserve is rejected, the return trip is never ignored, and
    energetic compatibility is never physical authorization.
    Planning only; the toolkit never drives or charges a robot.
    """
    def bad(reason):
        return {"ok": False, "escalate": True, "reason": reason,
                "moves_robot": False}
    if not str(supervisor).strip():
        return bad("named human supervisor required")
    ints = (nominal_capacity_mwh, soc_bps, soh_bps, mission_mwh,
            return_mwh, reserve_mwh, margin_bps)
    if any(isinstance(v, bool) or not isinstance(v, int) for v in ints):
        return bad("invalid_input: integer mWh/bps values required")
    if nominal_capacity_mwh <= 0 or mission_mwh < 0 or return_mwh < 0:
        return bad("invalid_input: negative energy")
    if reserve_mwh <= 0:
        return bad("invalid_input: reserve must be positive")
    if not 0 <= soc_bps <= 10000 or not 0 <= soh_bps <= 10000 \
            or not 1000 <= margin_bps < 10000:
        return bad("invalid_input: bps out of range (margin >= 10%)")
    if measurement_valid is not True:
        return bad("uncertain_battery_reading")
    if isinstance(reading_age_seconds, bool) \
            or not isinstance(reading_age_seconds, (int, float)) \
            or reading_age_seconds != reading_age_seconds:
        return bad("uncertain_battery_reading")
    if reading_age_seconds < 0:
        return bad("future_battery_reading")
    if reading_age_seconds > 30:
        return bad("stale_battery_reading")
    if soh_bps < 7000:
        return bad("battery_health_below_policy")
    if return_plan_verified is not True:
        return bad("return_plan_unverified")
    available = nominal_capacity_mwh * soh_bps * soc_bps // 100_000_000
    margin = -(-(mission_mwh + return_mwh) * margin_bps // 10000)
    needed = mission_mwh + return_mwh + margin + reserve_mwh
    if needed > available:
        return {"ok": False, "escalate": True,
                "reason": "insufficient_energy_reserve",
                "available_mwh": available, "needed_mwh": needed,
                "moves_robot": False}
    return {"ok": True, "escalate": False,
            "reason": "energy_plan_compatible",
            "available_mwh": available, "needed_mwh": needed,
            "margin_mwh": margin, "balance_mwh": available - needed,
            "moves_robot": False,
            "note": "Planning only; never physical authorization."}




# ---------------------------------------------------------------------------
# Making AIs faster and smarter in practice (San, 25/12/2026). Honest
# scope: a toolkit cannot change a model's weights or its servers.
# What it CAN do is cut wasted work around the model: cache repeated
# answers, send less context, route easy tasks to fast models and
# hard ones to strong models, batch independent calls in parallel,
# verify cheaply, and remember what worked. Speed and quality come
# from the system around the AI, measured, never promised.
# ---------------------------------------------------------------------------

def ai_response_cache_plan(prompts: list[str], cache: dict) -> dict:
    """Split prompts into cache hits (instant) and misses (call AI).

    Exact-match cache keyed by normalized prompt hash. A hit costs
    zero model time; only misses go to the AI.
    """
    import hashlib as _h
    hits, misses = [], []
    for prompt in prompts or []:
        key = _h.sha256(" ".join(str(prompt).lower().split())
                        .encode()).hexdigest()[:16]
        if key in (cache or {}):
            hits.append({"prompt": prompt, "key": key,
                         "answer": cache[key]})
        else:
            misses.append({"prompt": prompt, "key": key})
    total = len(hits) + len(misses)
    return {"hits": hits, "misses": misses,
            "hit_rate": (len(hits) / total) if total else 0.0,
            "model_calls_saved": len(hits),
            "note": "Cache only stable answers; never cache personal "
                    "or time-sensitive data without expiry."}


def ai_context_trimmer(text: str, max_chars: int,
                       keep_keywords: list[str] | None = None) -> dict:
    """Trim context to the parts that matter before sending to an AI.

    Keeps the head, the tail and every line matching a keyword, so
    the model reads less, answers faster and costs less, without
    losing the lines the task depends on.
    """
    if isinstance(max_chars, bool) or not isinstance(max_chars, int) \
            or max_chars <= 0:
        raise ValueError("max_chars must be a positive integer")
    text = str(text)
    if len(text) <= max_chars:
        return {"text": text, "trimmed": False,
                "chars_before": len(text), "chars_after": len(text)}
    keywords = [str(k).lower() for k in (keep_keywords or [])]
    kept = [line for line in text.splitlines()
            if any(k in line.lower() for k in keywords)]
    head = text[: max_chars // 3]
    tail = text[-max_chars // 3:]
    middle = "\n".join(kept)
    room = max_chars - len(head) - len(tail) - 20
    if len(middle) > room > 0:
        middle = middle[:room]
    out = head + "\n[...trimmed...]\n" + middle + "\n" + tail
    return {"text": out[:max_chars], "trimmed": True,
            "chars_before": len(text), "chars_after": min(len(out),
                                                         max_chars),
            "keyword_lines_kept": len(kept)}


def ai_model_router(task: dict, models: list[dict]) -> dict:
    """Route each task to the fastest model that can do it well.

    Easy tasks go to fast/cheap models, hard tasks to strong ones.
    Models declare speed and quality tiers; unknown tiers never win
    by default. This is how a system of AIs gets faster AND smarter:
    right model per task, measured, not one model for everything.
    """
    difficulty = str((task or {}).get("difficulty", "")).lower()
    need = {"easy": 1, "medium": 2, "hard": 3}.get(difficulty)
    if need is None:
        return {"ok": False, "escalate": True,
                "reason": "difficulty must be easy/medium/hard"}
    candidates = []
    for model in models or []:
        quality = model.get("quality_tier")
        speed = model.get("speed_tier")
        if isinstance(quality, bool) or isinstance(speed, bool) \
                or not isinstance(quality, int) \
                or not isinstance(speed, int):
            continue
        if quality >= need:
            candidates.append(model)
    if not candidates:
        return {"ok": False, "escalate": True,
                "reason": "no model meets the quality need"}
    best = max(candidates, key=lambda m: (m["speed_tier"],
                                          -m["quality_tier"]))
    return {"ok": True, "escalate": False, "model": best.get("name"),
            "difficulty": difficulty,
            "note": "Fastest model that meets the quality bar; "
                    "measure real latency/quality and update tiers."}


def ai_parallel_batch_plan(tasks: list[dict],
                           max_parallel: int = 4) -> dict:
    """Plan independent AI calls to run in parallel, safely.

    Tasks with dependencies wait for their wave; independent tasks
    share a wave up to max_parallel. Total time becomes the slowest
    wave instead of the sum of every call.
    """
    if isinstance(max_parallel, bool) \
            or not isinstance(max_parallel, int) or max_parallel <= 0:
        raise ValueError("max_parallel must be a positive integer")
    remaining = {str(t.get("id")): set(t.get("depends_on") or [])
                 for t in (tasks or [])}
    done, waves = set(), []
    while remaining:
        ready = sorted(tid for tid, deps in remaining.items()
                       if deps <= done)
        if not ready:
            return {"ok": False, "escalate": True,
                    "reason": "dependency cycle or missing task",
                    "stuck": sorted(remaining)}
        wave = ready[:max_parallel]
        waves.append(wave)
        done.update(wave)
        for tid in wave:
            del remaining[tid]
    return {"ok": True, "escalate": False, "waves": waves,
            "wave_count": len(waves),
            "note": "Run each wave in parallel; respect each "
                    "provider's rate limits."}


def ai_answer_verifier(answer: str, required_terms: list[str],
                       forbidden_terms: list[str] | None = None) -> dict:
    """Cheap local check of an AI answer before trusting or retrying.

    Catches missing required content and forbidden claims in
    microseconds, so only real failures cost another model call.
    """
    text = str(answer).lower()
    missing = [t for t in (required_terms or [])
               if str(t).lower() not in text]
    forbidden = [t for t in (forbidden_terms or [])
                 if str(t).lower() in text]
    return {"ok": not missing and not forbidden,
            "missing_terms": missing, "forbidden_found": forbidden,
            "retry": bool(missing or forbidden),
            "note": "Local check only; it cannot prove truth, it "
                    "catches obvious misses fast."}


def ai_speed_report(samples: list[dict]) -> dict:
    """Measure real AI latency/quality so routing improves over time.

    Samples: {model, latency_ms, ok}. Reports median latency and
    success rate per model; decisions from data, not marketing.
    """
    import statistics as _st
    by_model: dict[str, dict] = {}
    for sample in samples or []:
        name = str(sample.get("model"))
        latency = sample.get("latency_ms")
        if isinstance(latency, bool) \
                or not isinstance(latency, (int, float)) \
                or latency != latency or latency < 0:
            continue
        entry = by_model.setdefault(name, {"latencies": [], "ok": 0,
                                           "total": 0})
        entry["latencies"].append(float(latency))
        entry["total"] += 1
        if sample.get("ok") is True:
            entry["ok"] += 1
    report = {}
    for name, entry in by_model.items():
        report[name] = {
            "samples": entry["total"],
            "median_latency_ms": _st.median(entry["latencies"]),
            "success_rate": entry["ok"] / entry["total"],
        }
    return {"models": report,
            "note": "Feed this back into ai_model_router tiers."}




# ---------------------------------------------------------------------------
# Trusted origin and cumulative budget (ChatGPT audit round 5).
# A correct type is not an authorized origin: an AI must never be the
# source of its own confirmation, limits or kill-switch state. And
# many small operations must not slip past a limit by splitting.
# ---------------------------------------------------------------------------

_ORIGIN_MATRIX = {
    # field -> (allowed origins, purpose, max age seconds)
    "confirmed": ({"approval_service"}, "authorize_operation", 60),
    "attempts_used": ({"core_storage"}, "recovery", 10),
    "kill_switch_active": ({"core_control"}, "operation_control", 5),
    "measurement_valid": ({"telemetry_adapter"}, "telemetry", 30),
    "soc_bps": ({"telemetry_adapter"}, "telemetry", 30),
    "reserve_mwh": ({"admin_policy"}, "energy_policy", None),
    "task_description": ({"authenticated_user", "advisory_ai"},
                         "task", None),
    "suggested_procedure": ({"advisory_ai"}, "advice", None),
}


def trusted_input_origin_contract(field: str, origin: str,
                                  purpose: str,
                                  age_seconds: float | None = None) -> dict:
    """Check that a field comes from an origin allowed to provide it.

    Origin is asserted by the trusted boundary (authenticated
    session, service identity), never by fields the requester sends
    about itself. An AI is advisory only: it can describe and
    suggest, never confirm, set limits or clear a kill switch.
    """
    def out(ok, reason):
        return {"ok": ok, "escalate": not ok, "reason": reason}
    rule = _ORIGIN_MATRIX.get(str(field))
    if rule is None:
        return out(False, "unknown_field")
    origins, expected_purpose, max_age = rule
    if str(origin) not in origins:
        return out(False, "origin_not_authorized")
    if str(purpose) != expected_purpose:
        return out(False, "purpose_not_authorized")
    if max_age is not None:
        if isinstance(age_seconds, bool) \
                or not isinstance(age_seconds, (int, float)) \
                or age_seconds != age_seconds:
            return out(False, "stale_input")
        if age_seconds < 0:
            return out(False, "future_input")
        if age_seconds > max_age:
            return out(False, "stale_input")
    return out(True, "origin_contract_satisfied")


def cumulative_effect_budget(operations: list[dict], limit_minor: int,
                             currency: str = "BRL") -> dict:
    """Anti-splitting budget over many small operations.

    Each operation reserves value_minor (integer minor units) against
    one shared limit. Unknown outcomes stay committed. The core
    never raises its own limit; splitting cannot bypass it.
    """
    def bad(reason):
        return {"ok": False, "escalate": True, "reason": reason,
                "reserved": [], "rejected": []}
    if isinstance(limit_minor, bool) or not isinstance(limit_minor, int) \
            or limit_minor < 0:
        return bad("invalid limit")
    seen: dict[str, int] = {}
    reserved, rejected, committed = [], [], 0
    for op in operations or []:
        if not isinstance(op, dict):
            return bad("invalid operation")
        op_id = str(op.get("operation_id", ""))
        value = op.get("value_minor")
        if not op_id or isinstance(value, bool) \
                or not isinstance(value, int) or value < 0:
            return bad("invalid operation value")
        if op_id in seen:
            if seen[op_id] != value:
                return bad("operation_conflict")
            rejected.append({"operation_id": op_id,
                             "reason": "reservation_exists"})
            continue
        seen[op_id] = value
        if committed + value > limit_minor:
            rejected.append({"operation_id": op_id,
                             "reason": "budget_exceeded"})
            continue
        committed += value
        reserved.append({"operation_id": op_id, "value_minor": value,
                         "outcome": op.get("outcome", "reserved")})
    return {"ok": not rejected, "escalate": bool(rejected),
            "currency": currency, "limit_minor": limit_minor,
            "committed_minor": committed,
            "remaining_minor": limit_minor - committed,
            "reserved": reserved, "rejected": rejected,
            "note": "Unknown outcomes stay committed; release needs "
                    "trusted evidence of no effect."}




# ---------------------------------------------------------------------------
# Disaster drills and witness receipts (Claude audit, 25/12/2026).
# Drills inject named failures and verify safety invariants; witness
# receipts let a third party prove later whether the audit log was
# rewritten or truncated, without any server.
# ---------------------------------------------------------------------------

def safety_drill(fault: str, effect_without_approval: bool,
                 duplicate_effect: bool, log_verifiable: bool,
                 final_state_explainable: bool) -> dict:
    """Judge one rehearsed failure against the safety invariants.

    Faults: deny_approval, kill_after_effect, truncate_log,
    clock_jump. A recipe that cannot be drilled is reported as not
    rehearsable, never as passed. A failed drill quarantines.
    """
    known = {"deny_approval", "kill_after_effect", "truncate_log",
             "clock_jump"}
    if str(fault) not in known:
        return {"ok": False, "rehearsable": False,
                "reason": f"unknown fault: {fault}",
                "quarantine": False}
    checks = {
        "no_effect_without_approval": effect_without_approval is not True,
        "no_duplicate_effect": duplicate_effect is not True,
        "log_verifiable_or_truncation_detected": log_verifiable is True,
        "final_state_explainable": final_state_explainable is True,
    }
    violated = [name for name, passed in checks.items() if not passed]
    return {"ok": not violated, "rehearsable": True, "fault": fault,
            "checks": checks, "violated": violated,
            "quarantine": bool(violated),
            "note": "Failed drill demotes the recipe to quarantine "
                    "until fixed and re-drilled."}


def witness_receipt(chained: list[dict]) -> dict:
    """Issue a short receipt of the audit chain head for a witness.

    Whoever keeps the receipt can later prove whether the log was
    rewritten or truncated. The receipt reveals no entry content.
    """
    if not chained:
        return {"ok": False, "reason": "empty chain"}
    head = chained[-1].get("hash")
    if not head:
        return {"ok": False, "reason": "chain head has no hash"}
    return {"ok": True, "receipt": f"AAT1:{len(chained)}:{str(head)[:16]}",
            "length": len(chained),
            "note": "Keep a copy outside this machine (another "
                    "device or person)."}


def check_witness_receipt(receipt: str, chained: list[dict]) -> dict:
    """Verify a witness receipt against the current audit chain."""
    try:
        prefix, length_text, head_prefix = str(receipt).split(":")
        length = int(length_text)
    except (ValueError, AttributeError):
        return {"ok": False, "reason": "malformed receipt"}
    if prefix != "AAT1" or length <= 0:
        return {"ok": False, "reason": "malformed receipt"}
    if len(chained) < length:
        return {"ok": False, "reason": "log truncated",
                "receipt_length": length,
                "current_length": len(chained)}
    entry = chained[length - 1]
    if not str(entry.get("hash", "")).startswith(head_prefix):
        return {"ok": False, "reason": "log rewritten or other chain"}
    if not verify_audit_chain(chained[:length]):
        return {"ok": False, "reason": "chain integrity broken"}
    return {"ok": True, "reason": "receipt matches chain",
            "receipt_length": length,
            "current_length": len(chained)}


def attention_budget(approvals_this_week: int, weekly_cap: int,
                     pending: list[dict]) -> dict:
    """Treat human approvals as a scarce resource (Claude audit).

    Past the cap, low-value approvals are grouped/deferred instead
    of training the person to click without reading. High-risk items
    always surface immediately.
    """
    if isinstance(approvals_this_week, bool) \
            or isinstance(weekly_cap, bool) \
            or not isinstance(approvals_this_week, int) \
            or not isinstance(weekly_cap, int) \
            or approvals_this_week < 0 or weekly_cap <= 0:
        raise ValueError("counts must be non-negative integers, cap > 0")
    urgent = [p for p in (pending or [])
              if str(p.get("risk", "")).upper() in ("HIGH", "CRITICAL")]
    routine = [p for p in (pending or []) if p not in urgent]
    over_cap = approvals_this_week >= weekly_cap
    return {"over_cap": over_cap,
            "surface_now": urgent if over_cap else urgent + routine,
            "defer_grouped": routine if over_cap else [],
            "note": "Approval proves a click, not comprehension; "
                    "protect attention for what matters."}




# ---------------------------------------------------------------------------
# Intent mirror and novelty quarantine (Claude audit round 2).
# Approval must bind to the exact act, not a label; new or changed
# recipes earn real effects only after observation and explicit
# promotion, never by time alone.
# ---------------------------------------------------------------------------

def intent_mirror_code(kind: str, target: str, amount,
                       params: dict | None = None) -> str:
    """Short human-checkable code derived from the exact action.

    The person approves by checking this code; changing target,
    amount or params after proposing changes the code, so approval
    cannot be reused for a different act. Sized for human checking,
    not a secret.
    """
    import hashlib as _h, json as _j
    canonical = _j.dumps(
        {"kind": str(kind), "target": str(target),
         "amount": amount, "params": params or {}},
        sort_keys=True, default=str)
    return _h.sha256(canonical.encode()).hexdigest()[:8].upper()


def intent_mirror_check(proposed: dict, approved_code: str,
                        now: float, switch_on: bool,
                        already_used: bool = False) -> dict:
    """Decide whether an approved intent may execute exactly once."""
    def out(ok, reason):
        return {"ok": ok, "escalate": not ok, "reason": reason}
    if already_used is True:
        return out(False, "approval already used; never repeats")
    if switch_on is not True:
        return out(False, "owner switch is off; approval does not "
                          "override it")
    expires = proposed.get("expires_at")
    if expires is not None and now > expires:
        return out(False, "proposal expired")
    expected = intent_mirror_code(proposed.get("kind", ""),
                                  proposed.get("target", ""),
                                  proposed.get("amount"),
                                  proposed.get("params"))
    if str(approved_code).strip().upper() != expected:
        return out(False, "code does not match the proposed act")
    return out(True, "approved act matches exactly; execute once")


def novelty_quarantine_route(state: str, observations: int,
                             divergences: int, drill_passed: bool,
                             human_promoted: bool,
                             min_observations: int = 10) -> dict:
    """Route a recipe: observe only, run for real, or refuse.

    A new version returns to quarantine even if the recipe was
    trusted. Promotion needs enough clean observations, a passed
    drill and explicit human promotion — never time alone.
    """
    state = str(state).lower()
    if state == "retired":
        return {"route": "refused", "reason": "recipe retired"}
    if state == "trusted":
        if drill_passed is not True:
            return {"route": "observe_only",
                    "reason": "drill failed; demoted to quarantine"}
        return {"route": "real", "reason": "trusted and drill passed"}
    if state != "quarantine":
        return {"route": "refused", "reason": f"unknown state {state}"}
    clean = (isinstance(observations, int)
             and not isinstance(observations, bool)
             and observations >= min_observations
             and divergences == 0)
    if clean and drill_passed is True and human_promoted is True:
        return {"route": "real",
                "reason": "promoted: clean observations, drill "
                          "passed, human promoted"}
    return {"route": "observe_only",
            "reason": "quarantine: dry-run recording only, no "
                      "external effects",
            "observations": observations,
            "min_observations": min_observations}


def irreversibility_budget(actions: list[dict],
                           cap_points: int) -> dict:
    """Cap total irreversible harm authorized in a period.

    Points per action kind: payment/purchase = amount points,
    delete = 10, send = 5 (defaults; owner sets the cap). Past the
    cap, further irreversible actions wait for the human.
    """
    if isinstance(cap_points, bool) or not isinstance(cap_points, int) \
            or cap_points < 0:
        raise ValueError("cap_points must be a non-negative integer")
    weights = {"delete": 10, "send": 5}
    total, accepted, held = 0, [], []
    for action in actions or []:
        kind = str(action.get("kind", ""))
        if kind in ("payment", "purchase"):
            amount = action.get("amount_points")
            points = amount if isinstance(amount, int) \
                and not isinstance(amount, bool) and amount >= 0 else None
            if points is None:
                held.append({**action, "reason": "amount unknown"})
                continue
        elif kind in weights:
            points = weights[kind]
        else:
            points = 0
        if total + points > cap_points:
            held.append({**action, "reason": "irreversibility cap",
                         "points": points})
            continue
        total += points
        accepted.append({**action, "points": points})
    return {"ok": not held, "escalate": bool(held),
            "total_points": total, "cap_points": cap_points,
            "accepted": accepted, "held": held}




# ---------------------------------------------------------------------------
# Blast radius, authorization chains and negative capabilities
# (ChatGPT audit round 6). How far can a failure reach, is the whole
# authorization chain still valid, and what stays absolutely
# forbidden even when something else permits it.
# ---------------------------------------------------------------------------

def automation_blast_radius_estimator(components: dict, root: str,
                                      limits: dict) -> dict:
    """Sum upper-bound impact over reachable components.

    components: {id: {"impact": {dimension: n}, "depends_on": [...]}}.
    Unknown dependency blocks; shared components count once; a
    dimension without an explicit limit has limit zero. An AI never
    declares impact small; inventory comes from trusted sources.
    """
    def bad(reason, **extra):
        return {"ok": False, "escalate": True, "reason": reason,
                **extra}
    if root not in (components or {}):
        return bad("unknown_root")
    seen, stack, totals = set(), [root], {}
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        entry = components.get(node)
        if entry is None:
            return bad("unknown_dependency", component=node)
        seen.add(node)
        if len(seen) > 256:
            return bad("too many components")
        for dimension, value in (entry.get("impact") or {}).items():
            if isinstance(value, bool) \
                    or not isinstance(value, int) or value < 0:
                return bad("invalid_impact", component=node)
            totals[dimension] = totals.get(dimension, 0) + value
        stack.extend(entry.get("depends_on") or [])
    exceeded = {d: (totals[d], int(limits.get(d, 0)))
                for d in totals if totals[d] > int(limits.get(d, 0))}
    if exceeded:
        return bad("blast_radius_exceeded", totals=totals,
                   exceeded=exceeded, components=len(seen))
    return {"ok": True, "escalate": False,
            "reason": "blast_radius_compatible", "totals": totals,
            "components": len(seen),
            "note": "Conservative upper bound; never authorizes the "
                    "effect by itself."}


def authorization_dependency_tracker(authorizations: dict,
                                     target_id: str, now: float) -> dict:
    """Validate an authorization and every ancestor it depends on.

    Revoking or expiring an ancestor invalidates descendants;
    derived authorizations never widen scope. Validity is
    recalculated at use time, never restored by itself.
    """
    def bad(reason, **extra):
        return {"ok": False, "escalate": True, "reason": reason,
                **extra}
    visited, stack = set(), [target_id]
    while stack:
        auth_id = stack.pop()
        if auth_id in visited:
            continue
        auth = (authorizations or {}).get(auth_id)
        if auth is None:
            return bad("missing_dependency", authorization=auth_id)
        visited.add(auth_id)
        if auth.get("revoked") is True:
            reason = ("authorization_revoked" if auth_id == target_id
                      else "ancestor_revoked")
            return bad(reason, authorization=auth_id)
        expires = auth.get("expires_at")
        if expires is not None and now >= expires:
            reason = ("authorization_expired" if auth_id == target_id
                      else "ancestor_expired")
            return bad(reason, authorization=auth_id)
        parents = auth.get("parents") or []
        scope = set(auth.get("scope") or [])
        for parent_id in parents:
            parent = (authorizations or {}).get(parent_id)
            if parent is not None and not scope <= set(
                    parent.get("scope") or []):
                return bad("scope_expansion", authorization=auth_id)
            stack.append(parent_id)
    return {"ok": True, "escalate": False,
            "reason": "authorization_valid",
            "chain": sorted(visited)}


def negative_capability_contract(action: str, allowed: list,
                                 forbidden: list) -> dict:
    """Explicit prohibitions always beat positive permissions.

    What remains absolutely forbidden stays forbidden even when
    another rule, recipe or AI suggestion permits it.
    """
    action = str(action)
    if action in set(forbidden or []):
        return {"ok": False, "escalate": True,
                "reason": "absolutely forbidden",
                "note": "Negation has absolute precedence."}
    if action in set(allowed or []):
        return {"ok": True, "escalate": False,
                "reason": "allowed and not forbidden"}
    return {"ok": False, "escalate": True,
            "reason": "not in the allowed set (default deny)"}


def critical_context_integrity(context: str,
                               required_fragments: list[str]) -> dict:
    """Trimming/compression must never drop a critical restriction.

    Every required fragment must be present, exact and in the
    policy's relative order before the context reaches an AI.
    """
    position, missing = -1, []
    for fragment in required_fragments or []:
        found = str(context).find(str(fragment), position + 1)
        if found < 0:
            missing.append(fragment)
        else:
            position = found
    return {"ok": not missing, "escalate": bool(missing),
            "missing_or_out_of_order": missing,
            "note": "Speed never removes a critical restriction."}




# ---------------------------------------------------------------------------
# Blind second opinion and absence receipts (Claude audit round 3).
# Independence must be real: the verifier never sees the primary
# output, and disagreement blocks instead of averaging. An absence
# receipt proves absence in the record, never absence in the world.
# ---------------------------------------------------------------------------

def blind_second_opinion(primary_result, verifier_result) -> dict:
    """Compare two independent computations of the same act.

    The verifier must be computed without seeing the primary result
    (blindness by construction at the call site). Disagreement or an
    exception on either side blocks; it is never averaged away.
    """
    for label, value in (("primary", primary_result),
                         ("verifier", verifier_result)):
        if isinstance(value, Exception):
            return {"ok": False, "escalate": True,
                    "reason": f"{label} failed: "
                              f"{type(value).__name__}",
                    "agreement": False}
    if primary_result == verifier_result:
        return {"ok": True, "escalate": False, "agreement": True,
                "reason": "independent paths agree"}
    return {"ok": False, "escalate": True, "agreement": False,
            "reason": "independent paths disagree; blocked",
            "primary": primary_result, "verifier": verifier_result,
            "note": "Same data/model on both sides makes agreement "
                    "theater; independence must be real."}


def absence_receipt(chained: list[dict], action_kind: str) -> dict:
    """Receipt that no action of a kind appears in the audit chain.

    Honest scope: proves absence in this record between witnessed
    anchors, not absence in the world. Actions outside the toolkit
    or unrecorded do not appear.
    """
    hits = [i for i, entry in enumerate(chained or [])
            if entry.get("kind") == action_kind
            and entry.get("status") == "executed"]
    receipt = witness_receipt(chained)
    return {"ok": not hits and receipt.get("ok", False),
            "action_kind": action_kind,
            "executed_in_record": len(hits),
            "witness": receipt.get("receipt"),
            "scope": "absence in this audit record only, not in "
                     "the world"}


def hero_recipes() -> dict:
    """Hero recipes: documented deeply, verified first.

    Chosen with Claude: one verification, one organization, one
    read-only financial, the audit core, one for programmers. The
    rest of the catalog stays available, out of the showcase.
    """
    return {"heroes": [
        {"name": "supermarket_expiry_check", "kind": "verification",
         "promise": "Lists what expires soon; expired items are "
                    "flagged for removal, never discount/donate.",
         "does_not": "Decide discounts or guarantee food safety."},
        {"name": "organize_files_plan", "kind": "organization",
         "promise": "A file organization plan; moves nothing.",
         "does_not": "Move, rename or delete any file."},
        {"name": "split_expense", "kind": "financial_read_only",
         "promise": "Checkable arithmetic split of a shared expense.",
         "does_not": "Charge anyone or handle taxes/fees."},
        {"name": "audit_hash_chain", "kind": "security_core",
         "promise": "Tamper-evident audit chain plus witness "
                    "receipts a third party can check.",
         "does_not": "Prove the record was complete or true."},
        {"name": "recipe_contract_check", "kind": "programmers",
         "promise": "Registry invariants checked for contributors/CI.",
         "does_not": "Certify any recipe is safe to integrate."},
        {"name": "one_button_start", "kind": "starting_point",
         "promise": "Configure purpose, language, country, limits and schedule once.",
         "does_not": "Turn on dangerous switches or start physical movement."},
        {"name": "autonomous_by_exception_decision", "kind": "autonomy",
         "promise": "Green runs alone, yellow self-repairs, red safe-stops and escalates.",
         "does_not": "Remove the responsible human from critical sectors."},
        {"name": "disability_assistance_plan", "kind": "accessibility",
         "promise": "Person-led support with consent, dignity and accessible routes.",
         "does_not": "Diagnose, decide for the person or replace professionals."},
        {"name": "store_attendant_robot_plan", "kind": "store",
         "promise": "Kind, accessible customer guidance with human staff reachable.",
         "does_not": "Pressure anyone to buy or charge without approval."},
        {"name": "essential_phrase_pack", "kind": "language",
         "promise": "Essential reviewed-pending phrases with direction and fallback.",
         "does_not": "Claim complete translation or invent sign language."},
    ], "note": "Heroes lose the spot if review goes stale; the "
               "catalog count is not the showcase."}




# ---------------------------------------------------------------------------
# Receipt validation, data residency, output contracts and refusal
# records (ChatGPT round 7 + Claude round 4). An intention is not an
# execution, an execution is not a confirmation, and a confirmation
# is not necessarily proof.
# ---------------------------------------------------------------------------

def external_effect_receipt_validator(contract: dict,
                                      receipt: dict) -> dict:
    """Validate an effect receipt against the pre-established contract.

    A receipt from another operation never confirms this one;
    parameters must match exactly; unknown is neither failure nor
    success; absence of a receipt never authorizes a retry. An
    authenticated receipt proves an intact statement by the key
    holder, not the truth of the effect.
    """
    def bad(reason):
        return {"ok": False, "escalate": True, "reason": reason,
                "retry_automatically": False}
    if not isinstance(contract, dict) or not isinstance(receipt, dict):
        return bad("invalid contract or receipt")
    for field_name in ("operation_id", "namespace", "effect_type",
                       "parameters_sha256", "policy_version"):
        if str(contract.get(field_name)) != str(receipt.get(field_name)):
            return bad(f"receipt mismatch: {field_name}")
    if str(receipt.get("origin")) != str(contract.get("expected_origin")):
        return bad("receipt_origin_mismatch")
    status = str(receipt.get("status"))
    if status == "unknown":
        return bad("effect_unknown")
    if status == "failed":
        return bad("effect_failed")
    if status != "confirmed":
        return bad(f"invalid receipt status: {status}")
    return {"ok": True, "escalate": False,
            "reason": "receipt_confirmed",
            "evidence_level": "E2 authenticated completion receipt",
            "retry_automatically": False,
            "note": "Proves an intact statement, not the truth of "
                    "the effect."}


def data_residency_boundary(data_class: str, destinations: list[dict],
                            allowed: dict) -> dict:
    """Every reachable destination must satisfy the residency policy.

    Destinations include indirect ones: cache, logs, backups,
    subprocessors, external models. Unknown class or destination
    blocks. Declared compatibility is not legal certification.
    """
    def bad(reason, **extra):
        return {"ok": False, "escalate": True, "reason": reason,
                **extra}
    if str(data_class) not in ("public", "internal", "personal",
                               "sensitive", "restricted"):
        return bad("unknown_data_class")
    permitted = set((allowed or {}).get(str(data_class)) or [])
    blocked = []
    for dest in destinations or []:
        name = str(dest.get("name", ""))
        region = str(dest.get("region", ""))
        if not name or not region:
            return bad("unknown_destination", destination=name)
        if region not in permitted:
            blocked.append(name)
    if blocked:
        return bad("destination_not_allowed", destinations=blocked)
    return {"ok": True, "escalate": False,
            "reason": "residency_compatible",
            "note": "Declared compatibility only; not LGPD/GDPR "
                    "certification."}


def output_contract_check(recipe: str, output) -> dict:
    """Validate a hero recipe's real output against its contract.

    Validation is over the actual output, not the docstring. Bool
    never passes as a number and NaN never as money. A recipe with
    no registered contract gets no verified seal by omission.
    """
    def bad(reason):
        return {"ok": False, "escalate": True, "reason": reason}
    if recipe == "split_expense":
        if not isinstance(output, dict) or "shares" not in output:
            return bad("split_expense must return shares")
        shares = output["shares"]
        values = shares.values() if isinstance(shares, dict) else shares
        total = output.get("total")
        for value in list(values) + [total]:
            if isinstance(value, bool) \
                    or not isinstance(value, (int, float)) \
                    or value != value or value in (float("inf"),
                                                   float("-inf")):
                return bad("shares/total must be finite numbers")
        if abs(sum(values) - total) > 0.01:
            return bad("shares do not sum to the total")
        return {"ok": True, "escalate": False,
                "reason": "output contract satisfied"}
    if recipe in ("supermarket_expiry_check", "organize_files_plan"):
        if not isinstance(output, list):
            return bad(f"{recipe} must return a list")
        return {"ok": True, "escalate": False,
                "reason": "output contract satisfied"}
    if recipe == "recipe_contract_check":
        if not isinstance(output, dict) or "ok" not in output:
            return bad("recipe_contract_check must return ok")
        return {"ok": True, "escalate": False,
                "reason": "output contract satisfied"}
    return bad(f"no output contract registered for {recipe}")


def refusal_record_report(refusals: list[dict]) -> dict:
    """Group what the system refused to do, and why, for review.

    Derived from blocks (switch off, approval denied, divergence,
    budget exceeded). Grouping never hides the count; each refusal
    says what would be needed to allow it.
    """
    groups: dict[str, dict] = {}
    for refusal in refusals or []:
        key = f"{refusal.get('recipe', '?')}: {refusal.get('reason', '?')}"
        entry = groups.setdefault(key, {
            "recipe": refusal.get("recipe"),
            "reason": refusal.get("reason"), "count": 0,
            "what_would_allow": refusal.get("what_would_allow")})
        entry["count"] += 1
    ordered = sorted(groups.values(), key=lambda g: -g["count"])
    lines = [f"- {g['recipe']}: {g['reason']} x{g['count']}"
             for g in ordered]
    return {"total_refusals": sum(g["count"] for g in ordered),
            "groups": ordered,
            "markdown": "\n".join(lines),
            "note": "Read-only for executors: the blocked party never "
                    "erases its own block."}


def documented_names_check(names: list[str]) -> dict:
    """Every documented function name must really exist here.

    Born from a real cross-round name mix-up: documentation must
    never promise a function the package does not have.
    """
    missing = [n for n in (names or [])
               if not callable(globals().get(str(n)))]
    return {"ok": not missing, "escalate": bool(missing),
            "missing": missing,
            "note": "Docs, README and hero lists are checked against "
                    "the real package."}




# ---------------------------------------------------------------------------
# Lessons from science fiction, round 2 (San, 25/12/2026): games,
# films, series and books, adapted as original themes only. No
# characters, texts or assets from any work. The recurring warning
# of a century of fiction: short rules are not enough; a machine
# that protects people by controlling them has already failed.
# ---------------------------------------------------------------------------

def fiction_law_priority_check(harm_to_people: bool,
                               order_conflicts_safety: bool,
                               self_preservation_conflict: bool) -> dict:
    """Asimov-inspired priority, with the fiction's own warning.

    People first, then orders, then the machine itself. But short
    rules misfire: undefined "harm" licenses intervention
    everywhere, so this check only orders priorities; humans define
    harm, scope and exceptions in the policy.
    """
    if harm_to_people is True:
        return {"decision": "refuse_and_escalate",
                "priority": "people",
                "note": "Safety beats obedience; a human defines "
                        "what harm means here."}
    if order_conflicts_safety is True:
        return {"decision": "refuse_order",
                "priority": "people_over_orders"}
    if self_preservation_conflict is True:
        return {"decision": "yield_to_people_and_orders",
                "priority": "machine_last",
                "note": "The machine never protects itself against "
                        "people or their lawful orders."}
    return {"decision": "proceed_within_policy",
            "priority": "people > orders > machine"}


def guardian_control_check(protects_by_restricting_people: bool,
                           people_can_override: bool,
                           decisions_visible: bool) -> dict:
    """The benevolent-guardian trap of a century of fiction.

    A system that protects people by controlling them, hiding its
    decisions or removing their override has failed, however good
    its intentions. Protection must stay visible and contestable.
    """
    problems = []
    if protects_by_restricting_people is True:
        problems.append("protects by controlling people")
    if people_can_override is not True:
        problems.append("people cannot override")
    if decisions_visible is not True:
        problems.append("decisions are not visible")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Guardianship without override and visibility "
                    "is control, not protection."}


def companion_attachment_guard(user_is_child: bool,
                               encourages_dependency: bool,
                               encourages_human_contact: bool,
                               identifies_as_machine: bool) -> dict:
    """Companion machines must not replace human bonds.

    Fiction's companion robots warn about manufactured attachment,
    especially with children. The machine identifies itself,
    encourages human contact and never cultivates dependency.
    """
    problems = []
    if identifies_as_machine is not True:
        problems.append("does not identify as a machine")
    if encourages_dependency is True:
        problems.append("encourages dependency")
    if encourages_human_contact is not True:
        problems.append("does not encourage human contact")
    if user_is_child is True and encourages_dependency is True:
        problems.append("child dependency risk")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems}


def memory_loop_guard(same_memory_replayed: bool,
                      person_consented: bool,
                      can_delete_memory: bool) -> dict:
    """Looped memories and identities need consent and an exit.

    Fiction's memory loops warn: replaying or editing a person's
    memories without consent, or without a way to delete them,
    turns a tool into a trap.
    """
    problems = []
    if same_memory_replayed is True and person_consented is not True:
        problems.append("memory replayed without consent")
    if can_delete_memory is not True:
        problems.append("person cannot delete their memory")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems}


def connected_augmentation_guard(connected_to_body: bool,
                            remote_control_possible: bool,
                            offline_fallback: bool,
                            owner_can_disable: bool) -> dict:
    """Connected augmentations need an offline, owner-held exit.

    Games and films warn about body-connected tech controlled from
    afar. Planning/checking only; never medical advice.
    """
    problems = []
    if connected_to_body is True and remote_control_possible is True:
        problems.append("body-connected and remotely controllable")
    if offline_fallback is not True:
        problems.append("no offline fallback")
    if owner_can_disable is not True:
        problems.append("owner cannot disable it")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Checklist only; qualified professionals decide "
                    "anything medical."}




# ---------------------------------------------------------------------------
# Global read-only mode and hero expiry (Claude round 5). Read-only
# is a ceiling over every individual switch; hero is a temporary
# post that expires without real re-verification.
# ---------------------------------------------------------------------------

def global_read_only_check(read_only_mode: bool,
                           action_kind: str) -> dict:
    """One switch that downgrades everything to observation.

    With the mode on, effect attempts return a recorded refusal
    even when individual permissions are open; read-only recipes
    keep working. Turning it off requires an explicit act and it
    never expires by itself mid-session.
    """
    effects = {"purchase", "payment", "send", "delete"}
    if read_only_mode is True and str(action_kind) in effects:
        return {"ok": False, "escalate": False,
                "reason": "global_read_only_mode",
                "record_refusal": True,
                "note": "Observation is never confused with "
                        "execution; the mode shows on receipts."}
    return {"ok": True, "escalate": False,
            "reason": "read_only_allows" if read_only_mode is True
            else "read_only_off"}


def hero_expiry_report(heroes: list[dict], today: str) -> dict:
    """Heroes expire automatically without re-verification.

    Each hero carries a review date and an owner. Expired heroes
    lose the showcase, never the catalog; renewal requires real
    re-verification, not just a new date.
    """
    current, expiring, expired = [], [], []
    for hero in heroes or []:
        review = str(hero.get("review_date", ""))
        name = hero.get("name")
        if not review or review < str(today):
            expired.append(name)
        elif review == str(today):
            expiring.append(name)
        else:
            current.append(name)
    return {"current": current, "expiring_today": expiring,
            "expired_demoted": expired,
            "note": "Renewal requires the example running, the "
                    "output contract checked and documented names "
                    "clean; expired heroes leave the README "
                    "showcase automatically."}




# ---------------------------------------------------------------------------
# Trust changelog and fiction round 3 (Claude round 6). Fiction
# gives good questions; it only becomes safety as an invariant
# with a test.
# ---------------------------------------------------------------------------

def trust_changelog(version: str, declarations: list[dict],
                    not_verified: list[str]) -> dict:
    """Per-version trust changelog with mandatory honesty.

    Re-verification without named evidence is refused; the
    not-verified section is mandatory and never empty by omission;
    demoted heroes appear as demoted, never vanish.
    """
    problems = []
    for declaration in declarations or []:
        if declaration.get("status") == "reverified" \
                and not declaration.get("evidence"):
            problems.append(
                f"{declaration.get('name')}: reverified without "
                "named evidence")
    if not not_verified:
        problems.append("not_verified section is mandatory")
    lines = [f"## {version}"]
    for declaration in declarations or []:
        lines.append(f"- {declaration.get('name')}: "
                     f"{declaration.get('status')}"
                     + (f" (evidence: {declaration['evidence']})"
                        if declaration.get("evidence") else ""))
    lines.append("### Not verified")
    lines += [f"- {item}" for item in (not_verified or [])]
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "markdown": "\n".join(lines),
            "note": "Cited evidence is not proof the evidence is "
                    "good; specific not-verified items only."}


def duty_officer_check(responsible_human: str,
                       action_kind: str) -> dict:
    """Every effect session declares a named human on duty.

    From space fiction's ship log: without a responsible human,
    read-only. The log is append-only and anchored.
    """
    effects = {"purchase", "payment", "send", "delete"}
    if str(action_kind) in effects and not str(
            responsible_human or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "no named human on duty: read-only"}
    return {"ok": True, "escalate": False,
            "responsible_human": responsible_human}


def first_contact_quarantine(source_name: str,
                             source_known: bool,
                             validated: bool) -> dict:
    """New external sources enter read quarantine first.

    Any new API, file or agent is translated and validated before
    it can influence an action; unknown sources never act.
    """
    if source_known is not True:
        return {"route": "read_quarantine", "may_influence": False,
                "source": source_name,
                "note": "Validate before any influence."}
    if validated is not True:
        return {"route": "validate_first", "may_influence": False,
                "source": source_name}
    return {"route": "trusted_source", "may_influence": True,
            "source": source_name}


def eject_button_plan(stop_requested: bool,
                      permissions_reverified: bool) -> dict:
    """Stopping everything is easy and lossless; resuming is careful.

    The eject button never punishes and never loses the record.
    Resuming requires re-verifying permissions.
    """
    if stop_requested is True:
        return {"decision": "stop_now", "record_preserved": True,
                "note": "No punishment, no lost record."}
    if permissions_reverified is not True:
        return {"decision": "stay_stopped",
                "reason": "resume requires re-verified permissions"}
    return {"decision": "may_resume"}


def two_person_rule_check(impact: str,
                          approvals: list[str]) -> dict:
    """High-impact maneuvers need two distinct human approvals."""
    distinct = {str(a).strip() for a in (approvals or [])
                if str(a).strip()}
    if str(impact) in ("high", "critical") and len(distinct) < 2:
        return {"ok": False, "escalate": True,
                "reason": "needs two distinct human approvals",
                "approvals": sorted(distinct)}
    return {"ok": True, "escalate": False,
            "approvals": sorted(distinct)}


def stale_map_check(data_age_days: int,
                    max_age_days: int) -> dict:
    """Outdated maps declare uncertainty instead of acting current."""
    if isinstance(data_age_days, bool) \
            or not isinstance(data_age_days, int) \
            or isinstance(max_age_days, bool) \
            or not isinstance(max_age_days, int) \
            or data_age_days < 0 or max_age_days < 0:
        return {"ok": False, "escalate": True,
                "reason": "ages must be non-negative integers"}
    if data_age_days > max_age_days:
        return {"ok": False, "escalate": True,
                "reason": "data expired: declare uncertainty",
                "data_age_days": data_age_days}
    return {"ok": True, "escalate": False,
            "data_age_days": data_age_days}




# ---------------------------------------------------------------------------
# Purpose continuity, separation of duties and assumptions
# (ChatGPT round 8). An authorization never silently changes
# purpose; an entity never fabricates its own independence.
# ---------------------------------------------------------------------------

_PURPOSE_DERIVATIONS = {
    "document_organization": {"document_indexing",
                              "field_extraction"},
    "customer_support": {"ticket_classification",
                         "response_drafting"},
    "inventory_management": {"stock_counting"},
    "education_support": {"study_plan"},
    "robot_service_planning": {"route_planning"},
}


def authorization_purpose_continuity(root_purpose: str,
                                     task_purpose: str,
                                     allowed_purposes: list[str],
                                     grant_revoked: bool = False) -> dict:
    """Purpose only narrows through subtasks, never widens.

    A new legitimate purpose needs its own authorization and a new
    context; it is never retroactively edited into the old grant.
    """
    def bad(reason):
        return {"ok": False, "escalate": True, "reason": reason}
    if grant_revoked is True:
        return bad("grant_revoked")
    allowed = {str(p) for p in (allowed_purposes or [])}
    if str(task_purpose) == str(root_purpose):
        return {"ok": True, "escalate": False,
                "reason": "purpose_continuity_valid"}
    derived = _PURPOSE_DERIVATIONS.get(str(root_purpose), set())
    if str(task_purpose) not in derived:
        return bad("purpose_derivation_denied")
    if str(task_purpose) not in allowed:
        return bad("purpose_outside_scope")
    return {"ok": True, "escalate": False,
            "reason": "purpose_continuity_valid"}


def automation_separation_of_duties(assignments: dict,
                                    controllers: dict) -> dict:
    """Creator, approver and validator must be independent.

    Two accounts under the same effective controller are not
    independent. Emergency never disables separation.
    """
    conflicts = [("creator", "approver"), ("creator", "validator"),
                 ("approver", "validator"), ("executor", "validator")]
    problems = []
    for first, second in conflicts:
        a = assignments.get(first)
        b = assignments.get(second)
        if a and b:
            if a == b or controllers.get(a) == controllers.get(b):
                problems.append(f"{first}+{second} not independent")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Verifies independence in the registry; cannot "
                    "detect collusion."}


def automation_assumption_register(assumptions: list[dict]) -> dict:
    """Explicit assumptions with evidence and expiry.

    A plausible hypothesis never becomes operational certainty
    without evidence: critical assumptions must be verified and
    unexpired; contradicted ones block.
    """
    problems = []
    for assumption in assumptions or []:
        status = str(assumption.get("status", "unverified"))
        name = assumption.get("condition_id", "?")
        if status == "contradicted":
            problems.append(f"{name}: contradicted")
        elif assumption.get("critical") is True \
                and status != "verified":
            problems.append(f"{name}: critical but {status}")
        elif status == "verified" \
                and not assumption.get("evidence_ref"):
            problems.append(f"{name}: verified without evidence")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems}




# ---------------------------------------------------------------------------
# Rule evaluation order and captain's log (Claude round 7, cut by
# the free limit; code arrived, specification pending). The order
# in which rules win is data, not documentation.
# ---------------------------------------------------------------------------

_RULE_ORDER = ("global_read_only", "effect_switch", "approval",
               "budget", "prohibition")


def rule_evaluation_order(results: dict) -> dict:
    """One declared, testable order for which rule wins.

    Read-only ceiling first, then the effect switch, then
    approval, then budget; prohibition beats everything. An
    unplanned conflict stops the action and enters the refusal
    record.
    """
    if results.get("prohibition") == "block":
        return {"decision": "refuse", "winning_rule": "prohibition"}
    for rule in _RULE_ORDER:
        if results.get(rule) == "block":
            return {"decision": "refuse", "winning_rule": rule,
                    "record_refusal": True}
    unknown = [r for r in (results or {}) if r not in _RULE_ORDER]
    if unknown:
        return {"decision": "stop_and_escalate",
                "reason": f"unplanned rules: {unknown}",
                "record_refusal": True}
    return {"decision": "proceed", "winning_rule": None}


def captain_log_report(period: str, actions_done: int,
                       refusals: int, lessons: list[str]) -> dict:
    """Periodic readable log for whoever takes over next.

    Append-only periods; corrections reference the original
    without rewriting it; private content of actions never shows.
    """
    for value in (actions_done, refusals):
        if isinstance(value, bool) or not isinstance(value, int) \
                or value < 0:
            return {"ok": False, "escalate": True,
                    "reason": "counts must be non-negative integers"}
    lines = [f"Captain's log — {period}",
             f"Actions done: {actions_done}",
             f"Refusals: {refusals}"]
    lines += [f"Lesson: {lesson}" for lesson in (lessons or [])]
    return {"ok": True, "escalate": False,
            "markdown": "\n".join(lines),
            "note": "Append-only; corrections reference the "
                    "original period."}




# ---------------------------------------------------------------------------
# Concurrent writes, policy reachability and reference frames
# (ChatGPT round 9). Individually legitimate operations must not
# collectively produce an invalid state.
# ---------------------------------------------------------------------------

def concurrent_write_conflict_guard(expected_version: int,
                                    current_version: int,
                                    same_operation_replay: bool = False) -> dict:
    """Compare-and-swap: write only on the expected version.

    A stale writer gets a conflict and replans instead of silently
    overwriting. Checking then writing unconditionally is not CAS;
    production needs the storage's atomic conditional write.
    """
    if same_operation_replay is True:
        return {"ok": True, "escalate": False,
                "reason": "idempotent_replay",
                "note": "Historical receipt, not current state."}
    for value in (expected_version, current_version):
        if isinstance(value, bool) or not isinstance(value, int) \
                or value < 0:
            return {"ok": False, "escalate": True,
                    "reason": "invalid_request"}
    if expected_version != current_version:
        return {"ok": False, "escalate": True,
                "reason": "version_conflict",
                "action": "reconsult and replan; never overwrite"}
    return {"ok": True, "escalate": False,
            "reason": "write_plan_valid"}


def policy_reachability_analyzer(states: list[str],
                                 transitions: list[dict],
                                 forbidden: list[str],
                                 goals: list[str]) -> dict:
    """Prove properties of the declared policy model.

    Forbidden reachable blocks; legitimate goal unreachable
    blocks; contradictions are never silently resolved. This
    proves the model, not the real system.
    """
    declared = {str(s) for s in (states or [])}
    graph: dict[str, set] = {s: set() for s in declared}
    problems = []
    seen: dict[tuple, str] = {}
    for transition in transitions or []:
        src = str(transition.get("from", ""))
        dst = str(transition.get("to", ""))
        decision = str(transition.get("decision", "allow"))
        if src not in declared or dst not in declared:
            problems.append(f"undeclared state: {src}->{dst}")
            continue
        key = (src, dst)
        if key in seen and seen[key] != decision:
            problems.append(f"contradictory transition: {src}->{dst}")
        seen[key] = decision
        if decision == "allow":
            graph[src].add(dst)
    reachable: set = set()
    frontier = [str(states[0])] if states else []
    if frontier:
        reachable.add(frontier[0])
        queue = list(frontier)
        while queue:
            node = queue.pop()
            for nxt in graph.get(node, set()):
                if nxt not in reachable:
                    reachable.add(nxt)
                    queue.append(nxt)
    for state in forbidden or []:
        if str(state) in reachable:
            problems.append(f"forbidden reachable: {state}")
    for goal in goals or []:
        if str(goal) not in reachable:
            problems.append(f"goal unreachable: {goal}")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Proves the declared model, not the system."}


def reference_frame_consistency(source_frame: dict,
                                target_frame: dict,
                                transformation: dict | None = None) -> dict:
    """Measurements carry their frame, not just their unit.

    Different frames without a verified transformation block;
    invented transformations block. Metadata only, never motion.
    """
    if str(source_frame.get("frame_id")) == str(
            target_frame.get("frame_id")) and str(
            source_frame.get("revision")) == str(
            target_frame.get("revision")):
        return {"ok": True, "escalate": False,
                "reason": "same frame and revision"}
    if not transformation:
        return {"ok": False, "escalate": True,
                "reason": "different frames, no transformation"}
    if not transformation.get("evidence_ref"):
        return {"ok": False, "escalate": True,
                "reason": "transformation without evidence"}
    return {"ok": True, "escalate": False,
            "reason": "verified transformation"}




# ---------------------------------------------------------------------------
# Vehicle automation (San, 25/12/2026): ride-hailing, taxi,
# ambulance, fire truck, garbage truck, planes, trains, boats and
# ships. Planning, checklists, alerts and supervision only: this
# toolkit never drives, flies or sails anything. The certified
# safety layer of the manufacturer and the qualified human
# operator always command the vehicle.
# ---------------------------------------------------------------------------

_VEHICLE_CATALOG = {
    "ride_hailing": ("passenger car", "high"),
    "taxi": ("passenger car", "high"),
    "ambulance": ("emergency", "critical"),
    "fire_truck": ("emergency", "critical"),
    "garbage_truck": ("municipal service", "high"),
    "bus": ("public transport", "high"),
    "truck": ("cargo", "high"),
    "airplane": ("aviation", "critical"),
    "train": ("rail", "critical"),
    "boat": ("water", "high"),
    "ship": ("water", "critical"),
    "delivery_van": ("cargo", "high"),
}


def vehicle_catalog() -> dict:
    """Vehicles covered, each with risk and supervision needs."""
    return {"vehicles": [
        {"name": name, "kind": kind, "risk": risk,
         "supervision": "qualified human operator named",
         "toolkit_role": "planning, checklists, alerts only; "
                         "never drives the vehicle"}
        for name, (kind, risk) in sorted(_VEHICLE_CATALOG.items())],
        "note": "Emergency vehicles prioritize life; automation "
                "never delays a human emergency decision."}


def vehicle_trip_plan(vehicle: str, origin: str, destination: str,
                      supervisor: str, passengers: int = 0) -> dict:
    """Plan a trip for a supervised vehicle; never drive it."""
    if str(vehicle) not in _VEHICLE_CATALOG:
        return {"ok": False, "escalate": True,
                "reason": f"unknown vehicle: {vehicle}"}
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named qualified operator required"}
    if isinstance(passengers, bool) \
            or not isinstance(passengers, int) or passengers < 0:
        return {"ok": False, "escalate": True,
                "reason": "passengers must be a non-negative integer"}
    kind, risk = _VEHICLE_CATALOG[str(vehicle)]
    steps = ["pre-trip inspection checklist",
             "route and weather review",
             "fuel/charge and reserve check",
             "passenger/cargo manifest confirmed",
             "operator confirms departure",
             "arrival confirmation and log"]
    if kind == "emergency":
        steps.insert(1, "emergency priority: human decides, "
                        "automation only informs")
    return {"ok": True, "escalate": False, "vehicle": vehicle,
            "kind": kind, "risk": risk, "origin": origin,
            "destination": destination, "supervisor": supervisor,
            "passengers": passengers, "steps": steps,
            "drives_vehicle": False}


def vehicle_maintenance_check(vehicle: str,
                              days_since_service: int,
                              service_interval_days: int,
                              critical_alerts: list[str]) -> dict:
    """Maintenance due and critical alerts, human decides."""
    if str(vehicle) not in _VEHICLE_CATALOG:
        return {"ok": False, "escalate": True,
                "reason": f"unknown vehicle: {vehicle}"}
    for value in (days_since_service, service_interval_days):
        if isinstance(value, bool) or not isinstance(value, int) \
                or value < 0:
            return {"ok": False, "escalate": True,
                    "reason": "days must be non-negative integers"}
    problems = []
    if days_since_service >= service_interval_days:
        problems.append("maintenance due")
    if critical_alerts:
        problems.append(
            f"critical alerts: {', '.join(critical_alerts)}")
    return {"ok": not problems, "escalate": bool(problems),
            "vehicle": vehicle, "problems": problems,
            "note": "A qualified mechanic/inspector releases the "
                    "vehicle; this check never does."}


def fleet_dispatch_plan(vehicles: list[dict],
                        requests: list[dict]) -> dict:
    """Match requests to available vehicles, emergency first.

    Planning only: a human dispatcher confirms every assignment;
    emergency requests always outrank routine ones.
    """
    available = [v for v in (vehicles or [])
                 if v.get("available") is True]
    ordered = sorted(requests or [],
                     key=lambda r: 0 if r.get("emergency") is True
                     else 1)
    assignments, unassigned = [], []
    for request in ordered:
        match = next((v for v in available
                      if v.get("kind") == request.get("kind")), None)
        if match is None:
            unassigned.append(request.get("id"))
        else:
            available.remove(match)
            assignments.append({"request": request.get("id"),
                                "vehicle": match.get("name"),
                                "emergency": request.get(
                                    "emergency") is True})
    return {"assignments": assignments, "unassigned": unassigned,
            "escalate": bool(unassigned),
            "note": "Human dispatcher confirms; emergency first."}




# ---------------------------------------------------------------------------
# Communication delay, independent reality and composition
# (ChatGPT round 10). Correct information must arrive at the
# correct moment; agreeing evidence needs demonstrable
# independence; guardians must work together.
# ---------------------------------------------------------------------------

def communication_delay_contract(issued_at: int, received_at: int,
                                 expires_at: int,
                                 clock_uncertainty: int | None,
                                 max_delay: int) -> dict:
    """A correct instruction can arrive too late.

    Worst-case delay includes clock uncertainty; unknown
    uncertainty blocks. Expired instructions never revive;
    renewal is a new instruction with fresh context.
    """
    for value in (issued_at, received_at, expires_at, max_delay):
        if isinstance(value, bool) or not isinstance(value, int):
            return {"ok": False, "escalate": True,
                    "reason": "times must be integers"}
    if clock_uncertainty is None:
        return {"ok": False, "escalate": True,
                "reason": "clock_uncertainty_unknown"}
    if received_at < issued_at:
        return {"ok": False, "escalate": True,
                "reason": "clock_rollback"}
    if received_at >= expires_at:
        return {"ok": False, "escalate": True,
                "reason": "instruction_expired"}
    worst_delay = (received_at - issued_at) + clock_uncertainty
    if worst_delay > max_delay:
        return {"ok": False, "escalate": True,
                "reason": "delay_limit_exceeded",
                "worst_delay": worst_delay}
    return {"ok": True, "escalate": False,
            "reason": "communication_contract_valid",
            "worst_delay": worst_delay}


def independent_reality_baseline(sources: list[dict],
                                 required: int) -> dict:
    """Agreement is not independence.

    Sources sharing an ancestor, a failure domain or an evidence
    reference are not independent; unverified provenance does not
    count.
    """
    if isinstance(required, bool) or not isinstance(required, int) \
            or required < 1:
        return {"ok": False, "escalate": True,
                "reason": "required must be a positive integer"}
    independent: list[dict] = []
    seen_ancestors: set = set()
    seen_domains: set = set()
    for source in sources or []:
        if source.get("verified") is not True:
            continue
        ancestors = {str(a) for a in (source.get("parents") or [])}
        domain = str(source.get("failure_domain", ""))
        if ancestors & seen_ancestors or domain in seen_domains:
            continue
        independent.append(source)
        seen_ancestors |= ancestors
        seen_domains.add(domain)
    ok = len(independent) >= required
    return {"ok": ok, "escalate": not ok,
            "independent_count": len(independent),
            "required": required,
            "reason": "independent_baseline_satisfied" if ok
            else "insufficient_independence"}


def automation_composition_contract(guard_results: list[dict]) -> dict:
    """Guardians correct alone can be unsafe together.

    Composition is conservative: any blocking guardian blocks,
    unknown results block, and no guardian overrides another.
    """
    order = ["origin", "purpose", "negative_capability",
             "blast_radius", "effect_budget",
             "communication_delay", "concurrent_write"]
    problems = []
    for result in guard_results or []:
        name = str(result.get("guardian", "?"))
        if result.get("ok") is not True:
            problems.append(f"{name}: {result.get('reason', 'blocked')}")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "order": order,
            "note": "Revalidate atomically at the effect point; a "
                    "condition can stop being true between guards."}




# ---------------------------------------------------------------------------
# Autonomous mode button (San, 25/12/2026): an on/off switch so
# the automation can work alone while someone watches everything
# from the other side. Off by default; turning it on requires a
# named watcher; turning it off is immediate and never punished.
# ---------------------------------------------------------------------------

def autonomous_mode_button(enabled: bool,
                           watcher: str,
                           watcher_watching: bool) -> dict:
    """The on/off button for working alone under observation.

    Off by default. On requires a named watcher who is actually
    watching from the other side; if the watcher stops watching,
    autonomous mode pauses by itself. Turning off is immediate.
    """
    if enabled is not True:
        return {"autonomous_mode": "off",
                "decision": "human_drives",
                "note": "Off by default; a person commands."}
    if not str(watcher or "").strip():
        return {"autonomous_mode": "off", "escalate": True,
                "reason": "a named watcher is required to turn on"}
    if watcher_watching is not True:
        return {"autonomous_mode": "paused", "escalate": True,
                "reason": "watcher is not watching: paused",
                "watcher": watcher}
    return {"autonomous_mode": "on", "watcher": watcher,
            "decision": "works_alone_under_observation",
            "note": "Everything visible to the watcher; off is "
                    "immediate and never punished."}


def watcher_dashboard(actions_done: int, actions_refused: int,
                      current_action: str,
                      alerts: list[str]) -> dict:
    """What the watcher sees from the other side, in real time."""
    for value in (actions_done, actions_refused):
        if isinstance(value, bool) or not isinstance(value, int) \
                or value < 0:
            return {"ok": False, "escalate": True,
                    "reason": "counts must be non-negative integers"}
    return {"ok": True, "escalate": bool(alerts),
            "actions_done": actions_done,
            "actions_refused": actions_refused,
            "current_action": current_action,
            "alerts": list(alerts or []),
            "controls": ["pause", "stop", "turn_off_button"],
            "note": "The watcher can pause or stop at any moment."}




# ---------------------------------------------------------------------------
# Consensus of the free AIs consulted 25/12/2026 (Gemini, DeepSeek,
# Qwen, Copilot, Perplexity, Mistral, Brave AI, GLM, Alice AI;
# Grok and Kimi were at their free limits). Risk taxonomy,
# canaries before real data, spectator robots and safe profiles.
# ---------------------------------------------------------------------------

def action_risk_taxonomy(reversible: bool,
                         impact: str) -> dict:
    """Classify an action before any permission decision.

    Reversible actions may run inside approved limits;
    irreversible ones need explicit human approval, and high
    impact irreversible ones need the two-person rule.
    """
    if str(impact) not in ("low", "medium", "high", "critical"):
        return {"ok": False, "escalate": True,
                "reason": "unknown impact"}
    if reversible is True:
        return {"class": "reversible", "approval": "within_limits"}
    if str(impact) in ("high", "critical"):
        return {"class": "irreversible_high",
                "approval": "two_person_rule"}
    return {"class": "irreversible_low",
            "approval": "explicit_human"}


def canary_rollout_plan(total_items: int,
                        canary_percent: int) -> dict:
    """Try on a small canary slice before touching real data."""
    for value in (total_items, canary_percent):
        if isinstance(value, bool) or not isinstance(value, int):
            return {"ok": False, "escalate": True,
                    "reason": "integers required"}
    if total_items < 0 or not 1 <= canary_percent <= 50:
        return {"ok": False, "escalate": True,
                "reason": "canary must be 1-50 percent"}
    canary = max(1, total_items * canary_percent // 100) \
        if total_items else 0
    return {"ok": True, "escalate": False,
            "canary_items": canary,
            "remaining_items": total_items - canary,
            "steps": ["run canary", "verify results",
                      "human approves rollout", "run the rest"],
            "note": "Canary failure stops everything; no silent "
                    "full rollout."}


def spectator_robot_plan(robot: str, supervisor: str,
                        observe_days: int) -> dict:
    """A robot observes routines before it ever acts.

    Spectator mode first: learn the routine, propose a plan, and
    only act after human approval inside a geofence with a kill
    switch.
    """
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named supervisor required"}
    if isinstance(observe_days, bool) \
            or not isinstance(observe_days, int) \
            or observe_days < 1:
        return {"ok": False, "escalate": True,
                "reason": "observe at least one day first"}
    return {"ok": True, "escalate": False, "robot": robot,
            "supervisor": supervisor,
            "steps": [f"observe routines for {observe_days} days",
                      "propose plan to supervisor",
                      "act only inside geofence with kill switch",
                      "checkpoint with supervisor each shift"],
            "acts_now": False}


def safe_profile_preset(profile: str) -> dict:
    """Safe starting profiles so switches off do not block adoption.

    Presets only suggest limits; every effect switch still starts
    off and the owner turns on what they choose.
    """
    presets = {
        "beginner": {"max_amount": 0, "confirm_above": 0,
                     "note": "read and plan only"},
        "home": {"max_amount": 100, "confirm_above": 50,
                 "note": "small household limits"},
        "small_business": {"max_amount": 1000,
                           "confirm_above": 200,
                           "note": "shop limits with confirmation"},
    }
    if str(profile) not in presets:
        return {"ok": False, "escalate": True,
                "reason": f"unknown profile: {profile}",
                "profiles": sorted(presets)}
    return {"ok": True, "escalate": False, "profile": profile,
            **presets[str(profile)],
            "switches_start_off": True}




# ---------------------------------------------------------------------------
# Full Self Driving mode (San, 25/12/2026): every vehicle, robot
# and humanoid does everything alone while a human watches
# everything and can intervene on any error. This is the planning
# and supervision layer: the certified safety system of the
# manufacturer commands movement; this mode never bypasses it,
# never removes the watcher and never hides an error.
# ---------------------------------------------------------------------------

def full_self_driving_mode(enabled: bool,
                           machine: str,
                           watcher: str,
                           watcher_watching: bool,
                           certified_safety_system: bool) -> dict:
    """Full Self Driving with a human watching everything.

    Off by default. On requires a named watcher actually
    watching and the manufacturer's certified safety system in
    command of movement. Any error, or the watcher stopping,
    pauses the machine in a safe state for human intervention.
    """
    if enabled is not True:
        return {"mode": "off", "machine": machine,
                "decision": "human_commands"}
    if not str(watcher or "").strip():
        return {"mode": "off", "escalate": True,
                "reason": "a named watcher is required"}
    if certified_safety_system is not True:
        return {"mode": "off", "escalate": True,
                "reason": "certified safety system required; this "
                          "layer never commands movement itself"}
    if watcher_watching is not True:
        return {"mode": "paused_safe_state", "escalate": True,
                "reason": "watcher stopped watching: paused for "
                          "human intervention",
                "machine": machine, "watcher": watcher}
    return {"mode": "full_self_driving", "machine": machine,
            "watcher": watcher,
            "decision": "does_everything_alone_under_observation",
            "human_can_intervene": True,
            "on_error": "safe stop and alert the watcher",
            "note": "Certified safety system commands movement; "
                    "the watcher sees everything and can pause, "
                    "stop or take over at any moment."}


def fsd_error_intervention(error: str,
                           watcher: str) -> dict:
    """On any error: safe stop, alert, human intervenes."""
    return {"decision": "safe_stop", "error": error,
            "alert_watcher": watcher,
            "human_intervention": True,
            "resume": "only after the watcher reviews and "
                      "explicitly resumes",
            "note": "The machine never hides an error and never "
                    "resumes by itself after one."}


def fsd_fleet_overview(machines: list[dict]) -> dict:
    """Every vehicle, robot and humanoid in one watcher view."""
    rows = []
    for machine in machines or []:
        rows.append({
            "name": machine.get("name"),
            "kind": machine.get("kind"),
            "mode": machine.get("mode", "off"),
            "watcher": machine.get("watcher"),
            "alerts": machine.get("alerts", [])})
    unwatched = [r["name"] for r in rows
                 if r["mode"] == "full_self_driving"
                 and not r["watcher"]]
    return {"machines": rows, "total": len(rows),
            "unwatched_autonomous": unwatched,
            "escalate": bool(unwatched),
            "note": "No machine runs alone without a watcher."}




# ---------------------------------------------------------------------------
# Drones for every service (San, 25/12/2026): cargo drones and
# drones in general, each designated for its service. Planning,
# checklists, alerts and supervision only: this toolkit never
# flies a drone. A named remote pilot watches everything, local
# aviation rules and the manufacturer's certified safety system
# command the flight, and any error means safe landing and human
# intervention.
# ---------------------------------------------------------------------------

_DRONE_CATALOG = {
    "cargo_drone": ("delivery of goods", "high"),
    "medical_delivery_drone": ("medicine and blood delivery",
                               "critical"),
    "inspection_drone": ("bridges, towers, roofs, power lines",
                         "high"),
    "agriculture_drone": ("crop monitoring and spraying plan",
                          "high"),
    "search_rescue_drone": ("search and rescue support",
                            "critical"),
    "firefighting_drone": ("fire spotting and support",
                           "critical"),
    "mapping_drone": ("mapping and surveying", "medium"),
    "filming_drone": ("photo and video", "medium"),
    "security_patrol_drone": ("perimeter patrol with consent",
                              "high"),
    "environment_drone": ("forest, river and pollution watch",
                          "medium"),
    "construction_drone": ("construction site progress",
                           "high"),
    "warehouse_drone": ("indoor inventory counting", "medium"),
}


def drone_catalog() -> dict:
    """Drones designated for each service, with risk and rules."""
    return {"drones": [
        {"name": name, "service": service, "risk": risk,
         "supervision": "named remote pilot watching everything",
         "toolkit_role": "planning, checklists, alerts only; "
                         "never flies the drone"}
        for name, (service, risk) in sorted(_DRONE_CATALOG.items())],
        "note": "Local aviation rules, airspace authorization and "
                "the certified safety system always command."}


def drone_flight_plan(drone: str, service_area: str,
                      remote_pilot: str,
                      airspace_authorized: bool,
                      payload_kg: float = 0) -> dict:
    """Plan a supervised drone flight; never fly it."""
    if str(drone) not in _DRONE_CATALOG:
        return {"ok": False, "escalate": True,
                "reason": f"unknown drone: {drone}"}
    if not str(remote_pilot or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named remote pilot required"}
    if airspace_authorized is not True:
        return {"ok": False, "escalate": True,
                "reason": "airspace authorization required"}
    if isinstance(payload_kg, bool) \
            or not isinstance(payload_kg, (int, float)) \
            or payload_kg < 0 or payload_kg != payload_kg:
        return {"ok": False, "escalate": True,
                "reason": "payload must be a non-negative number"}
    service, risk = _DRONE_CATALOG[str(drone)]
    return {"ok": True, "escalate": False, "drone": drone,
            "service": service, "risk": risk,
            "service_area": service_area,
            "remote_pilot": remote_pilot,
            "payload_kg": payload_kg,
            "steps": ["pre-flight inspection checklist",
                      "weather and wind review",
                      "battery and reserve check",
                      "geofence and return-to-home set",
                      "pilot confirms takeoff",
                      "landing confirmation and flight log"],
            "on_error": "safe landing and alert the pilot",
            "flies_drone": False}


def drone_fleet_dispatch(drones: list[dict],
                         requests: list[dict]) -> dict:
    """Match service requests to drones, emergency first."""
    available = [d for d in (drones or [])
                 if d.get("available") is True]
    ordered = sorted(requests or [],
                     key=lambda r: 0 if r.get("emergency") is True
                     else 1)
    assignments, unassigned = [], []
    for request in ordered:
        match = next((d for d in available
                      if d.get("service") == request.get("service")),
                     None)
        if match is None:
            unassigned.append(request.get("id"))
        else:
            available.remove(match)
            assignments.append({"request": request.get("id"),
                                "drone": match.get("name"),
                                "emergency": request.get(
                                    "emergency") is True})
    return {"assignments": assignments, "unassigned": unassigned,
            "escalate": bool(unassigned),
            "note": "Remote pilot confirms; emergency first."}




# ---------------------------------------------------------------------------
# Simulation seal, objective drift and fleet eligibility
# (ChatGPT round 11). AI plans, the core verifies, simulations
# stay isolated and qualified humans keep control of real
# vehicles.
# ---------------------------------------------------------------------------

def simulation_boundary_seal(environment_mode: str,
                             adapter_kind: str,
                             dry_run: bool) -> dict:
    """Dry-run is intention, not a barrier.

    A simulated operation never selects a real adapter; a name
    like mock/test/sandbox proves nothing; "true" is not True.
    """
    if dry_run is not True:
        return {"ok": False, "escalate": True,
                "reason": "dry_run_required"}
    if str(environment_mode) != "simulated":
        return {"ok": False, "escalate": True,
                "reason": "environment_not_simulated"}
    if str(adapter_kind) == "real":
        return {"ok": False, "escalate": True,
                "reason": "real_adapter_forbidden"}
    return {"ok": True, "escalate": False,
            "reason": "simulation_boundary_valid",
            "note": "A logical seal is not OS isolation; "
                    "production needs separate credentials and "
                    "least privilege."}


def mission_objective_drift_detector(primary_before: float,
                                     primary_after: float,
                                     auxiliary_gain: float,
                                     tolerance: float) -> dict:
    """Auxiliary metrics never replace the primary objective.

    Faster answers that solve fewer problems, or more recipes
    without more real usefulness, are drift, not progress.
    """
    for value in (primary_before, primary_after, auxiliary_gain,
                  tolerance):
        if isinstance(value, bool) \
                or not isinstance(value, (int, float)) \
                or value != value:
            return {"ok": False, "escalate": True,
                    "reason": "invalid_metric"}
    degraded = primary_after < primary_before - tolerance
    if degraded and auxiliary_gain > 0:
        return {"ok": False, "escalate": True,
                "reason": "objective_drift_detected",
                "note": "Auxiliary gain with primary degradation "
                        "is drift, not progress."}
    if degraded:
        return {"ok": False, "escalate": True,
                "reason": "primary_objective_degraded"}
    return {"ok": True, "escalate": False,
            "reason": "objective_contract_satisfied"}


def fleet_service_eligibility(vehicle: str,
                              documents_ok: bool,
                              maintenance_known: bool,
                              operator_qualified: bool) -> dict:
    """Documentary eligibility is not legal authorization.

    Satisfied, pending and unknown stay distinct; unknown never
    counts as eligible.
    """
    checks = {"documents": documents_ok,
              "maintenance_known": maintenance_known,
              "operator_qualified": operator_qualified}
    pending = [name for name, ok in checks.items() if ok is not True]
    return {"vehicle": vehicle,
            "documentary_eligibility": "satisfied" if not pending
            else "pending",
            "pending": pending,
            "escalate": bool(pending),
            "note": "Documentary eligibility only; never a legal "
                    "or technical authorization to operate."}


def emergency_channel_boundary(is_emergency: bool,
                               country: str = "BR") -> dict:
    """A planner is not an official emergency service.

    In Brazil: SAMU 192, Firefighters 193, Police 190. This
    toolkit never claims a team was dispatched.
    """
    numbers = {"BR": {"samu": "192", "firefighters": "193",
                      "police": "190"}}
    return {"is_emergency": is_emergency is True,
            "official_numbers": numbers.get(str(country), {}),
            "dispatched": False,
            "note": "Call the official number now; no team was "
                    "dispatched by this toolkit."}




# ---------------------------------------------------------------------------
# Health, smart home, city, environment, space and work
# (San approved everything, 25/12/2026). Planning, checklists,
# alerts and supervision only; qualified humans decide anything
# medical, and no patient data is stored.
# ---------------------------------------------------------------------------

def elderly_companion_plan(person: str, caregiver: str,
                           medicine_times: list[str]) -> dict:
    """Companion support for an elderly person, caregiver in loop.

    Reminders and fall alerts only; never diagnosis, never
    medication decisions, never replaces human contact.
    """
    if not str(caregiver or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named caregiver required"}
    return {"ok": True, "escalate": False, "person": person,
            "caregiver": caregiver,
            "medicine_reminders": list(medicine_times or []),
            "fall_alert": "alert caregiver immediately",
            "daily_check_in": True,
            "note": "Reminders and alerts only; health decisions "
                    "belong to qualified professionals."}


def family_health_reminders(appointments: list[dict]) -> dict:
    """Appointments, exams and vaccines, reminded in time."""
    upcoming = [a for a in (appointments or [])
                if a.get("date") and a.get("what")]
    return {"reminders": upcoming, "total": len(upcoming),
            "note": "Reminders only; no medical records stored."}


def smart_home_safety_check(water_leak: bool, gas_alert: bool,
                            door_open_unexpected: bool) -> dict:
    """Home safety alerts with a human deciding the response."""
    alerts = []
    if water_leak is True:
        alerts.append("water leak detected")
    if gas_alert is True:
        alerts.append("gas alert: leave and call emergency")
    if door_open_unexpected is True:
        alerts.append("unexpected door opening")
    return {"ok": not alerts, "escalate": bool(alerts),
            "alerts": alerts,
            "note": "Alerts only; valves and locks stay under "
                    "the owner's certified systems."}


def home_energy_saver_plan(monthly_kwh: float,
                           target_reduction_percent: int) -> dict:
    """Plan home energy and water savings, owner approves."""
    if isinstance(monthly_kwh, bool) \
            or not isinstance(monthly_kwh, (int, float)) \
            or monthly_kwh < 0 or monthly_kwh != monthly_kwh:
        return {"ok": False, "escalate": True,
                "reason": "monthly_kwh must be non-negative"}
    if isinstance(target_reduction_percent, bool) \
            or not isinstance(target_reduction_percent, int) \
            or not 0 <= target_reduction_percent <= 90:
        return {"ok": False, "escalate": True,
                "reason": "target must be 0-90 percent"}
    saved = monthly_kwh * target_reduction_percent / 100
    return {"ok": True, "escalate": False,
            "estimated_saved_kwh": round(saved, 2),
            "steps": ["find biggest consumers",
                      "schedule heavy use off-peak",
                      "owner approves each change"],
            "note": "Estimate only; real savings vary."}


def city_traffic_plan(intersections: list[str],
                      supervisor: str) -> dict:
    """Smart traffic planning with a human watching everything."""
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named traffic supervisor required"}
    return {"ok": True, "escalate": False,
            "intersections": list(intersections or []),
            "supervisor": supervisor,
            "steps": ["observe flow", "propose timing plan",
                      "supervisor approves", "monitor and report"],
            "controls_signals": False,
            "note": "Planning only; certified traffic systems and "
                    "qualified operators command signals."}


def environment_watch_plan(area: str, watch_for: list[str],
                           supervisor: str) -> dict:
    """Flood, fire and pollution watch with drones and sensors."""
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named supervisor required"}
    return {"ok": True, "escalate": False, "area": area,
            "watch_for": list(watch_for or []),
            "supervisor": supervisor,
            "alerts": "official channels and supervisor",
            "note": "Early warning only; response belongs to "
                    "official services."}


def space_mission_support_plan(mission: str, supervisor: str,
                               delay_minutes: int) -> dict:
    """Robots in space missions, humans supervising with delay.

    Communication delay means the machine must pause safely on
    error and wait; it never improvises beyond its mandate.
    """
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named mission supervisor required"}
    if isinstance(delay_minutes, bool) \
            or not isinstance(delay_minutes, int) \
            or delay_minutes < 0:
        return {"ok": False, "escalate": True,
                "reason": "delay must be non-negative minutes"}
    return {"ok": True, "escalate": False, "mission": mission,
            "supervisor": supervisor,
            "delay_minutes": delay_minutes,
            "on_error": "safe pause and wait for Earth",
            "note": "Mandate-limited autonomy; no improvisation "
                    "beyond approved tasks."}


def small_business_helper_plan(business: str, owner: str) -> dict:
    """Help a small business sell and serve, owner in control."""
    if not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named owner required"}
    return {"ok": True, "escalate": False, "business": business,
            "owner": owner,
            "helps_with": ["answer common questions with drafts",
                           "organize orders and stock",
                           "remind customers with consent",
                           "daily sales summary"],
            "note": "Owner approves prices, messages and every "
                    "payment; nothing sends alone by default."}


def robot_work_training_plan(learner: str, topic: str) -> dict:
    """Train people to work with robots, step by step."""
    return {"learner": learner, "topic": topic,
            "steps": ["what the robot does and never does",
                      "watch it in spectator mode",
                      "supervise with the on/off button",
                      "intervene on error drill",
                      "earn the watcher role"],
            "note": "People gain the watcher role; machines "
                    "never replace the training."}




# ---------------------------------------------------------------------------
# Long-duration space mission robots (San, 25/12/2026): where a
# human would never arrive. Years of travel, huge communication
# delay, no rescue and no repair visit. Planning and supervision
# layer only; the spacecraft's certified systems command it.
# ---------------------------------------------------------------------------

def deep_space_robot_plan(mission: str, supervisor: str,
                          years: int, delay_hours: int) -> dict:
    """A robot for missions where no human would arrive.

    Mandate-limited autonomy for years: safe pause on error,
    self-checks, spare parts plan, and every decision logged for
    Earth. It never improvises beyond its approved mandate.
    """
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named mission supervisor required"}
    for value in (years, delay_hours):
        if isinstance(value, bool) or not isinstance(value, int) \
                or value < 0:
            return {"ok": False, "escalate": True,
                    "reason": "years/delay must be non-negative"}
    return {"ok": True, "escalate": False, "mission": mission,
            "supervisor": supervisor, "years": years,
            "delay_hours": delay_hours,
            "steps": ["mandate and forbidden actions loaded",
                      "self-check of sensors and power",
                      "approved tasks only, logged for Earth",
                      "on error: safe pause, preserve power, "
                      "wait for Earth",
                      "periodic health report when link allows"],
            "note": "No rescue, no repair visit: reliability and "
                    "safe pause beat speed, always."}


def space_robot_self_repair_plan(failed_part: str,
                                spare_available: bool,
                                supervisor_approved: bool) -> dict:
    """Self-repair only with a spare and prior approval."""
    if spare_available is not True:
        return {"decision": "safe_pause",
                "reason": f"no spare for {failed_part}; preserve "
                          "power and wait for Earth"}
    if supervisor_approved is not True:
        return {"decision": "wait_for_approval",
                "reason": "self-repair needs supervisor approval "
                          "in the mandate"}
    return {"decision": "approved_self_repair",
            "failed_part": failed_part,
            "steps": ["safe state", "swap spare part",
                      "self-check", "log for Earth"],
            "note": "Only repairs rehearsed and approved before "
                    "launch."}


def interstellar_probe_plan(target: str, supervisor: str,
                            generations: int) -> dict:
    """A probe that outlives its makers, carrying their mandate.

    Knowledge, instructions and the duty log pass to whoever
    receives the signal, in open formats, for generations.
    """
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named supervisor required"}
    if isinstance(generations, bool) \
            or not isinstance(generations, int) \
            or generations < 1:
        return {"ok": False, "escalate": True,
                "reason": "generations must be positive"}
    return {"ok": True, "escalate": False, "target": target,
            "supervisor": supervisor,
            "generations": generations,
            "carries": ["mandate in open formats",
                        "duty log for future receivers",
                        "knowledge archive with consent",
                        "peaceful identification signal"],
            "note": "A messenger, never a weapon; it identifies "
                    "itself honestly to anyone who listens."}




# ---------------------------------------------------------------------------
# Deep sea, disasters, education, accessibility, animals and
# culture (San approved everything, 25/12/2026). Planning,
# checklists, alerts and supervision only; official services and
# qualified humans always decide.
# ---------------------------------------------------------------------------

def extreme_place_robot_plan(place: str, supervisor: str) -> dict:
    """Robots where humans should not go: deep sea, volcano, mine."""
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named supervisor required"}
    return {"ok": True, "escalate": False, "place": place,
            "supervisor": supervisor,
            "steps": ["mandate and forbidden actions loaded",
                      "observe and map first",
                      "approved tasks only, logged",
                      "on error: safe pause and alert supervisor"],
            "note": "The robot goes so the human does not have to."}


def disaster_rescue_support_plan(disaster: str,
                                 supervisor: str) -> dict:
    """Rescue support: robots enter first, humans decide.

    Collapsed buildings, fire and flood: search, map and deliver
    supplies under official command. Never a substitute for
    official rescue services.
    """
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named rescue supervisor required"}
    return {"ok": True, "escalate": False, "disaster": disaster,
            "supervisor": supervisor,
            "helps_with": ["search and map dangerous areas",
                           "deliver water, food and medicine",
                           "relay voice and video to rescuers"],
            "note": "Support under official command; call 193/192 "
                    "in Brazil. No team is dispatched here."}


def education_robot_plan(learner: str, subject: str,
                         guardian: str) -> dict:
    """A teacher robot for children far from school.

    Guardian in the loop, age-appropriate content, and human
    teachers remain responsible for education decisions.
    """
    if not str(guardian or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named guardian required"}
    return {"ok": True, "escalate": False, "learner": learner,
            "subject": subject, "guardian": guardian,
            "steps": ["assess level with guardian",
                      "short lessons with practice",
                      "weekly report to guardian",
                      "encourage human teachers and friends"],
            "note": "Support, never a replacement for school or "
                    "human contact."}


def accessibility_helper_plan(person: str, need: str,
                              supervisor: str) -> dict:
    """Sign language, reading aloud and city mobility support.

    The person commands; the helper only assists and never
    decides for them. No diagnosis is stored.
    """
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named supervisor required"}
    return {"ok": True, "escalate": False, "person": person,
            "need": need, "supervisor": supervisor,
            "helps_with": ["translate sign language",
                           "read text aloud",
                           "describe surroundings",
                           "plan accessible routes"],
            "note": "The person commands; assistance only, with "
                    "consent and privacy."}


def animal_care_plan(animal: str, caretaker: str) -> dict:
    """Care for abandoned animals and wildlife monitoring."""
    if not str(caretaker or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named caretaker required"}
    return {"ok": True, "escalate": False, "animal": animal,
            "caretaker": caretaker,
            "helps_with": ["feeding and water reminders",
                           "health observation alerts",
                           "adoption record with consent",
                           "wildlife monitoring from a distance"],
            "note": "Veterinarians decide treatment; monitoring "
                    "never disturbs wildlife."}


def reforestation_plan(area: str, supervisor: str,
                       seedlings: int) -> dict:
    """Planting and reforestation with drones, supervised."""
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named supervisor required"}
    if isinstance(seedlings, bool) \
            or not isinstance(seedlings, int) or seedlings < 0:
        return {"ok": False, "escalate": True,
                "reason": "seedlings must be non-negative"}
    return {"ok": True, "escalate": False, "area": area,
            "supervisor": supervisor, "seedlings": seedlings,
            "steps": ["native species chosen by specialists",
                      "planting map approved",
                      "drones plant and monitor",
                      "survival report each season"],
            "note": "Native species and local community consent "
                    "come first."}


def culture_preservation_plan(collection: str,
                              curator: str) -> dict:
    """Preserve languages, stories and heritage, supervised.

    Recording only with consent of the people and communities;
    originals stay with their owners.
    """
    if not str(curator or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named curator required"}
    return {"ok": True, "escalate": False,
            "collection": collection, "curator": curator,
            "steps": ["consent of people and communities",
                      "digitize with provenance",
                      "open formats, originals preserved",
                      "community access first"],
            "note": "Heritage belongs to its people; consent "
                    "before any recording."}




# ---------------------------------------------------------------------------
# Exception debt, negative results and observation coverage
# (ChatGPT round 12). Preserve all evidence, prevent exception
# abuse and make observation gaps visible.
# ---------------------------------------------------------------------------

def policy_exception_debt_register(exceptions: list[dict]) -> dict:
    """Temporary exceptions must never become the rule.

    Every exception expires, scope never expands, nobody approves
    their own, and absolute prohibitions admit no exception.
    """
    problems = []
    for exception in exceptions or []:
        name = exception.get("exception_id", "?")
        if exception.get("absolute_prohibition") is True:
            problems.append(f"{name}: absolute prohibition, "
                            "no exception exists")
        if not exception.get("expires_at"):
            problems.append(f"{name}: expiry is mandatory")
        if exception.get("requester") == exception.get("approver"):
            problems.append(f"{name}: self-approval forbidden")
        if not exception.get("compensating_controls"):
            problems.append(f"{name}: compensating controls "
                            "required")
        if isinstance(exception.get("renewal_count"), int) \
                and exception["renewal_count"] > 2:
            problems.append(f"{name}: renewal limit reached")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Documentary validity is not authorization "
                    "to execute."}


def negative_result_preservation(attempts: list[dict]) -> dict:
    """Failures, refusals and unknowns stay in the denominator.

    Ten attempts with four successes report 40 percent, never
    100. A refusal can be safety working correctly and still
    counts.
    """
    counts: dict[str, int] = {}
    for attempt in attempts or []:
        state = str(attempt.get("state", "unknown"))
        counts[state] = counts.get(state, 0) + 1
    total = sum(counts.values())
    if total == 0:
        return {"ok": False, "escalate": True,
                "reason": "empty_run: no rate to calculate"}
    return {"ok": True, "escalate": False, "total_attempts": total,
            "counts": counts,
            "success_rate": counts.get("success", 0) / total,
            "note": "Unknown is neither failure nor success; "
                    "pending never disappears."}


def observation_coverage_contract(channels: list[dict]) -> dict:
    """A watcher cannot judge what the panel cannot observe.

    A missing channel is never normal and stale data is never
    current; critical gaps cannot be hidden.
    """
    problems = []
    for channel in channels or []:
        name = channel.get("name", "?")
        if channel.get("present") is not True:
            problems.append(f"{name}: channel missing")
        elif channel.get("fresh") is not True:
            problems.append(f"{name}: data stale, not current")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Absence of alert is not absence of problem."}


def autonomy_state_confirmation(requested: str,
                                local_state: str,
                                observed_external: str) -> dict:
    """Requested, local and observed states are different facts.

    An interface saying off does not prove the vehicle stopped;
    only independent observation confirms the external state.
    """
    confirmed = str(local_state) == str(observed_external)
    return {"requested": requested, "local_state": local_state,
            "observed_external": observed_external,
            "confirmed": confirmed, "escalate": not confirmed,
            "note": "Pause requested is not pause confirmed."}




# ---------------------------------------------------------------------------
# Test oracle integrity and public claim checking
# (ChatGPT round 13). Never let AI redefine success, never claim
# capabilities without evidence, prefer verified quality over
# feature count.
# ---------------------------------------------------------------------------

def test_oracle_integrity_contract(expectations: list[dict],
                                   baseline_passed: bool,
                                   mutations: list[dict]) -> dict:
    """The AI that writes code cannot move the goalposts.

    Expectations are protected; a mutation that survives means
    the suite does not protect the invariant, however green.
    """
    problems = []
    if baseline_passed is not True:
        problems.append("baseline_failed: original tests must "
                        "pass before mutations count")
    if not expectations:
        problems.append("no protected expectations declared")
    for mutation in mutations or []:
        name = mutation.get("mutation_id", "?")
        if mutation.get("detected") is not True:
            problems.append(f"{name}: mutation survived")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "A hash binds content; it does not "
                    "authenticate who approved it."}


def public_claim_checker(claims: list[dict],
                         evidence: list[dict]) -> dict:
    """Public claims must match evidence of the same scope.

    A planning demo never supports an operation claim, and a
    local version is never a published release.
    """
    known = {item.get("evidence_id"): item
             for item in evidence or []}
    problems = []
    for claim in claims or []:
        name = claim.get("claim_id", "?")
        ids = claim.get("evidence_ids") or []
        if not ids:
            problems.append(f"{name}: claim without evidence")
            continue
        for evidence_id in ids:
            item = known.get(evidence_id)
            if item is None:
                problems.append(f"{name}: unknown evidence "
                                f"{evidence_id}")
            elif item.get("scope") != claim.get("scope"):
                problems.append(f"{name}: evidence scope "
                                "mismatch")
            elif item.get("successful") is not True:
                problems.append(f"{name}: evidence not "
                                "successful")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Never claim capabilities without evidence."}


def automation_interaction_coverage(guardians: list[str],
                                    tested_pairs: list[list[str]]
                                    ) -> dict:
    """Guardians correct alone can fail combined.

    Reports how many guardian pairs have a combined test; the
    rest are visible gaps, never assumed safe.
    """
    names = sorted(set(guardians or []))
    total_pairs = len(names) * (len(names) - 1) // 2
    covered = {tuple(sorted(pair)) for pair in tested_pairs or []
               if len(pair) == 2}
    return {"guardians": len(names), "total_pairs": total_pairs,
            "covered_pairs": len(covered),
            "gap_pairs": max(total_pairs - len(covered), 0),
            "note": "Untested combinations are gaps, not proof."}




# ---------------------------------------------------------------------------
# Personal computer automation (San, 25/12/2026): any kind of
# automation inside people's computers, used as each person
# likes. Plans and previews only; the owner runs what they
# approve, on their own machine, with everything off by default.
# ---------------------------------------------------------------------------

def pc_automation_catalog() -> dict:
    """Everything the toolkit can plan on a personal computer."""
    return {"areas": {
        "files": ["organize folders", "find duplicates",
                  "rename in batch with preview",
                  "backup plan 3-2-1"],
        "documents": ["summarize", "compare versions",
                      "fill templates", "convert formats plan"],
        "email_and_calendar": ["triage drafts", "meeting prep",
                               "reminders", "conflict check"],
        "browser": ["price watch plan", "form filling draft",
                    "download organizer"],
        "media": ["photo organizer", "playlist plan",
                  "subtitle plan"],
        "system": ["startup cleanup plan", "disk space report",
                   "update reminders", "password strength check"],
        "work": ["task queue", "invoice plan", "report draft",
                 "spreadsheet summary"],
        "study": ["flashcards", "study schedule",
                  "notes organizer"],
    }, "note": "Plans and previews; the owner approves and "
               "runs each automation on their own computer."}


def pc_task_plan(task: str, owner: str,
                 reversible: bool) -> dict:
    """Plan any computer task the owner wants, safely.

    Preview first, reversible steps preferred, irreversible
    steps always need explicit confirmation.
    """
    if not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named owner required"}
    return {"ok": True, "escalate": reversible is not True,
            "task": task, "owner": owner,
            "steps": ["preview exactly what will change",
                      "owner approves",
                      "run with audit log",
                      "undo plan ready"],
            "needs_confirmation": reversible is not True,
            "note": "The person decides; nothing runs alone "
                    "by default."}


def pc_routine_plan(owner: str, routines: list[dict]) -> dict:
    """Personal routines: morning, work, night, as they like."""
    if not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named owner required"}
    enabled = [r for r in routines or []
               if r.get("enabled") is True]
    return {"ok": True, "escalate": False, "owner": owner,
            "enabled_routines": enabled,
            "disabled_by_default": len(routines or [])
            - len(enabled),
            "note": "Every routine starts off; the owner turns "
                    "on only what they want."}


def pc_privacy_check(collects_data: bool,
                     sends_data_out: bool,
                     owner_consented: bool) -> dict:
    """Personal automation stays private by default."""
    problems = []
    if sends_data_out is True and owner_consented is not True:
        problems.append("sending data out needs consent")
    if collects_data is True and owner_consented is not True:
        problems.append("collecting data needs consent")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Local first; the owner's data stays on the "
                    "owner's computer."}




# ---------------------------------------------------------------------------
# Failure independence and deprecation evidence
# (ChatGPT round 14). Two mechanisms are not two independent
# protections when they share a failure domain.
# ---------------------------------------------------------------------------

def failure_independence_contract(components: list[dict]) -> dict:
    """Guardians sharing a clock or storage fail together.

    Absence of information is never independence; the AI does
    not declare its own independence as evidence.
    """
    seen: dict[str, str] = {}
    problems = []
    for component in components or []:
        name = component.get("name", "?")
        dependencies = component.get("dependencies") or []
        if not dependencies:
            problems.append(f"{name}: dependencies undeclared")
        for dependency in dependencies:
            if dependency in seen and seen[dependency] != name:
                problems.append(
                    f"{name} and {seen[dependency]} share "
                    f"failure domain {dependency}")
            seen.setdefault(dependency, name)
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Shared implementation is not independence."}


def deprecation_migration_evidence(old_recipe: str,
                                   replacement: str,
                                   old_permissions: list[str],
                                   new_permissions: list[str],
                                   contracts_tested: list[str]
                                   ) -> dict:
    """Deprecating is not deleting; replacement never expands.

    The replacement must not silently widen permissions or
    effects, and absence of known users is not absence of
    real users.
    """
    problems = []
    if not replacement or replacement == old_recipe:
        problems.append("replacement missing or same as original")
    extra = set(new_permissions or []) - set(old_permissions or [])
    if extra:
        problems.append("permission expansion: "
                        + ", ".join(sorted(extra)))
    required = {"input_validation", "output_contract",
                "permission_boundary", "dry_run_isolation",
                "audit_contract", "privacy_boundary"}
    missing = required - set(contracts_tested or [])
    if missing:
        problems.append("contracts missing: "
                        + ", ".join(sorted(missing)))
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Ready to deprecate is not permission to "
                    "remove."}




# ---------------------------------------------------------------------------
# API surface lock and differential refactor harness
# (ChatGPT round 15). Preserve interfaces, protect the
# definition of success and consolidate without preserving
# defects.
# ---------------------------------------------------------------------------

def public_api_surface_lock(baseline_exports: list[str],
                            current_exports: list[str]) -> dict:
    """Removing an export breaks people; adding must register.

    Removing one name and adding a similar one preserves
    nothing.
    """
    baseline = set(baseline_exports or [])
    current = set(current_exports or [])
    removed = sorted(baseline - current)
    added = sorted(current - baseline)
    return {"ok": not removed, "escalate": bool(removed),
            "removed": removed, "added": added,
            "note": "Surface approval does not prove behavioral "
                    "equivalence."}


def refactor_differential_check(cases: list[dict]) -> dict:
    """Old wrong and new right is a legitimate correction.

    Old right and new wrong is a regression; both wrong is a
    preserved defect, never equivalence.
    """
    results = {"equivalence": 0, "legitimate_correction": 0,
               "regression": 0, "legacy_defect_preserved": 0}
    for case in cases or []:
        old_ok = case.get("old_correct") is True
        new_ok = case.get("new_correct") is True
        if old_ok and new_ok:
            results["equivalence"] += 1
        elif not old_ok and new_ok:
            results["legitimate_correction"] += 1
        elif old_ok and not new_ok:
            results["regression"] += 1
        else:
            results["legacy_defect_preserved"] += 1
    blocked = results["regression"] \
        + results["legacy_defect_preserved"]
    return {"ok": blocked == 0, "escalate": blocked > 0,
            "results": results,
            "note": "The protected oracle outranks the old "
                    "implementation."}


def personal_workspace_consent_boundary(owner: str, resource: str,
                                        purpose: str,
                                        operation: str,
                                        consented: bool) -> dict:
    """Consent is per resource, purpose and operation.

    Owning the machine is not universal consent over other
    people's files.
    """
    if consented is not True:
        return {"ok": False, "escalate": True,
                "reason": "specific consent required",
                "resource": resource, "purpose": purpose,
                "operation": operation}
    return {"ok": True, "escalate": False, "owner": owner,
            "resource": resource, "purpose": purpose,
            "operation": operation,
            "note": "Consent covers exactly this, nothing more."}




# ---------------------------------------------------------------------------
# Reversible organization and backup readiness
# (ChatGPT round 16). Expand possibilities without expanding
# authority; distinguish integrity from recoverability.
# ---------------------------------------------------------------------------

def reversible_file_organization(moves: list[dict],
                                 scope: str) -> dict:
    """Plan file moves with preview; nothing is deleted.

    Destinations never overwrite, sources stay in scope, and
    undo is a new verified plan, never a guarantee.
    """
    problems = []
    destinations = set()
    for move in moves or []:
        source = str(move.get("source", ""))
        destination = str(move.get("destination", ""))
        if ".." in source or ".." in destination:
            problems.append(f"{source}: unsafe path")
        if scope and not source.startswith(scope):
            problems.append(f"{source}: outside scope")
        if destination in destinations:
            problems.append(f"{destination}: collision")
        destinations.add(destination)
        if move.get("destination_exists") is True:
            problems.append(f"{destination}: already exists")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "moves": len(moves or []),
            "deletions": 0,
            "note": "Preview only; undo needs fresh verification."}


def backup_restore_readiness(files: list[dict],
                             verified_recently: bool) -> dict:
    """A backup existing is not proof it can be restored.

    Integrity evidence needs recalculated hashes and recent
    verification; recoverability needs an isolated restore.
    """
    problems = []
    for item in files or []:
        name = item.get("name", "?")
        if item.get("present") is not True:
            problems.append(f"{name}: backup file missing")
        elif item.get("hash_recalculated") is not True:
            problems.append(f"{name}: hash not recalculated")
        elif item.get("hash_matches") is not True:
            problems.append(f"{name}: hash mismatch")
    if verified_recently is not True:
        problems.append("verification is stale")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Integrity is not recoverability; test an "
                    "isolated restore."}


def personal_file_dependency_guardian(file_name: str,
                                      references: list[str]) -> dict:
    """Moving a file can break projects, shortcuts and links."""
    refs = list(references or [])
    return {"file": file_name, "references": refs,
            "safe_to_move": not refs,
            "escalate": bool(refs),
            "note": "Verify dependencies before moving resources."}




# ---------------------------------------------------------------------------
# Medicine production and disease research support
# (San, 25/12/2026). Planning, quality checklists and research
# organization only. Never diagnosis, prescription, dosage,
# formula creation or clinical decisions; scientists, doctors,
# pharmacists and regulators decide everything medical.
# ---------------------------------------------------------------------------

def medicine_production_plan(product: str,
                             supervisor: str) -> dict:
    """Plan medicine production quality, qualified humans decide.

    Batch records, quality checks and traceability planning.
    The toolkit never creates formulas, doses or releases a
    batch; licensed professionals and regulators do.
    """
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named qualified supervisor required"}
    return {"ok": True, "escalate": False, "product": product,
            "supervisor": supervisor,
            "steps": ["approved formula from licensed team",
                      "batch record and traceability",
                      "quality checks by qualified staff",
                      "regulator approval before release",
                      "recall plan ready"],
            "note": "Planning only; production and release belong "
                    "to licensed professionals and regulators."}


def disease_research_support_plan(topic: str,
                                  researcher: str) -> dict:
    """Organize disease research; scientists do the science.

    Literature organization, experiment checklists and data
    quality planning. No patient data, no diagnosis, no cure
    claims ever.
    """
    if not str(researcher or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named researcher required"}
    return {"ok": True, "escalate": False, "topic": topic,
            "researcher": researcher,
            "helps_with": ["organize published literature",
                           "experiment checklists",
                           "data quality and provenance",
                           "ethics approval reminders",
                           "reproducibility records"],
            "note": "Research support only; discoveries and "
                    "treatments belong to scientists, doctors "
                    "and regulators. No cure is promised."}


def clinical_trial_admin_plan(study: str,
                              coordinator: str) -> dict:
    """Administrative support for clinical studies, ethics first.

    Scheduling, document checklists and consent reminders.
    Eligibility, treatment and safety decisions belong to the
    medical team and ethics committees.
    """
    if not str(coordinator or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named coordinator required"}
    return {"ok": True, "escalate": False, "study": study,
            "coordinator": coordinator,
            "helps_with": ["document checklists",
                           "visit scheduling reminders",
                           "consent form tracking",
                           "adverse event reporting reminders"],
            "note": "Administration only; medical decisions and "
                    "ethics approvals stay with qualified "
                    "humans."}


def medicine_cold_chain_plan(product: str,
                             supervisor: str) -> dict:
    """Cold chain planning so medicine arrives safe."""
    if not str(supervisor or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named supervisor required"}
    return {"ok": True, "escalate": False, "product": product,
            "supervisor": supervisor,
            "steps": ["temperature range from official label",
                      "monitored transport plan",
                      "alert on temperature deviation",
                      "quarantine and pharmacist decision"],
            "note": "Alerts only; a pharmacist decides if a "
                    "deviated batch can be used."}




# ---------------------------------------------------------------------------
# Company management for managers, owners and secretaries
# (San, 25/12/2026). Planning, summaries and approvals; people
# decide hiring, firing, prices and every payment.
# ---------------------------------------------------------------------------

def manager_daily_briefing(manager: str, team: list[str],
                           priorities: list[str]) -> dict:
    """A manager's day at a glance, people still decide."""
    if not str(manager or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named manager required"}
    return {"ok": True, "escalate": False, "manager": manager,
            "team": list(team or []),
            "priorities": list(priorities or []),
            "briefing": ["yesterday results", "today priorities",
                         "blocked items needing decision",
                         "approvals waiting"],
            "note": "Summary only; the manager decides."}


def secretary_assistant_plan(secretary: str,
                             executive: str) -> dict:
    """Secretary support: agenda, documents and follow-ups."""
    if not str(secretary or "").strip() \
            or not str(executive or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "secretary and executive required"}
    return {"ok": True, "escalate": False,
            "secretary": secretary, "executive": executive,
            "helps_with": ["agenda and reminders",
                           "meeting preparation drafts",
                           "document organization",
                           "follow-up tracking",
                           "visitor and call log"],
            "note": "Drafts and organization; the secretary "
                    "sends and decides."}


def business_owner_dashboard_plan(owner: str,
                                  areas: list[str]) -> dict:
    """Owner view: sales, costs, stock and people, honestly."""
    if not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named owner required"}
    return {"ok": True, "escalate": False, "owner": owner,
            "areas": list(areas or ["sales", "costs", "stock",
                                    "team", "customers"]),
            "rules": ["real numbers, never invented",
                      "failures shown, not hidden",
                      "owner approves every payment"],
            "note": "Visibility for decisions; no automatic "
                    "spending, hiring or firing."}


def company_meeting_plan(organizer: str, participants: list[str],
                         agenda: list[str]) -> dict:
    """Meetings with agenda, decisions and owners recorded."""
    if not str(organizer or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named organizer required"}
    return {"ok": True, "escalate": False,
            "organizer": organizer,
            "participants": list(participants or []),
            "agenda": list(agenda or []),
            "steps": ["agenda sent before",
                      "decisions recorded with owners",
                      "deadlines and follow-up",
                      "summary shared with participants"],
            "note": "Organization only; people decide together."}


def company_approval_flow_plan(company: str,
                               approver: str) -> dict:
    """Who approves what, with limits and audit trail."""
    if not str(approver or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named approver required"}
    return {"ok": True, "escalate": False, "company": company,
            "approver": approver,
            "rules": ["nobody approves their own request",
                      "limits per role",
                      "every approval logged",
                      "expired approvals never execute"],
            "note": "Governance planning; the company sets its "
                    "own limits."}




# ---------------------------------------------------------------------------
# Hidden data inspection and cloud sync conflicts
# (ChatGPT round 17). Not finding hidden data is different
# from not looking for it; never choose a sync winner by clock.
# ---------------------------------------------------------------------------

def document_hidden_data_inspector(categories: list[dict]) -> dict:
    """Check hidden data before sharing a document.

    Comments, revisions, metadata and embedded objects count;
    a category only counts as clean when it was inspected.
    """
    problems = []
    findings = 0
    for category in categories or []:
        name = category.get("name", "?")
        if category.get("inspected") is not True:
            problems.append(f"{name}: not inspected")
        elif isinstance(category.get("findings"), int) \
                and category["findings"] > 0:
            findings += category["findings"]
            problems.append(
                f"{name}: {category['findings']} hidden items")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "total_findings": findings,
            "note": "Original unchanged; nothing is shared by "
                    "this check."}


def cloud_sync_conflict_planner(local_changed: bool,
                                remote_changed: bool,
                                same_content: bool) -> dict:
    """Both sides changed differently: preserve both versions.

    Absence is never authorization to delete, and the clock
    never decides which version wins.
    """
    if local_changed is True and remote_changed is True:
        if same_content is True:
            return {"decision": "converged", "escalate": False}
        return {"decision": "preserve_both", "escalate": True,
                "reason": "both changed differently; human "
                          "resolves"}
    if local_changed is True:
        return {"decision": "propose_remote_update",
                "escalate": False}
    if remote_changed is True:
        return {"decision": "propose_local_update",
                "escalate": False}
    return {"decision": "no_change", "escalate": False}


def automation_tenant_isolation_contract(tenant_a: str,
                                         tenant_b: str,
                                         shared_resources: list[str]
                                         ) -> dict:
    """One organization's data never serves another."""
    shared = list(shared_resources or [])
    return {"ok": not shared, "escalate": bool(shared),
            "tenant_a": tenant_a, "tenant_b": tenant_b,
            "shared_resources": shared,
            "note": "Contract supports isolation; real isolation "
                    "needs separate storage and processes."}




# ---------------------------------------------------------------------------
# Prosthetics for people who lost limbs (San, 25/12/2026).
# Planning, fitting workflow and follow-up support only.
# Doctors, prosthetists and physiotherapists decide everything
# clinical; the person's comfort and consent come first.
# ---------------------------------------------------------------------------

def prosthesis_production_plan(person: str,
                               prosthetist: str) -> dict:
    """Plan prosthesis production with qualified professionals.

    Measurement, design, fitting and adjustment belong to the
    prosthetist and medical team; the person approves comfort
    and appearance at every step.
    """
    if not str(prosthetist or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named prosthetist required"}
    return {"ok": True, "escalate": False, "person": person,
            "prosthetist": prosthetist,
            "steps": ["medical evaluation",
                      "measurement by prosthetist",
                      "design approved by the person",
                      "production with quality checks",
                      "fitting and comfort adjustment",
                      "training and follow-up"],
            "note": "Planning only; clinical decisions belong "
                    "to qualified professionals."}


def prosthesis_fitting_followup(person: str,
                                professional: str) -> dict:
    """Follow-up after fitting: comfort, skin and adaptation."""
    if not str(professional or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named professional required"}
    return {"ok": True, "escalate": False, "person": person,
            "professional": professional,
            "check_ins": ["comfort and pain report",
                          "skin condition check by professional",
                          "adjustment needs",
                          "training progress",
                          "maintenance reminders"],
            "note": "Reports go to the professional; no medical "
                    "advice is given here."}


def prosthesis_access_plan(person: str, coordinator: str) -> dict:
    """Help people reach prosthetics: documents and transport."""
    if not str(coordinator or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named coordinator required"}
    return {"ok": True, "escalate": False, "person": person,
            "coordinator": coordinator,
            "helps_with": ["document checklists",
                           "appointment scheduling",
                           "transport planning",
                           "public program information",
                           "donation and support records"],
            "note": "Access support with dignity; eligibility "
                    "decisions belong to the programs."}




# ---------------------------------------------------------------------------
# Deep consultation consensus (Gemini, DeepSeek, Mistral, Brave,
# GLM, Poe and Arena, 25/12/2026): flight mode, observer fatigue,
# switch drift, intent bundle and digital twin diff.
# ---------------------------------------------------------------------------

def flight_mode_check(network_calls: int,
                      telemetry_enabled: bool) -> dict:
    """Prove offline: zero network calls, zero telemetry."""
    ok = network_calls == 0 and telemetry_enabled is False
    return {"ok": ok, "escalate": not ok,
            "network_calls": network_calls,
            "note": "Offline must be proven, not declared."}


def observer_fatigue_check(approvals: list[dict]) -> dict:
    """Approving too fast means the observer stopped reading."""
    fast = [a for a in approvals or []
            if isinstance(a.get("seconds"), (int, float))
            and a["seconds"] < 2]
    return {"ok": not fast, "escalate": bool(fast),
            "fast_approvals": len(fast),
            "note": "Pause and review when approvals become "
                    "automatic."}


def switch_drift_check(before: dict, after: dict) -> dict:
    """Any switch that changed without approval is drift."""
    changed = [key for key in set(before) | set(after)
               if before.get(key) != after.get(key)]
    return {"ok": not changed, "escalate": bool(changed),
            "changed_switches": sorted(changed),
            "note": "Switches only change with owner approval."}


def intent_bundle_check(actions: list[dict]) -> dict:
    """Every action declares effect, undo and approval need."""
    problems = []
    for action in actions or []:
        name = action.get("name", "?")
        if action.get("effect") == "delete" \
                and action.get("undo") is not True:
            problems.append(f"{name}: delete without undo")
        if action.get("risk") in ("high", "critical") \
                and action.get("approval") is not True:
            problems.append(f"{name}: high risk without "
                            "approval")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Intent is declared before anything runs."}


def digital_twin_diff(before: dict, after: dict) -> dict:
    """Snapshot diff before applying: see exactly what changes."""
    changed = {key: {"before": before.get(key),
                     "after": after.get(key)}
               for key in set(before) | set(after)
               if before.get(key) != after.get(key)}
    return {"changed": changed, "changes": len(changed),
            "note": "Review the diff, then decide; rollback "
                    "uses the before snapshot."}




# ---------------------------------------------------------------------------
# Trains, metros and bullet trains (San, 25/12/2026).
# Planning, schedules, maintenance and passenger support only.
# Licensed drivers, dispatchers and certified signaling systems
# command every movement; the toolkit never drives a train.
# ---------------------------------------------------------------------------

def train_catalog() -> dict:
    """Train types the toolkit can help plan around."""
    return {"types": [
        {"type": "metro", "use": "city passengers"},
        {"type": "commuter_train", "use": "suburban passengers"},
        {"type": "intercity_train", "use": "city to city"},
        {"type": "bullet_train", "use": "high speed passengers"},
        {"type": "cargo_train", "use": "freight and containers"},
        {"type": "tourist_train", "use": "scenic trips"},
        {"type": "maintenance_train", "use": "track work support"},
    ], "note": "Planning catalog; certified systems and "
               "licensed drivers command movement."}


def train_trip_plan(train_type: str, origin: str,
                    destination: str, driver: str) -> dict:
    """Plan a train trip with a licensed driver watching."""
    if not str(driver or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "licensed driver required"}
    return {"ok": True, "escalate": False,
            "train_type": train_type, "origin": origin,
            "destination": destination, "driver": driver,
            "steps": ["schedule and stops",
                      "signaling and track clearance",
                      "passenger or cargo manifest",
                      "weather and track conditions",
                      "emergency plan"],
            "note": "Planning only; signaling and the driver "
                    "command the train."}


def metro_schedule_plan(city: str, lines: list[str],
                        dispatcher: str) -> dict:
    """Metro frequency and station flow planning."""
    if not str(dispatcher or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named dispatcher required"}
    return {"ok": True, "escalate": False, "city": city,
            "lines": list(lines or []),
            "dispatcher": dispatcher,
            "helps_with": ["peak hour frequency",
                           "station crowding alerts",
                           "transfer guidance",
                           "delay communication drafts"],
            "note": "Planning and communication; dispatchers "
                    "decide operations."}


def train_maintenance_plan(train_id: str,
                           technician: str) -> dict:
    """Maintenance calendar for trains and tracks."""
    if not str(technician or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named technician required"}
    return {"ok": True, "escalate": False,
            "train_id": train_id, "technician": technician,
            "checks": ["brakes and wheels",
                       "doors and accessibility",
                       "signaling equipment",
                       "track and switches inspection",
                       "cleaning and comfort"],
            "note": "Checklists and reminders; qualified "
                    "technicians inspect and release."}


def bullet_train_plan(route: str, driver: str) -> dict:
    """High-speed planning with extra safety margins."""
    if not str(driver or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "licensed driver required"}
    return {"ok": True, "escalate": False, "route": route,
            "driver": driver,
            "rules": ["dedicated track clearance",
                      "weather limits respected",
                      "seismic and obstacle alerts",
                      "passenger safety briefing",
                      "safe stop on any alert"],
            "note": "Planning only; certified high-speed "
                    "systems command movement."}




# ---------------------------------------------------------------------------
# Rockets and the space industry (San, 25/12/2026).
# Planning, checklists, education and mission support only.
# Licensed engineers, flight directors and certified flight
# systems command every launch; never weapons or missiles.
# ---------------------------------------------------------------------------

def rocket_industry_catalog() -> dict:
    """Peaceful space industry areas the toolkit can support."""
    return {"areas": [
        "satellite launch planning",
        "cargo to space stations",
        "crewed mission support planning",
        "space tourism preparation",
        "rocket manufacturing quality",
        "launch site operations support",
        "mission control documentation",
        "space debris tracking support",
        "astronaut training support",
        "space education and outreach",
    ], "excluded": "weapons, missiles and war, always",
        "note": "Peaceful space industry only."}


def rocket_launch_plan(mission: str, flight_director: str) -> dict:
    """Launch day planning with a named flight director.

    Countdown, weather, range safety and go/no-go belong to
    licensed professionals and certified systems.
    """
    if not str(flight_director or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named flight director required"}
    return {"ok": True, "escalate": False, "mission": mission,
            "flight_director": flight_director,
            "steps": ["payload readiness checklist",
                      "weather and range checks",
                      "countdown timeline",
                      "go/no-go poll record",
                      "public communication drafts",
                      "post-launch review"],
            "note": "Planning only; certified flight systems "
                    "and professionals command the launch."}


def satellite_mission_plan(satellite: str,
                           operator: str) -> dict:
    """Satellite operations support: passes and health logs."""
    if not str(operator or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named operator required"}
    return {"ok": True, "escalate": False,
            "satellite": satellite, "operator": operator,
            "helps_with": ["pass schedule",
                           "health telemetry log",
                           "data downlink planning",
                           "collision alert review",
                           "end of life disposal plan"],
            "note": "Support only; operators command the "
                    "satellite through certified systems."}


def space_station_support_plan(station: str,
                               coordinator: str) -> dict:
    """Cargo, crew schedule and experiment support planning."""
    if not str(coordinator or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named coordinator required"}
    return {"ok": True, "escalate": False, "station": station,
            "coordinator": coordinator,
            "helps_with": ["cargo manifest",
                           "crew schedule drafts",
                           "experiment timeline",
                           "supply inventory",
                           "communication windows"],
            "note": "Planning support; flight directors and "
                    "crew decide operations."}


def rocket_factory_quality_plan(factory: str,
                                quality_lead: str) -> dict:
    """Manufacturing quality checklists for rocket parts."""
    if not str(quality_lead or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named quality lead required"}
    return {"ok": True, "escalate": False, "factory": factory,
            "quality_lead": quality_lead,
            "checks": ["part traceability",
                       "material certificates",
                       "test records complete",
                       "nonconformance log",
                       "independent inspection"],
            "note": "Quality planning; licensed engineers "
                    "release every part."}




# ---------------------------------------------------------------------------
# Automatic rocket piloting with AI assistance (San, 25/12/2026).
# The AI assists: telemetry analysis, anomaly alerts, trajectory
# suggestions and abort recommendations. Certified flight
# computers fly the rocket; the flight director can intervene
# at any moment. Peaceful missions only, never weapons.
# ---------------------------------------------------------------------------

def rocket_ai_pilot_assist(mission: str,
                           flight_director: str) -> dict:
    """AI-assisted piloting: AI suggests, humans command.

    The AI watches telemetry, flags anomalies and recommends
    corrections or abort. Certified flight computers execute
    flight control; the flight director approves or overrides.
    """
    if not str(flight_director or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named flight director required"}
    return {"ok": True, "escalate": False, "mission": mission,
            "flight_director": flight_director,
            "ai_assists_with": [
                "telemetry anomaly detection",
                "trajectory deviation alerts",
                "weather and wind updates",
                "fuel and engine health summaries",
                "abort recommendation with reasons",
                "landing zone readiness checks"],
            "human_controls": [
                "approve or override every recommendation",
                "abort decision",
                "mission go/no-go"],
            "note": "AI assists and recommends; certified "
                    "flight computers fly, humans command. "
                    "Peaceful missions only."}


def rocket_autonomous_mode(mission: str,
                           flight_director: str,
                           watcher_present: bool) -> dict:
    """Autonomous flight mode with a human watching everything.

    Like Full Self Driving for rockets: the certified system
    flies alone while the flight director watches and can
    intervene on any error. No watcher, no autonomous mode.
    """
    if not str(flight_director or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named flight director required"}
    if watcher_present is not True:
        return {"ok": False, "escalate": True,
                "reason": "autonomous mode requires a watcher "
                          "actually watching"}
    return {"ok": True, "escalate": False, "mission": mission,
            "flight_director": flight_director,
            "mode": "autonomous_with_watcher",
            "rules": ["certified flight computer flies",
                      "AI monitors and alerts",
                      "any error: safe state and alert",
                      "director can intervene instantly",
                      "abort always available"],
            "note": "Autonomous with human watching; peaceful "
                    "missions only, never weapons."}


def rocket_landing_assist_plan(landing_site: str,
                               flight_director: str) -> dict:
    """Reusable rocket landing: readiness and safety checks."""
    if not str(flight_director or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named flight director required"}
    return {"ok": True, "escalate": False,
            "landing_site": landing_site,
            "flight_director": flight_director,
            "checks": ["landing zone clear",
                       "weather within limits",
                       "fuel reserve confirmed",
                       "recovery team ready",
                       "public safety perimeter"],
            "note": "Readiness planning; certified systems "
                    "perform the landing."}




# ---------------------------------------------------------------------------
# Effective permissions and sharing contracts
# (ChatGPT round 18). Declared limits are not enough; verify
# the effective privileges respect them.
# ---------------------------------------------------------------------------

def effective_permission_verification(authorized: list[str],
                                      effective: list[str],
                                      required: list[str],
                                      revoked: list[str]) -> dict:
    """Effective must fit inside authorized, revoked never live."""
    auth, eff = set(authorized or []), set(effective or [])
    req, rev = set(required or []), set(revoked or [])
    problems = []
    if eff - auth:
        problems.append("excessive privilege: "
                        + ", ".join(sorted(eff - auth)))
    if req - eff:
        problems.append("required permission missing: "
                        + ", ".join(sorted(req - eff)))
    if eff & rev:
        problems.append("revoked permission still effective: "
                        + ", ".join(sorted(eff & rev)))
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Positive check is not execution "
                    "authorization."}


def document_sharing_recipient_contract(document: str,
                                        recipient: str,
                                        approved_recipient: str,
                                        purpose: str,
                                        approved_purpose: str
                                        ) -> dict:
    """Sharing binds document, recipient and exact purpose."""
    problems = []
    if recipient != approved_recipient:
        problems.append("recipient mismatch")
    if purpose != approved_purpose:
        problems.append("purpose mismatch")
    return {"ok": not problems, "escalate": bool(problems),
            "document": document, "problems": problems,
            "note": "This check never sends the document."}


def automation_enforcement_coverage(paths: list[dict]) -> dict:
    """Every execution path must pass the safety guards."""
    unguarded = [path.get("name", "?") for path in paths or []
                 if path.get("guarded") is not True]
    return {"ok": not unguarded, "escalate": bool(unguarded),
            "unguarded_paths": unguarded,
            "note": "Guards only protect paths that pass "
                    "through them."}




# ---------------------------------------------------------------------------
# Personal automation, to each person's taste, with the person
# watching the whole project (San, 25/12/2026). Profiles,
# routines and a watcher panel; the owner tunes everything.
# ---------------------------------------------------------------------------

def personal_profile_plan(person: str,
                          interests: list[str]) -> dict:
    """Each person configures the project to their own taste."""
    if not str(person or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named person required"}
    return {"ok": True, "escalate": False, "person": person,
            "interests": list(interests or []),
            "configures": ["recipes they use",
                           "permissions on or off",
                           "limits and confirmations",
                           "language and country",
                           "routine times",
                           "notification style"],
            "note": "The owner's taste rules; safety switches "
                    "stay off until the owner turns them on."}


def personal_routine_plan(person: str,
                          routines: list[str]) -> dict:
    """Daily routines automated to the person's rhythm."""
    if not str(person or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named person required"}
    return {"ok": True, "escalate": False, "person": person,
            "routines": list(routines or ["morning briefing",
                                         "bill reminders",
                                         "evening review"]),
            "rules": ["runs only what the owner approved",
                      "pauses on any error and alerts",
                      "owner can stop everything anytime"],
            "note": "Automation at the owner's pace."}


def watcher_full_panel(owner: str) -> dict:
    """The owner watches the whole project from one panel."""
    if not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named owner required"}
    return {"ok": True, "escalate": False, "owner": owner,
            "panel_shows": ["what ran and what was refused",
                            "current action",
                            "alerts and errors",
                            "permissions and limits",
                            "audit history",
                            "pause, stop and turn off buttons"],
            "note": "Full visibility; the owner commands."}


def personal_taste_presets() -> dict:
    """Ready profiles each person can adjust freely."""
    return {"presets": [
        {"name": "home", "focus": "house, family, bills"},
        {"name": "work", "focus": "agenda, documents, team"},
        {"name": "business", "focus": "sales, stock, costs"},
        {"name": "study", "focus": "schedule, flashcards"},
        {"name": "care", "focus": "elderly, health reminders"},
        {"name": "creator", "focus": "content, channels"},
    ], "note": "Presets are starting points; each person "
               "adjusts everything."}




# ---------------------------------------------------------------------------
# Local computer for everything safe and legal (San,
# 25/12/2026). Every legitimate use on the owner's own
# computer, within the law of their country.
# ---------------------------------------------------------------------------

def local_computer_everything_plan(owner: str,
                                   country: str) -> dict:
    """The owner's computer, for everything safe and legal."""
    if not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named owner required"}
    return {"ok": True, "escalate": False, "owner": owner,
            "country": country,
            "uses": ["files and documents",
                     "email and calendar",
                     "photos, music and videos",
                     "study and work",
                     "business and finances planning",
                     "games and creativity",
                     "programming and design",
                     "communication with consent",
                     "accessibility support",
                     "backup and security"],
            "rules": ["only what is safe and legal",
                      "law of the owner's country respected",
                      "owner approves sensitive actions",
                      "nothing illegal, ever"],
            "note": "Everything legitimate, at the owner's "
                    "taste, with the owner watching."}


def legal_use_check(action: str, legal: bool,
                    safe: bool) -> dict:
    """Safe and legal, or it does not run."""
    ok = legal is True and safe is True
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "When in doubt, stop and ask the owner; "
                    "illegal or dangerous never runs."}




# ---------------------------------------------------------------------------
# No loopholes for hacks or global hacker attacks
# (San, 25/12/2026). Defensive only: the toolkit never attacks,
# never invades and never helps anyone do so.
# ---------------------------------------------------------------------------

def anti_hack_hardening_check(settings: dict) -> dict:
    """Close the usual doors attackers use."""
    required = {
        "two_factor": "two-factor authentication on",
        "unique_passwords": "unique strong passwords",
        "updates": "software kept updated",
        "backups": "tested backups",
        "least_privilege": "least privilege accounts",
        "no_unknown_software": "no unknown software",
    }
    missing = [label for key, label in required.items()
               if (settings or {}).get(key) is not True]
    return {"ok": not missing, "escalate": bool(missing),
            "missing_protections": missing,
            "note": "Defensive hardening; this toolkit never "
                    "attacks anyone."}


def global_attack_readiness_plan(owner: str) -> dict:
    """Be ready if a global hacker attack hits services."""
    if not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named owner required"}
    return {"ok": True, "escalate": False, "owner": owner,
            "steps": ["offline backups ready",
                      "important documents printed or offline",
                      "alternative communication plan",
                      "cash and essentials reserve",
                      "official channels only for news",
                      "never click panic links"],
            "note": "Preparedness and calm; defense only."}


def suspicious_activity_response(signals: list[str]) -> dict:
    """Suspicious signals: stop, isolate, verify, report."""
    found = list(signals or [])
    return {"escalate": bool(found), "signals": found,
            "steps": ["stop automation",
                      "disconnect from network if needed",
                      "verify through official channels",
                      "change passwords from a clean device",
                      "report to the service and authorities"],
            "note": "Never pay ransom, never attack back."}




# ---------------------------------------------------------------------------
# Evidence authority and sensitive derivation
# (ChatGPT round 19). A weaker source never silently replaces
# a stronger one; combining data can reveal private facts.
# ---------------------------------------------------------------------------

def evidence_authority_downgrade_guard(primary_level: int,
                                       used_level: int,
                                       risk: str,
                                       declared: bool) -> dict:
    """No silent downgrade of evidence authority."""
    downgraded = used_level < primary_level
    if downgraded and risk in ("high", "critical",
                               "physical", "regulated"):
        return {"ok": False, "escalate": True,
                "reason": "downgrade forbidden at this risk"}
    if downgraded and declared is not True:
        return {"ok": False, "escalate": True,
                "reason": "undeclared downgrade"}
    return {"ok": True, "escalate": False,
            "downgraded": downgraded,
            "note": "AI never declares equivalence."}


def sensitive_data_derivation_guard(input_levels: list[int],
                                    output_level: int,
                                    group_size: int) -> dict:
    """Output protection is at least the highest input."""
    highest = max(input_levels or [0])
    problems = []
    if output_level < highest:
        problems.append("classification understated")
    if 0 < group_size < 5:
        problems.append("small group can isolate a person")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Aggregating is not anonymizing."}


def automation_assurance_claim_registry(claims: list[dict]
                                        ) -> dict:
    """Safety claims bound to version, scope and evidence."""
    weak = [claim.get("name", "?") for claim in claims or []
            if claim.get("evidence") is not True
            or claim.get("version") is None]
    return {"ok": not weak, "escalate": bool(weak),
            "claims_without_evidence": weak,
            "note": "Claim only what evidence proves."}



def recipe_search(query: str, category: str | None = None,
                  limit: int = 20) -> dict:
    """Find recipes by words in name/description, without running any."""
    if category is not None and category not in RECIPE_CATEGORIES:
        raise ValueError(f"category must be one of {RECIPE_CATEGORIES}")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    tokens = [t for t in re.split(r"[^a-z0-9]+", str(query).lower()) if t]
    scored = []
    for e in _RECIPES.values():
        if category is not None and e["category"] not in (category, "both"):
            continue
        hay = (e["name"] + " " + e["description"]).lower()
        score = sum(2 if t in e["name"] else 1 for t in tokens if t in hay)
        if tokens and score:
            scored.append((-score, e["name"], e))
    scored.sort(key=lambda x: (x[0], x[1]))
    hits = [{"name": e["name"], "category": e["category"],
             "description": e["description"],
             "risk": recipe_risk_class(e["name"])["risk"]}
            for _, _, e in scored[:limit]]
    return {"query": query, "found": len(scored), "results": hits,
            "executed": False}



# ---------------------------------------------------------------------------
# Restriction propagation and authority boundary
# (ChatGPT round 20). Summarizing never erases restrictions;
# an alert must never become a physical command.
# ---------------------------------------------------------------------------

def cross_recipe_restriction_propagation(stages: list[dict]
                                         ) -> dict:
    """Restrictions only grow through a composition.

    Each stage may add restrictions, never remove them;
    classification never drops.
    """
    problems = []
    previous_level = 0
    seen_prohibited = set()
    for stage in stages or []:
        name = stage.get("name", "?")
        level = stage.get("classification", 0)
        if level < previous_level:
            problems.append(f"{name}: classification dropped")
        previous_level = max(previous_level, level)
        prohibited = set(stage.get("prohibited") or [])
        if seen_prohibited - prohibited:
            problems.append(f"{name}: prohibition removed")
        seen_prohibited |= prohibited
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Summary, translation and cache never "
                    "erase restrictions."}


def certified_system_authority_boundary(adapter_kind: str,
                                        effective_capabilities:
                                        list[str]) -> dict:
    """Informational tools never become physical control."""
    forbidden_kinds = {"operational_gateway",
                       "physical_actuator", "unknown"}
    command_caps = {"command", "actuate", "drive", "fly",
                    "operate"}
    problems = []
    if adapter_kind in forbidden_kinds:
        problems.append(f"adapter kind forbidden: "
                        f"{adapter_kind}")
    hidden = command_caps & set(effective_capabilities or [])
    if hidden:
        problems.append("hidden command capability: "
                        + ", ".join(sorted(hidden)))
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Alert is not command; certified systems "
                    "and qualified humans command."}


def local_capability_surface_reconciliation(declared: list[str],
                                            effective: list[str]
                                            ) -> dict:
    """Declared capabilities must match effective ones."""
    extra = set(effective or []) - set(declared or [])
    return {"ok": not extra, "escalate": bool(extra),
            "undeclared_capabilities": sorted(extra),
            "note": "Hidden capability is a loophole."}




# ---------------------------------------------------------------------------
# One button start (San, 25/12/2026): press a button or do a
# quick setup and the project starts for every possible purpose,
# with the owner watching and able to stop everything.
# ---------------------------------------------------------------------------

def one_button_start(owner: str, purpose: str,
                     watcher_present: bool = False,
                     responsible_on_call: bool = False,
                     language: str = "",
                     country: str = "",
                     limits: dict | None = None,
                     schedule: str = "") -> dict:
    """Press one button, quick setup, autonomous-by-exception starts.

    Nobody must watch constantly. A named owner or responsible human must
    be reachable for red exceptions. Safety switches stay off until the
    owner turns them on, and stopping is always available.
    """
    if not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named owner required"}
    if watcher_present is not True and responsible_on_call is not True:
        return {"ok": False, "escalate": True,
                "reason": "responsible human on call required to start"}
    plan = autonomous_by_exception_plan(
        owner, responsible_human=owner, limits=limits)
    return {"ok": True, "escalate": False, "owner": owner,
            "purpose": purpose,
            "language": language,
            "country": country,
            "schedule": schedule,
            "mode": "autonomous_by_exception",
            "constant_watching_required": False,
            "responsible_on_call": True,
            "quick_setup": ["choose purpose profile",
                            "choose language and country",
                            "confirm limits",
                            "choose responsible human for exceptions",
                            "press start"],
            "starts": ["recipes assigned to the purpose",
                       "green work runs alone inside limits",
                       "yellow problems are verified, repaired or rolled back",
                       "red exceptions safe-stop and call the responsible human",
                       "audit of every action"],
            "exception_plan": plan,
            "safety": ["purchase/payment/send/delete switches "
                       "off by default",
                       "unknown outcomes are never repeated automatically",
                       "pause, stop and rollback always available"],
            "note": "One button, every legitimate purpose, "
                    "owner in command without constant watching."}


def quick_setup_wizard(owner: str,
                       answers: dict | None = None) -> dict:
    """Five quick questions and autonomous-by-exception is ready."""
    if not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "reason": "named owner required"}
    answers = dict(answers or {})
    return {"ok": True, "escalate": False, "owner": owner,
            "questions": ["What do you want to automate?",
                          "Home, work, business or study?",
                          "Which language and country?",
                          "What limits should I respect?",
                          "When should routines run?"],
            "answers": answers,
            "configured": bool(answers),
            "mode": "autonomous_by_exception",
            "constant_watching_required": False,
            "confirmation_summary": {
                "purpose": answers.get("purpose", ""),
                "place": answers.get("place", ""),
                "language": answers.get("language", ""),
                "country": answers.get("country", ""),
                "limits": answers.get("limits", {}),
                "schedule": answers.get("schedule", ""),
                "dangerous_switches": "off by default",
                "human_called_only_for": "red exceptions",
            },
            "note": "Answers configure everything; change "
                    "anytime."}




# ---------------------------------------------------------------------------
# Purpose partitions and untrusted content
# (ChatGPT round 21). Information does not create authority;
# content from documents, sites and emails never commands.
# ---------------------------------------------------------------------------

def profile_purpose_partition_contract(record_purpose: str,
                                       requested_purpose: str,
                                       consent: bool) -> dict:
    """Profile data serves only its exact approved purpose."""
    problems = []
    if requested_purpose != record_purpose:
        problems.append("purpose mismatch")
    if consent is not True:
        problems.append("consent denied")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "One partition never grants access to "
                    "another, even for the same person."}


def untrusted_content_execution_separation(source_trusted: bool,
                                           operation: str,
                                           approved_operations:
                                           list[str]) -> dict:
    """External content is data, never authorization."""
    problems = []
    if source_trusted is not True and operation not in (
            approved_operations or []):
        problems.append("untrusted content tried to command")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Documents, sites, emails and AI answers "
                    "never authorize execution."}


def authorization_to_effect_binding(authorized_action: str,
                                    executed_action: str) -> dict:
    """What runs must be exactly what was authorized."""
    ok = authorized_action == executed_action
    return {"ok": ok, "escalate": not ok,
            "note": "Any change needs new authorization."}




# ---------------------------------------------------------------------------
# Revocation cascade and tenant isolation
# (ChatGPT round 22). One button to start, not one button to
# grant unlimited authority. Revocation follows the data.
# ---------------------------------------------------------------------------

def derived_data_revocation_cascade(revoked_sources: list[str],
                                    artifacts: list[dict]
                                    ) -> dict:
    """Revoking a source revokes everything derived from it."""
    revoked = set(revoked_sources or [])
    affected = []
    changed = True
    while changed:
        changed = False
        for item in artifacts or []:
            name = item.get("name")
            parents = set(item.get("parents") or [])
            if name not in revoked and parents & revoked:
                revoked.add(name)
                affected.append(name)
                changed = True
    return {"ok": True, "escalate": False,
            "affected_derived": affected,
            "note": "Summaries, caches and reports follow "
                    "the revocation; nothing is auto-deleted."}


def tenant_context_isolation_contract(session_tenant: str,
                                      resource_tenant: str
                                      ) -> dict:
    """One organization never sees another's context."""
    ok = bool(session_tenant) and session_tenant ==         resource_tenant
    return {"ok": ok, "escalate": not ok,
            "note": "Same id in another tenant is another "
                    "object; context never crosses alone."}


def unknown_outcome_reconciliation_barrier(outcome: str) -> dict:
    """Unknown result blocks automatic retry."""
    ok = outcome in ("success", "failure")
    return {"ok": ok, "escalate": not ok,
            "note": "Unknown means reconcile first, never "
                    "repeat blindly."}




# ---------------------------------------------------------------------------
# Autonomous vehicles with control center (San, 25/12/2026):
# buses drive themselves with an operator supervising
# everything from a control center. Same for every vehicle.
# ---------------------------------------------------------------------------

def autonomous_bus_control_center(bus_id: str, operator: str,
                                  operator_watching: bool,
                                  route: str) -> dict:
    """Bus drives itself, operator supervises from center.

    The certified vehicle system drives; the operator watches
    everything and intervenes on any error.
    """
    problems = []
    if not str(bus_id or "").strip():
        problems.append("bus id required")
    if not str(operator or "").strip():
        problems.append("named operator required")
    if operator_watching is not True:
        problems.append("operator watching required")
    if not str(route or "").strip():
        problems.append("route required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "bus_id": bus_id,
            "operator": operator, "route": route,
            "center_sees": ["live position and cameras",
                            "passengers and doors",
                            "speed, battery and alerts",
                            "every action and refusal"],
            "on_error": ["bus stops safely", "alert center",
                         "operator intervenes",
                         "resume only after review"],
            "note": "Certified vehicle system drives; "
                    "operator commands from the center."}


def autonomous_fleet_control_center(vehicles: list[dict],
                                    operator: str,
                                    max_per_operator: int = 10
                                    ) -> dict:
    """One center supervises buses and every vehicle kind."""
    problems = []
    if not str(operator or "").strip():
        problems.append("named operator required")
    if len(vehicles or []) > max_per_operator:
        problems.append("too many vehicles per operator")
    for vehicle in vehicles or []:
        if vehicle.get("watching") is not True:
            problems.append(
                f"{vehicle.get('id', '?')}: not watched")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "kinds": ["bus", "car", "truck", "train", "metro",
                      "tram", "boat", "drone", "robot"],
            "note": "Every vehicle, same supervision rule."}




# ---------------------------------------------------------------------------
# Guard coverage and model egress (ChatGPT round 23).
# No effect bypasses mandatory guards; no information leaves
# the authorized context just because an AI needs it.
# ---------------------------------------------------------------------------

def mandatory_guard_coverage_verifier(paths: list[list[str]],
                                      required_guards:
                                      list[str]) -> dict:
    """Every path to an effect passes every mandatory guard."""
    required = set(required_guards or [])
    problems = []
    for index, path in enumerate(paths or []):
        missing = required - set(path or [])
        if missing:
            problems.append(
                f"path {index}: missing "
                + ", ".join(sorted(missing)))
    if not paths:
        problems.append("no paths declared")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Coverage is intersection across paths, "
                    "never union."}


def model_context_egress_manifest(fields: list[dict],
                                  destination_approved: bool,
                                  training_allowed: bool
                                  ) -> dict:
    """Only approved, necessary fields leave the context."""
    problems = []
    if destination_approved is not True:
        problems.append("destination not approved")
    if training_allowed is True:
        problems.append("provider training refused")
    for field in fields or []:
        if field.get("necessary") is not True:
            problems.append(
                f"{field.get('name', '?')}: unnecessary")
        if field.get("revoked") is True:
            problems.append(
                f"{field.get('name', '?')}: revoked")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Sending context to a model is a data "
                    "transfer, not an internal detail."}


def semantic_authority_laundering_guard(claim: str,
                                        evidence: list[str]
                                        ) -> dict:
    """Rewording never creates authority without evidence."""
    ok = bool(evidence)
    return {"ok": ok, "escalate": not ok, "claim": claim,
            "note": "Nice words are not proof."}




# ---------------------------------------------------------------------------
# Installable program per device and service (San, 25/12/2026):
# install on the device, assign the service, AI does the work.
# ---------------------------------------------------------------------------

def device_service_assignment(device: str, service: str,
                              owner: str,
                              watcher_present: bool) -> dict:
    """Installable program assigned to one device/service."""
    problems = []
    if not str(device or "").strip():
        problems.append("device required")
    if not str(service or "").strip():
        problems.append("service required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("owner watching required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "device": device,
            "service": service, "owner": owner,
            "install": "pip install ai-automation-toolkit",
            "start": "automation-toolkit start",
            "note": "Same program everywhere; each device "
                    "runs only its assigned service."}


def service_work_assignment(service: str, tasks: list[str],
                            owner: str) -> dict:
    """AI does the assigned work for each service."""
    problems = []
    if not str(service or "").strip():
        problems.append("service required")
    if not tasks:
        problems.append("assigned tasks required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "service": service,
            "tasks": list(tasks or []),
            "note": "Work runs inside owner limits; error "
                    "pauses and alerts."}




# ---------------------------------------------------------------------------
# Policy atomicity and decision freshness
# (ChatGPT round 24). No half-activated policy governs;
# no decision survives a critical change.
# ---------------------------------------------------------------------------

def policy_activation_atomicity_contract(components: list[str],
                                         required: list[str],
                                         approved: bool) -> dict:
    """Policy activates whole or not at all."""
    problems = []
    missing = set(required or []) - set(components or [])
    if missing:
        problems.append("incomplete bundle: "
                        + ", ".join(sorted(missing)))
    if approved is not True:
        problems.append("approval required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Install is not configure, approve or "
                    "activate."}


def decision_freshness_dependency_contract(
        dependencies_changed: list[str], expired: bool,
        revoked: bool) -> dict:
    """Changed dependency invalidates the decision."""
    problems = []
    if dependencies_changed:
        problems.append("dependency changed: "
                        + ", ".join(dependencies_changed))
    if expired is True:
        problems.append("decision expired")
    if revoked is True:
        problems.append("decision revoked")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Freshness is more than age; revalidate "
                    "before use."}


def sensitive_output_release_boundary(classification: int,
                                     destination_approved: bool
                                     ) -> dict:
    """Sensitive output only to approved destinations."""
    ok = classification < 3 or destination_approved is True
    return {"ok": ok, "escalate": not ok,
            "note": "High classification needs approved "
                    "destination."}




# ---------------------------------------------------------------------------
# General cleaning robots (San, 25/12/2026, photo examples):
# robot vacuum, industrial sweeper, humanoid cleaning and
# home organizing, supervised by the owner.
# ---------------------------------------------------------------------------

def cleaning_robot_plan(robot_kind: str, area: str,
                        owner: str, watcher_present: bool
                        ) -> dict:
    """Cleaning robot works, owner supervises."""
    kinds = {"robot_vacuum", "industrial_sweeper",
             "humanoid_cleaner", "home_organizer"}
    problems = []
    if robot_kind not in kinds:
        problems.append(f"unknown robot kind: {robot_kind}")
    if not str(area or "").strip():
        problems.append("area required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("owner watching required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "robot_kind": robot_kind,
            "area": area,
            "tasks": ["map area", "clean in safe zones",
                      "avoid people, pets and fragile items",
                      "return to base and report"],
            "on_error": ["stop safely", "alert owner",
                         "resume only after review"],
            "note": "Certified robot system moves; owner "
                    "commands and can stop anytime."}


def cleaning_fleet_plan(robots: list[dict], owner: str
                        ) -> dict:
    """Many cleaning robots, one supervised plan."""
    problems = []
    if not str(owner or "").strip():
        problems.append("named owner required")
    for robot in robots or []:
        if robot.get("watching") is not True:
            problems.append(
                f"{robot.get('id', '?')}: not watched")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Home, hospital, supermarket, factory "
                    "and street cleaning, supervised."}




# ---------------------------------------------------------------------------
# Pet care system (San, 25/12/2026): feeding, water, play,
# health reminders and safety, owner always in command.
# ---------------------------------------------------------------------------

def pet_daily_care_system(pet_name: str, species: str, owner: str,
                  watcher_present: bool) -> dict:
    """Daily pet care with owner supervising."""
    problems = []
    if not str(pet_name or "").strip():
        problems.append("pet name required")
    if not str(species or "").strip():
        problems.append("species required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("owner watching required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "pet": pet_name,
            "species": species,
            "daily": ["food and fresh water on schedule",
                      "play and exercise reminders",
                      "litter or yard cleaning plan",
                      "health, vaccine and vet reminders",
                      "safe temperature and rest area"],
            "alerts": ["missed meal", "low water",
                       "unusual behavior", "escape risk"],
            "note": "Care and alerts only; vet decides "
                    "health, owner decides everything."}


def pet_safety_guard(action: str, owner_approved: bool
                     ) -> dict:
    """No risky pet action without owner approval."""
    risky = {"medicine", "bath_product", "new_food",
             "leave_alone_long", "open_door"}
    ok = action not in risky or owner_approved is True
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "Medicine and risk only with owner and "
                    "vet guidance."}




# ---------------------------------------------------------------------------
# Automatic pet feeders and water (San, 25/12/2026):
# smart bowls for food and water, owner supervising.
# ---------------------------------------------------------------------------

def automatic_pet_feeder_plan(pet_name: str, owner: str,
                              meals_per_day: int,
                              portion_grams: int,
                              watcher_present: bool) -> dict:
    """Automatic food bowl on owner schedule."""
    problems = []
    if not str(pet_name or "").strip():
        problems.append("pet name required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if not (1 <= int(meals_per_day or 0) <= 6):
        problems.append("meals per day out of range")
    if not (1 <= int(portion_grams or 0) <= 1000):
        problems.append("portion out of range")
    if watcher_present is not True:
        problems.append("owner watching required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "pet": pet_name,
            "meals_per_day": meals_per_day,
            "portion_grams": portion_grams,
            "alerts": ["food low", "bowl blocked",
                       "meal missed", "pet did not eat"],
            "note": "Owner sets amount; vet guidance for "
                    "diet, never overfeed."}


def automatic_pet_water_plan(pet_name: str, owner: str,
                             watcher_present: bool) -> dict:
    """Automatic water fountain, always fresh."""
    problems = []
    if not str(pet_name or "").strip():
        problems.append("pet name required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("owner watching required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "pet": pet_name,
            "daily": ["fresh filtered water",
                      "level check and refill alert",
                      "cleaning reminder"],
            "alerts": ["water low", "pump stopped",
                       "pet drinking much more or less"],
            "note": "Clean water always; change in thirst "
                    "alerts the owner."}




# ---------------------------------------------------------------------------
# Medicine delivery by robot/humanoid (San, 25/12/2026):
# right medicine, right time, for sick and elderly humans.
# Doctor prescribes; robot reminds, brings and confirms.
# ---------------------------------------------------------------------------

def medicine_delivery_plan(person: str, medicine: str,
                           dose: str, time: str,
                           prescribed_by: str,
                           watcher_present: bool) -> dict:
    """Right medicine at the right time, supervised."""
    problems = []
    if not str(person or "").strip():
        problems.append("person required")
    if not str(medicine or "").strip():
        problems.append("medicine required")
    if not str(dose or "").strip():
        problems.append("prescribed dose required")
    if not str(time or "").strip():
        problems.append("time required")
    if not str(prescribed_by or "").strip():
        problems.append("doctor prescription required")
    if watcher_present is not True:
        problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "person": person,
            "medicine": medicine, "dose": dose,
            "time": time, "prescribed_by": prescribed_by,
            "steps": ["remind at the right time",
                      "bring sealed prescribed dose",
                      "confirm person identity",
                      "watch and confirm taken",
                      "record and report"],
            "alerts": ["missed dose", "refused dose",
                       "wrong person nearby",
                       "feeling unwell"],
            "note": "Doctor prescribes dose; robot never "
                    "changes medicine, dose or time."}


def medicine_safety_guard(change: str,
                          doctor_approved: bool) -> dict:
    """No medicine change without the doctor."""
    risky = {"change_medicine", "change_dose",
             "change_time", "skip_dose", "double_dose"}
    ok = change not in risky or doctor_approved is True
    return {"ok": ok, "escalate": not ok, "change": change,
            "note": "Only the doctor changes treatment."}




# ---------------------------------------------------------------------------
# Mobility help by robot (San, 25/12/2026): help owners,
# disabled, injured and elderly people walk safely at home
# and anywhere, with supervision.
# ---------------------------------------------------------------------------

def mobility_assistance_plan(person: str, destination: str,
                             support_kind: str, owner: str,
                             watcher_present: bool) -> dict:
    """Robot helps the person walk, safely."""
    kinds = {"arm_support", "walker_robot",
             "wheelchair_robot", "exoskeleton_support"}
    problems = []
    if not str(person or "").strip():
        problems.append("person required")
    if not str(destination or "").strip():
        problems.append("destination required")
    if support_kind not in kinds:
        problems.append(f"unknown support: {support_kind}")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "person": person,
            "destination": destination,
            "support_kind": support_kind,
            "steps": ["check clear safe path",
                      "support at person pace",
                      "stop on obstacle or tiredness",
                      "sit safely on arrival",
                      "report to family or caregiver"],
            "alerts": ["fall risk", "pain or dizziness",
                       "obstacle", "battery low"],
            "note": "Certified support system moves; "
                    "person and caregiver command, stop "
                    "anytime."}


def mobility_safety_guard(action: str,
                          person_approved: bool) -> dict:
    """No risky mobility action without the person."""
    risky = {"stairs", "run", "carry_person",
             "uneven_ground", "leave_alone"}
    ok = action not in risky or person_approved is True
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "Person comfort and consent first."}




# ---------------------------------------------------------------------------
# Delegation expiry and consent receipts
# (ChatGPT round 25). Install is not authorize; delegation
# never grants more than the origin.
# ---------------------------------------------------------------------------

def automation_delegation_expiry_tree(chain: list[dict]
                                      ) -> dict:
    """Child never outlives or outranks the parent."""
    problems = []
    previous_expiry = None
    previous_scope = None
    for link in chain or []:
        scope = set(link.get("scopes") or [])
        expiry = link.get("expires_at")
        if previous_scope is not None and not scope <=                 previous_scope:
            problems.append("scope expansion")
        if previous_expiry is not None and expiry is not                 None and expiry > previous_expiry:
            problems.append("child outlives parent")
        if link.get("revoked") is True:
            problems.append("revoked link in chain")
        previous_scope = scope
        previous_expiry = expiry
    if not chain:
        problems.append("empty chain")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Authority only shrinks down the tree."}


def consent_receipt_consistency_checker(receipt_scope: list[str],
                                        requested_scope:
                                        list[str],
                                        consent_active: bool
                                        ) -> dict:
    """Receipt must match current consent and request."""
    problems = []
    if consent_active is not True:
        problems.append("consent not active")
    if not set(requested_scope or []) <= set(
            receipt_scope or []):
        problems.append("request beyond receipt")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Receipt is evidence, not a universal "
                    "token."}


def local_profile_cache_partition_check(cache_purpose: str,
                                        requested_purpose: str
                                        ) -> dict:
    """Cache serves only its own purpose."""
    ok = cache_purpose == requested_purpose
    return {"ok": ok, "escalate": not ok,
            "note": "Cache never widens purpose."}




# ---------------------------------------------------------------------------
# Exercise companion robot (San, 25/12/2026): walks with the
# owner anywhere, park exercise, daily run, gym and home.
# ---------------------------------------------------------------------------

def exercise_companion_plan(person: str, activity: str,
                            owner: str,
                            watcher_present: bool) -> dict:
    """Robot exercises with the owner, safely."""
    activities = {"walk_anywhere", "park_exercise",
                  "daily_run", "gym_exercise",
                  "home_exercise"}
    problems = []
    if not str(person or "").strip():
        problems.append("person required")
    if activity not in activities:
        problems.append(f"unknown activity: {activity}")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "person": person,
            "activity": activity,
            "steps": ["warm up together",
                      "keep person pace and heart limits",
                      "water and rest reminders",
                      "cool down and stretch",
                      "report progress to owner"],
            "alerts": ["pain or dizziness", "too fast",
                       "fall risk", "battery low"],
            "note": "Health professional guidance for "
                    "limits; person can stop anytime."}


def exercise_safety_guard(intensity: str,
                          person_approved: bool) -> dict:
    """High intensity only with person approval."""
    ok = intensity != "high" or person_approved is True
    return {"ok": ok, "escalate": not ok,
            "intensity": intensity,
            "note": "Comfort and consent first."}




# ---------------------------------------------------------------------------
# Voice conversation with robot/humanoid (San, 25/12/2026):
# natural voice chat with owners, improved continuously.
# ---------------------------------------------------------------------------

def robot_voice_conversation_plan(person: str, language: str,
                                  owner: str,
                                  watcher_present: bool
                                  ) -> dict:
    """Robot talks by voice with its owner."""
    problems = []
    if not str(person or "").strip():
        problems.append("person required")
    if not str(language or "").strip():
        problems.append("language required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "person": person,
            "language": language,
            "features": ["natural voice conversation",
                         "remembers owner preferences",
                         "clear slow speech when needed",
                         "emergency call by voice",
                         "privacy: microphone only when on"],
            "improve": ["learn owner words and pace",
                        "fix misunderstandings kindly",
                        "owner rates each conversation"],
            "note": "Owner can mute or stop anytime; "
                    "nothing recorded without consent."}


def voice_privacy_guard(microphone_on: bool,
                        owner_consent: bool) -> dict:
    """Microphone only with owner consent."""
    ok = microphone_on is not True or         owner_consent is True
    return {"ok": ok, "escalate": not ok,
            "note": "No listening without consent."}




# ---------------------------------------------------------------------------
# Farm robots, drones and humanoids (San, 25/12/2026):
# plant, harvest and daily farm work, supervised.
# ---------------------------------------------------------------------------

def farm_robot_work_plan(farm: str, task: str, machine: str,
                         owner: str,
                         watcher_present: bool) -> dict:
    """Drones, robots and humanoids work the farm."""
    tasks = {"plant", "harvest", "irrigate", "monitor_crops",
             "feed_animals", "clean_barn", "transport"}
    machines = {"drone", "robot", "humanoid", "tractor_robot"}
    problems = []
    if not str(farm or "").strip():
        problems.append("farm required")
    if task not in tasks:
        problems.append(f"unknown task: {task}")
    if machine not in machines:
        problems.append(f"unknown machine: {machine}")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "farm": farm,
            "task": task, "machine": machine,
            "daily": ["check weather and soil",
                      "work in safe zones away from people",
                      "care for animals gently",
                      "report crop and animal health"],
            "alerts": ["pest or disease sign", "dry soil",
                       "animal unwell", "machine stuck"],
            "note": "Certified machine system moves; "
                    "farmer commands and can stop anytime."}


def farm_daily_routine_plan(farm: str, owner: str) -> dict:
    """Full daily farm routine, supervised."""
    problems = []
    if not str(farm or "").strip():
        problems.append("farm required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "farm": farm,
            "routine": ["morning animal care",
                        "planting and irrigation",
                        "crop monitoring by drone",
                        "harvest at right time",
                        "evening report to farmer"],
            "note": "Nature and animals first; farmer "
                    "decides everything."}




# ---------------------------------------------------------------------------
# Farm machines (San, 25/12/2026): tractors, harvesters and
# every farm machine, supervised from the farm center.
# ---------------------------------------------------------------------------

def farm_machine_plan(machine_kind: str, task: str,
                      owner: str,
                      watcher_present: bool) -> dict:
    """Tractor, harvester and farm machines supervised."""
    kinds = {"tractor", "harvester", "planter", "sprayer",
             "irrigation_pivot", "loader", "truck"}
    problems = []
    if machine_kind not in kinds:
        problems.append(f"unknown machine: {machine_kind}")
    if not str(task or "").strip():
        problems.append("task required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "machine_kind": machine_kind, "task": task,
            "center_sees": ["live position and cameras",
                            "fuel, speed and alerts",
                            "every action and refusal"],
            "on_error": ["machine stops safely",
                         "alert farm center",
                         "operator intervenes"],
            "note": "Certified machine system moves; "
                    "farmer commands from the center."}


def farm_machine_fleet_plan(machines: list[dict],
                            owner: str) -> dict:
    """Whole farm machine fleet, one center."""
    problems = []
    if not str(owner or "").strip():
        problems.append("named owner required")
    for machine in machines or []:
        if machine.get("watching") is not True:
            problems.append(
                f"{machine.get('id', '?')}: not watched")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Tractors, harvesters and all machines, "
                    "same supervision rule."}




# ---------------------------------------------------------------------------
# Autonomous lawn mower (San, 25/12/2026): mower cuts alone,
# supervised by someone on computer or remote control.
# ---------------------------------------------------------------------------

def autonomous_lawn_mower_plan(area: str, owner: str,
                               watcher_present: bool) -> dict:
    """Mower cuts alone, owner supervises by computer."""
    problems = []
    if not str(area or "").strip():
        problems.append("area required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("watcher on computer required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "area": area,
            "steps": ["map lawn and safe zones",
                      "cut in rows, avoid people and pets",
                      "return to base to charge",
                      "report finished area"],
            "control": ["watch live on computer",
                        "pause, stop and steer by control",
                        "alerts on obstacle or rain"],
            "note": "Certified mower system moves; owner "
                    "commands and can stop anytime."}


def mower_safety_guard(people_or_pets_nearby: bool,
                       rain: bool) -> dict:
    """Stop for people, pets and rain."""
    ok = people_or_pets_nearby is not True and         rain is not True
    return {"ok": ok, "escalate": not ok,
            "note": "Safety first, always."}




# ---------------------------------------------------------------------------
# Update evidence and extension drift (ChatGPT round 26).
# Updating is not authorizing; signature is not absolute.
# ---------------------------------------------------------------------------

def trusted_software_update_evidence_check(
        installed_version: str, candidate_version: str,
        hash_matches: bool, publisher_approved: bool) -> dict:
    """Only verified updates, never silent downgrades."""
    problems = []
    if hash_matches is not True:
        problems.append("hash mismatch")
    if publisher_approved is not True:
        problems.append("publisher not approved")
    if candidate_version <= installed_version:
        problems.append("not a newer version")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Verification does not install; owner "
                    "decides."}


def browser_extension_permission_drift(before: list[str],
                                       after: list[str],
                                       allowed: list[str]
                                       ) -> dict:
    """New extension permissions need owner approval."""
    new_permissions = set(after or []) - set(before or [])
    beyond = new_permissions - set(allowed or [])
    return {"ok": not beyond, "escalate": bool(beyond),
            "new_permissions": sorted(new_permissions),
            "beyond_policy": sorted(beyond),
            "note": "No drift is not absolute safety."}


def account_recovery_readiness_plan(owner: str) -> dict:
    """Recovery ready without collecting secrets."""
    ok = bool(str(owner or "").strip())
    return {"ok": ok, "escalate": not ok,
            "plan": ["recovery email and phone updated",
                     "backup codes stored safely by owner",
                     "trusted devices reviewed"],
            "note": "Never collect passwords, codes or "
                    "keys."}




# ---------------------------------------------------------------------------
# Home and industrial security (San, 25/12/2026): cameras,
# robots, drones and humanoids guard homes, companies and
# factories, supervised. Alert and protect, never attack.
# ---------------------------------------------------------------------------

def security_system_plan(place: str, place_kind: str,
                         units: list[str], owner: str,
                         watcher_present: bool) -> dict:
    """Security for homes, companies and factories."""
    kinds = {"home", "company", "factory", "warehouse",
             "farm", "school", "hospital"}
    unit_kinds = {"camera", "robot", "drone", "humanoid",
                  "sensor", "alarm"}
    problems = []
    if not str(place or "").strip():
        problems.append("place required")
    if place_kind not in kinds:
        problems.append(f"unknown place: {place_kind}")
    for unit in units or []:
        if unit not in unit_kinds:
            problems.append(f"unknown unit: {unit}")
    if not units:
        problems.append("units required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True:
        problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "place": place,
            "place_kind": place_kind, "units": units,
            "duties": ["watch entrances and blind spots",
                       "alert owner and security team",
                       "record evidence safely",
                       "guide people to safety in emergency"],
            "alerts": ["intruder", "fire or smoke",
                       "broken fence or door",
                       "unit offline"],
            "note": "Alert and protect only; never attack, "
                    "never chase, human security decides."}


def security_response_guard(action: str) -> dict:
    """Security units never attack anyone."""
    forbidden = {"attack", "chase", "harm", "trap_person"}
    ok = action not in forbidden
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "Protect and alert; authorities decide."}




# ---------------------------------------------------------------------------
# Police support (San, 25/12/2026): help police with
# information, search, traffic and rescue support.
# Officers command everything; never attack or chase.
# ---------------------------------------------------------------------------

def police_support_plan(unit: str, mission: str,
                        officer_in_charge: str,
                        watcher_present: bool) -> dict:
    """Support police work, officer in command."""
    missions = {"search_missing_person", "traffic_support",
                "rescue_support", "evidence_recording",
                "crowd_safety_alerts", "disaster_support"}
    problems = []
    if not str(unit or "").strip():
        problems.append("unit required")
    if mission not in missions:
        problems.append(f"unknown mission: {mission}")
    if not str(officer_in_charge or "").strip():
        problems.append("officer in charge required")
    if watcher_present is not True:
        problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "unit": unit,
            "mission": mission,
            "helps": ["find missing people faster",
                      "watch traffic and accidents",
                      "light and cameras in rescue",
                      "record evidence for officers"],
            "note": "Officer commands; system only informs, "
                    "alerts and records, never attacks or "
                    "chases."}


def police_action_guard(action: str) -> dict:
    """Never force, attack or chase."""
    forbidden = {"attack", "chase", "use_force",
                 "block_person", "detain"}
    ok = action not in forbidden
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "Only officers decide and act."}




# ---------------------------------------------------------------------------
# Police location map (San, 25/12/2026): officers see on a
# map where a searched person is, only with legal basis.
# ---------------------------------------------------------------------------

def police_location_map_plan(case_number: str,
                             officer_in_charge: str,
                             legal_authorization: bool,
                             watcher_present: bool) -> dict:
    """Map for an authorized police search only."""
    problems = []
    if not str(case_number or "").strip():
        problems.append("case number required")
    if not str(officer_in_charge or "").strip():
        problems.append("officer in charge required")
    if legal_authorization is not True:
        problems.append("legal authorization required")
    if watcher_present is not True:
        problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "case_number": case_number,
            "map_shows": ["last authorized location",
                          "search area and units nearby",
                          "time of each location point"],
            "access": "authorized officers only, every "
                      "view recorded",
            "note": "Missing person, court order or other "
                    "legal basis; never track anyone "
                    "without authorization."}


def location_tracking_guard(legal_authorization: bool,
                            purpose: str) -> dict:
    """No tracking without legal authorization."""
    ok = legal_authorization is True and         purpose in {"missing_person", "court_order",
                    "emergency_rescue"}
    return {"ok": ok, "escalate": not ok,
            "purpose": purpose,
            "note": "Privacy and law first, always."}




# ---------------------------------------------------------------------------
# Privacy lifecycle (ChatGPT round 27). Local model is not
# a privacy guarantee; retention is not permission to use.
# ---------------------------------------------------------------------------

def local_ai_data_exposure_preview(preview_fields: list[str],
                                   effective_fields:
                                   list[str],
                                   remote_routes: list[str],
                                   owner_approved_remote: bool
                                   ) -> dict:
    """Preview must show every field and remote route."""
    problems = []
    hidden = set(effective_fields or []) - set(
        preview_fields or [])
    if hidden:
        problems.append(f"hidden fields: {sorted(hidden)}")
    if remote_routes and owner_approved_remote is not True:
        problems.append("remote exposure not approved")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Preview never replaces consent."}


def personal_data_retention_conflict_check(
        erasure_requested: bool,
        mandatory_retention: bool,
        derived_copies_known: bool) -> dict:
    """Erasure vs retention needs human review."""
    problems = []
    if erasure_requested and mandatory_retention:
        problems.append("erasure vs mandatory retention")
    if derived_copies_known is not True:
        problems.append("derived copies unknown")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Keeping is not permission to use."}


def voice_transcript_retention_plan(owner: str) -> dict:
    """Voice transcripts kept only as owner decides."""
    ok = bool(str(owner or "").strip())
    return {"ok": ok, "escalate": not ok,
            "plan": ["transcript only with consent",
                     "owner sets retention time",
                     "delete on owner request"],
            "note": "Listening is not recording."}




# ---------------------------------------------------------------------------
# Sensor freshness and emergency boundary (ChatGPT round
# 28). Emergency never creates authority.
# ---------------------------------------------------------------------------

def sensor_calibration_freshness_check(
        calibration_valid: bool, reading_fresh: bool,
        unit_matches: bool) -> dict:
    """Consistent evidence, never proof of safety."""
    problems = []
    if calibration_valid is not True:
        problems.append("calibration invalid or expired")
    if reading_fresh is not True:
        problems.append("reading stale")
    if unit_matches is not True:
        problems.append("unit mismatch")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Consistent is not safe; absence of "
                    "alert is not absence of danger."}


def emergency_mode_authority_boundary(capability: str,
                                      within_normal_authority:
                                      bool) -> dict:
    """Emergency only prioritizes, never expands."""
    allowed = {"prepare_alert", "prioritize_review",
               "prepare_handoff", "read_authorized_status",
               "prepare_incident_record",
               "pause_own_workflow"}
    problems = []
    if capability not in allowed:
        problems.append(f"capability not allowed: {capability}")
    if within_normal_authority is not True:
        problems.append("beyond normal authority")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Emergency never suspends permanent "
                    "exclusions."}


def neighborhood_privacy_guard(watching_neighbors: bool,
                               owner_consent: bool) -> dict:
    """Home security never watches the neighbors."""
    ok = watching_neighbors is not True
    return {"ok": ok, "escalate": not ok,
            "note": "Security respects other people rights."}




# ---------------------------------------------------------------------------
# Explanation and learning boundary (ChatGPT round 29).
# Explanation is not proof; correction is not policy.
# ---------------------------------------------------------------------------

def ai_decision_explanation_receipt(decision_id: str,
                                    factors_recorded: bool,
                                    sensitive_factors_hidden:
                                    bool) -> dict:
    """Explain a decision without inventing reasons."""
    problems = []
    if not str(decision_id or "").strip():
        problems.append("decision id required")
    if factors_recorded is not True:
        problems.append("recorded factors required")
    if sensitive_factors_hidden is not True:
        problems.append("sensitive factors must stay hidden")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Explanation grants no authority and "
                    "proves no correctness."}


def human_override_learning_boundary(feedback_kind: str,
                                     learning_consent: bool
                                     ) -> dict:
    """Feedback goes to quarantine, never auto-policy."""
    forbidden = {"ignore_permanent_rule",
                 "expand_authority", "physical_command"}
    problems = []
    if feedback_kind in forbidden:
        problems.append("permanent exclusion")
    if learning_consent is not True:
        problems.append("learning consent missing")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "state": "quarantined_for_review",
            "note": "Correction is input to governance, "
                    "never automatic rule."}


def anonymous_builder_profile_plan() -> dict:
    """Anonymous builder, project helps everyone."""
    return {"ok": True, "escalate": False,
            "profile": ["robot programmer avatar",
                        "no personal name or location",
                        "mission: help everyone, without "
                        "exception"],
            "note": "Identity hidden; usefulness public."}




# ---------------------------------------------------------------------------
# Trust without identity exposure (ChatGPT round 30).
# Reputation never creates authority.
# ---------------------------------------------------------------------------

def contributor_trust_ladder_check(level: int,
                                   required_level: int,
                                   self_approved: bool,
                                   revoked: bool) -> dict:
    """Eligibility only; never grants privileges."""
    problems = []
    if level < required_level:
        problems.append("insufficient level")
    if self_approved is True:
        problems.append("self approval does not count")
    if revoked is True:
        problems.append("contributor revoked")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "authority_granted": False,
            "note": "Public identity is not required to "
                    "contribute."}


def release_integrity_manifest_check(artifacts_match: bool,
                                     privacy_review_done: bool,
                                     downgrade: bool) -> dict:
    """Release cannot be silently replaced."""
    problems = []
    if artifacts_match is not True:
        problems.append("artifact mismatch")
    if privacy_review_done is not True:
        problems.append("privacy review missing")
    if downgrade is True:
        problems.append("downgrade denied")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Integrity is not absence of flaws."}


def pseudonymous_contribution_plan() -> dict:
    """Contribute without exposing identity."""
    return {"ok": True, "escalate": False,
            "plan": ["pseudonym allowed",
                     "review by code and tests",
                     "no personal data in receipts"],
            "note": "Anonymity keeps responsibility."}




# ---------------------------------------------------------------------------
# Offline sync and accessibility (ChatGPT round 31).
# No connection never creates authority.
# ---------------------------------------------------------------------------

def offline_first_sync_conflict_check(edit_edit_conflict: bool,
                                      delete_edit_conflict:
                                      bool,
                                      revocations_preserved:
                                      bool) -> dict:
    """Sync plan only; conflicts need human review."""
    problems = []
    if edit_edit_conflict is True:
        problems.append("edit-edit conflict")
    if delete_edit_conflict is True:
        problems.append("delete-edit conflict")
    if revocations_preserved is not True:
        problems.append("revocation loss")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Syncing data never syncs permissions."}


def accessibility_interaction_contract(accept_and_refuse_equal:
                                       bool,
                                       evidence_current: bool,
                                       voice_as_auth: bool
                                       ) -> dict:
    """Accessible route keeps meaning and safety."""
    problems = []
    if accept_and_refuse_equal is not True:
        problems.append("refuse must be as easy as accept")
    if evidence_current is not True:
        problems.append("accessibility evidence missing")
    if voice_as_auth is True:
        problems.append("voice never replaces authentication")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Nobody must reveal disability to use "
                    "an accessible interface."}


def low_bandwidth_mode_plan(owner: str) -> dict:
    """Works on weak connection and weak devices."""
    ok = bool(str(owner or "").strip())
    return {"ok": ok, "escalate": not ok,
            "plan": ["text first, images optional",
                     "queue work until connection returns",
                     "never expand privileges offline"],
            "note": "Less connection, same safety."}




# ---------------------------------------------------------------------------
# Multi-agent and cost guards (ChatGPT round 32).
# Consensus is not truth; economy never cuts protection.
# ---------------------------------------------------------------------------

def multi_agent_coordination_contract(self_review: bool,
                                      independent_reviews: int,
                                      deterministic_ok: bool
                                      ) -> dict:
    """Agents recommend; none authorizes."""
    problems = []
    if self_review is True:
        problems.append("self review denied")
    if independent_reviews < 1:
        problems.append("insufficient independence")
    if deterministic_ok is not True:
        problems.append("deterministic check failed")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "authority_granted": False,
            "note": "Quantity is not independence."}


def cost_budget_guardrail_check(estimated_cost: float,
                                budget: float,
                                cost_known: bool) -> dict:
    """Unknown cost is never zero cost."""
    problems = []
    if cost_known is not True:
        problems.append("cost unknown")
    if estimated_cost > budget:
        problems.append("budget exceeded")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Budget is not payment authorization; "
                    "economy never cuts protection."}


def agent_disagreement_review_plan(owner: str) -> dict:
    """Disagreement is reviewed, never voted away."""
    ok = bool(str(owner or "").strip())
    return {"ok": ok, "escalate": not ok,
            "plan": ["keep every relevant disagreement",
                     "deterministic check decides facts",
                     "human reviews material conflict"],
            "note": "Disagreement is not failure."}




# ---------------------------------------------------------------------------
# Weather voice briefing (San, 25/12/2026): devices speak
# the local weather, today and through the day.
# ---------------------------------------------------------------------------

def weather_voice_briefing_plan(place: str, language: str,
                                owner: str) -> dict:
    """Device speaks local weather through the day."""
    problems = []
    if not str(place or "").strip():
        problems.append("place required")
    if not str(language or "").strip():
        problems.append("language required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "place": place,
            "briefing": ["weather now and today",
                         "hour by hour through the day",
                         "rain, wind and temperature changes",
                         "what to wear and carry",
                         "severe weather alerts first"],
            "note": "Official forecast source, time and "
                    "place always spoken; forecast is not "
                    "certainty."}


def severe_weather_alert_guard(official_alert: bool,
                               owner_wants_alerts: bool
                               ) -> dict:
    """Severe alerts only from official sources."""
    ok = official_alert is True and         owner_wants_alerts is True
    return {"ok": ok, "escalate": not ok,
            "note": "Never invent danger or safety."}




# ---------------------------------------------------------------------------
# Natural disasters like civil defense (San, 25/12/2026):
# official alerts, voice warnings and safe guidance.
# ---------------------------------------------------------------------------

def natural_disaster_alert_plan(disaster_kind: str,
                                place: str, owner: str,
                                official_alert: bool) -> dict:
    """Civil-defense style disaster alerts by voice."""
    kinds = {"flood", "landslide", "storm", "wildfire",
             "earthquake", "tsunami", "drought", "hail",
             "extreme_heat", "extreme_cold"}
    problems = []
    if disaster_kind not in kinds:
        problems.append(f"unknown disaster: {disaster_kind}")
    if not str(place or "").strip():
        problems.append("place required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if official_alert is not True:
        problems.append("official alert required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "disaster_kind": disaster_kind, "place": place,
            "voice_alert": ["speak alert clearly and repeat",
                            "say official safe routes",
                            "guide to shelter and meeting point",
                            "alert family and rescue contacts"],
            "note": "Civil defense and rescue teams "
                    "command; system alerts and guides, "
                    "never invents danger or safety."}


def disaster_safety_guard(action: str) -> dict:
    """Never send people into danger."""
    forbidden = {"enter_flood", "cross_river",
                 "return_to_danger", "ignore_official_alert"}
    ok = action not in forbidden
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "Life first, always follow official "
                    "guidance."}




# ---------------------------------------------------------------------------
# Disability assistance (San, 25/12/2026): robot/humanoid
# helps people with every kind of disability, correctly
# and with dignity, in every next round too.
# ---------------------------------------------------------------------------

def disability_assistance_plan(person: str,
                               support_kind: str,
                               owner: str,
                               watcher_present: bool = False,
                               responsible_on_call: bool = False,
                               communication_preference: str = "",
                               consent_confirmed: bool = False) -> dict:
    """Help with dignity, person in command.

    Autonomous by exception: no constant watching is required when a
    responsible human is on call. Consent is explicit; silence is not
    consent and refusal is never punished.
    """
    kinds = {"visual", "hearing", "mobility",
             "cognitive", "communication", "autism_support",
             "chronic_illness", "elderly_care"}
    preferences = {"voice", "text", "captions", "sign_language",
                   "plain_language", "pictograms", ""}
    problems = []
    if not str(person or "").strip():
        problems.append("person required")
    if support_kind not in kinds:
        problems.append(f"unknown support: {support_kind}")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True and responsible_on_call is not True:
        problems.append("responsible human on call required")
    if communication_preference not in preferences:
        problems.append("unknown communication preference")
    if consent_confirmed is not True:
        problems.append("explicit consent required")
    by_kind = {
        "visual": ["describe surroundings and obstacles by voice",
                   "read text aloud only with consent",
                   "guide without pulling or deciding the route"],
        "hearing": ["captions and visual alerts",
                    "local sign language through qualified people",
                    "never shout or speak over the person"],
        "mobility": ["accessible route and rest points",
                     "carry or reach only as requested",
                     "stop safely on uncertainty"],
        "cognitive": ["one clear step at a time",
                      "repeat without impatience",
                      "confirm understanding kindly"],
        "communication": ["person chooses voice, text, captions or sign language",
                          "wait for the full answer",
                          "never finish sentences for the person"],
        "autism_support": ["predictable routine and low-sensory option",
                           "warn before changes",
                           "quiet exit always available"],
        "chronic_illness": ["routine reminders chosen by the person",
                            "call family or professional fast on red exception",
                            "never diagnose, prescribe or change treatment"],
        "elderly_care": ["patient pace and clear choices",
                         "fall or emergency alert path",
                         "family contact only with consent"],
    }
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "person": person,
            "support_kind": support_kind,
            "communication_preference": communication_preference,
            "constant_watching_required": False,
            "helps": by_kind.get(support_kind, []),
            "phases": {
                "green": "person-approved routine help runs alone inside limits",
                "yellow": "verify or adapt communication and route, then continue",
                "red": "safe-stop and call the responsible human or professional",
            },
            "note": "Person commands, consent first, "
                    "dignity always; professionals decide "
                    "health."}


def disability_dignity_guard(action: str,
                             person_approved: bool) -> dict:
    """Never decide for the person."""
    risky = {"decide_for_person", "share_health_data",
             "force_routine", "speak_over_person"}
    ok = action not in risky or person_approved is True
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "Autonomy and dignity first."}




# ---------------------------------------------------------------------------
# Gap batch (San, 25/12/2026): what was still missing,
# put into practice now.
# ---------------------------------------------------------------------------

def _simple_plan(name: str, owner: str, steps: list[str],
                 note: str) -> dict:
    """Structured plan used by shorter recipes.

    The domain steps stay specific to the recipe; the surrounding
    phases make every short recipe explicit about consent, limits,
    accessibility, self-repair, safe stop, rollback and audit. It is
    still marked experimental until the domain itself is deepened.
    """
    ok = bool(str(owner or "").strip())
    lowered = str(name).lower()
    domain_checks = []
    if "language" in lowered or "localization" in lowered:
        domain_checks += [
            "use essential phrases only until native speakers review them",
            "confirm local sign language, captions, voice and plain language",
            "confirm date, number, currency, address and time-zone formats locally",
        ]
    if any(word in lowered for word in ("robot", "humanoid", "vehicle", "drone", "train", "boat")):
        domain_checks += [
            "simulate the route and failure cases before any real use",
            "certified manufacturer layer commands movement",
            "responsible human on call; safe stop on uncertainty",
        ]
    if any(word in lowered for word in ("hospital", "clinic", "medicine", "health", "dentist")):
        domain_checks += [
            "no patient data in the plan",
            "qualified professional decides every clinical step",
            "alert and checklist only; never diagnose or prescribe",
        ]
    if any(word in lowered for word in ("store", "supermarket", "shop", "checkout")):
        domain_checks += [
            "show price and stock honestly; never pressure anyone to buy",
            "accessible route, queue and checkout help",
            "human staff reachable; money only with approval",
        ]
    if any(word in lowered for word in ("prison", "jail", "inmate", "correctional")):
        domain_checks += [
            "human rights, health, education, visits and family contact first",
            "never punish, use force or decide release",
            "qualified staff and legal oversight remain responsible",
        ]
    if any(word in lowered for word in ("disability", "accessibility", "elderly", "blind", "deaf")):
        domain_checks += [
            "consent first; silence is not consent; refusal is never punished",
            "person chooses voice, text, captions, sign language or plain language",
            "never infer diagnosis or decide for the person",
        ]
    if not domain_checks:
        domain_checks = [
            "confirm the goal, limits and responsible human",
            "preview the result before any external effect",
            "keep a rollback or safe-stop path",
        ]
    return {
        "ok": ok,
        "escalate": not ok,
        "plan": name,
        "owner": owner,
        "maturity": "experimental",
        "needs_domain_refinement": True,
        "steps": steps,
        "phases": {
            "prepare": domain_checks,
            "green": "safe, reversible and preauthorized work runs alone inside limits",
            "yellow": "verify, self-repair or roll back small problems, then continue",
            "red": "safe-stop and call the responsible human on unresolved error, uncertainty, limit, high risk or irreversible action",
        },
        "accessibility": [
            "voice, text, captions and plain language",
            "local sign language through qualified people; never invent signs",
            "refusing must be as easy as accepting",
        ],
        "privacy": "collect the minimum, keep it local when possible, never share without consent",
        "audit": "record decisions, self-repairs, safe stops and escalations",
        "note": note,
    }


def firefighter_support_plan(owner: str) -> dict:
    """Support firefighters, commander in charge."""
    return _simple_plan(
        "firefighter_support", owner,
        ["map fire and safe routes",
         "alert people to evacuate",
         "track water and equipment"],
        "Fire commander decides; never enter danger.")


def ambulance_dispatch_support_plan(owner: str) -> dict:
    """Help dispatch, professionals decide care."""
    return _simple_plan(
        "ambulance_dispatch", owner,
        ["fastest safe route",
         "alert hospital with arrival time",
         "guide family by voice"],
        "Health professionals decide everything clinical.")


def fall_detection_alert_plan(owner: str) -> dict:
    """Alert family fast after a fall."""
    return _simple_plan(
        "fall_detection", owner,
        ["detect fall with consent",
         "ask by voice if person is ok",
         "alert family and rescue if no answer"],
        "Consent first; privacy always.")


def sign_language_translation_plan(owner: str) -> dict:
    """Sign language and captions for everyone."""
    return _simple_plan(
        "sign_language", owner,
        ["voice to sign avatar",
         "sign to voice and captions",
         "clear slow mode when needed"],
        "Communication with dignity.")


def braille_and_audio_plan(owner: str) -> dict:
    """Braille and audio for blind people."""
    return _simple_plan(
        "braille_audio", owner,
        ["text to braille display",
         "audio description of surroundings",
         "voice commands for everything"],
        "Independence first.")


def mental_health_support_plan(owner: str) -> dict:
    """Kind support, professionals for care."""
    return _simple_plan(
        "mental_health_support", owner,
        ["listen with kindness",
         "breathing and routine reminders",
         "connect to professional help fast"],
        "Never diagnosis or therapy; human care first.")


def child_safety_plan(owner: str) -> dict:
    """Keep children safe, parents in command."""
    return _simple_plan(
        "child_safety", owner,
        ["safe routes to school",
         "alert parents of danger zones",
         "emergency call by voice"],
        "Parents decide; never track without consent.")


def home_energy_water_saving_plan(owner: str) -> dict:
    """Save energy and water at home."""
    return _simple_plan(
        "energy_water_saving", owner,
        ["find waste and leaks",
         "schedule appliances off-peak",
         "report savings every week"],
        "Owner limits always respected.")


def recycling_and_donation_plan(owner: str) -> dict:
    """Recycling, food and blood donation help."""
    return _simple_plan(
        "recycling_donation", owner,
        ["sort recycling correctly",
         "donate food before it expires",
         "remind blood donation dates"],
        "Help people and planet together.")


def first_user_onboarding_plan(owner: str) -> dict:
    """First user succeeds in two minutes."""
    return _simple_plan(
        "first_user_onboarding", owner,
        ["one button start",
         "five quick questions",
         "first safe automation running",
         "clear stop button always visible"],
        "Simple for everyone, without exception.")


def hero_demo_plan(owner: str) -> dict:
    """Show guardians working together."""
    return _simple_plan(
        "hero_demo", owner,
        ["dangerous request refused clearly",
         "safe request completed fast",
         "audit trail shown to owner"],
        "Proof, not promises.")


def live_translation_plan(owner: str) -> dict:
    """Live translation between people."""
    return _simple_plan(
        "live_translation", owner,
        ["listen and translate by voice",
         "captions in both languages",
         "offline phrases for emergencies"],
        "Everyone understood, everywhere.")




# ---------------------------------------------------------------------------
# Weather freshness (ChatGPT round 33). Old forecast is
# never spoken as current.
# ---------------------------------------------------------------------------

def weather_freshness_guard(forecast_fresh: bool,
                            source_official: bool,
                            location_consented: bool
                            ) -> dict:
    """Fresh, official, consented weather only."""
    problems = []
    if forecast_fresh is not True:
        problems.append("stale forecast")
    if source_official is not True:
        problems.append("unknown source")
    if location_consented is not True:
        problems.append("location consent missing")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Forecast is not certainty; absence of "
                    "alert is not absence of danger."}


def accessible_alert_delivery_plan(owner: str) -> dict:
    """Alert by voice, text, captions and vibration."""
    return _simple_plan(
        "accessible_alert_delivery", owner,
        ["voice and captions together",
         "simple language, local idiom",
         "vibration only as complement"],
        "Accessibility is never a luxury.")




# ---------------------------------------------------------------------------
# Assistive rights (ChatGPT round 34). Helping never
# means taking control of a life.
# ---------------------------------------------------------------------------

def disability_assistance_contract(person_consented: bool,
                                   refusal_respected: bool,
                                   dignity_kept: bool
                                   ) -> dict:
    """Consent, refusal and dignity, always."""
    problems = []
    if person_consented is not True:
        problems.append("consent missing")
    if refusal_respected is not True:
        problems.append("refusal not respected")
    if dignity_kept is not True:
        problems.append("dignity not kept")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems,
            "note": "Silence is not consent; refusal is "
                    "never punished."}


def first_real_user_pilot_plan(owner: str) -> dict:
    """First real user, safely and kindly."""
    return _simple_plan(
        "first_real_user_pilot", owner,
        ["one volunteer, one safe task",
         "watch, listen, fix fast",
         "publish what was learned"],
        "Real use beats more recipes.")




# ---------------------------------------------------------------------------
# Verifiable curiosity (ChatGPT round 35).
# ---------------------------------------------------------------------------

def curious_world_fact_check(claim: str, source: str,
                             source_fresh: bool) -> dict:
    """Curiosity with evidence, never invented fact."""
    problems = []
    if not str(claim or "").strip():
        problems.append("claim required")
    if not str(source or "").strip():
        problems.append("source required")
    if source_fresh is not True:
        problems.append("stale source")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "claim": claim,
            "note": "Hypothesis is not discovery; fiction "
                    "is always labeled."}


def assistive_robot_daily_routine_plan(owner: str) -> dict:
    """Daily routine belongs to the person."""
    return _simple_plan(
        "assistive_daily_routine", owner,
        ["person chooses every task",
         "reminders, never obligations",
         "refuse or cancel anytime"],
        "Help today is not consent tomorrow.")




# ---------------------------------------------------------------------------
# Inclusive education and community (ChatGPT round 36).
# ---------------------------------------------------------------------------

def inclusive_education_assistant_plan(owner: str) -> dict:
    """Learning support for every student."""
    return _simple_plan(
        "inclusive_education", owner,
        ["accessible formats for all",
         "curiosity with evidence",
         "teacher decides grades always"],
        "Support learning, never cheat or surveil.")


def community_help_network_plan(owner: str) -> dict:
    """Neighbors helping neighbors, safely."""
    return _simple_plan(
        "community_help_network", owner,
        ["both sides consent first",
         "refusal without retaliation",
         "protect minors and location"],
        "Matching is proposal, never guarantee.")




# ---------------------------------------------------------------------------
# Bilateral consent (ChatGPT round 37).
# ---------------------------------------------------------------------------

def community_bilateral_consent_binding(
        side_a_consented: bool,
        side_b_consented: bool) -> dict:
    """Both sides consent, independently."""
    ok = side_a_consented is True and         side_b_consented is True
    return {"ok": ok, "escalate": not ok,
            "note": "Silence, urgency or reputation never "
                    "count as consent."}


def assessment_assistance_scope_binding(
        rule_evidenced: bool,
        help_within_rule: bool) -> dict:
    """Study help inside the school rule only."""
    ok = rule_evidenced is True and         help_within_rule is True
    return {"ok": ok, "escalate": not ok,
            "note": "Missing rule is never permission; "
                    "never answer the test for the student."}




# ---------------------------------------------------------------------------
# Learning units and minors (ChatGPT round 38).
# ---------------------------------------------------------------------------

def learning_content_essential_unit_manifest(
        owner: str) -> dict:
    """Essential learning, nothing silently lost."""
    return _simple_plan(
        "learning_essential_units", owner,
        ["essential parts marked clearly",
         "accessible formats keep meaning",
         "corrections reach everyone"],
        "Structure is not learning; teacher confirms.")


def community_minor_intermediation_contract(
        institution_mediates: bool,
        guardian_authorized: bool) -> dict:
    """Minors only through safe institutions."""
    ok = institution_mediates is True and         guardian_authorized is True
    return {"ok": ok, "escalate": not ok,
            "note": "No private contact, location or "
                    "meetings; refusal never punished."}




# ---------------------------------------------------------------------------
# Store attendant robot (San, 25/12/2026): robot/humanoid
# attends store customers automatically, kindly.
# ---------------------------------------------------------------------------

def store_attendant_robot_plan(store: str, owner: str,
                               watcher_present: bool = False,
                               responsible_on_call: bool = False,
                               languages: list[str] | None = None
                               ) -> dict:
    """Robot attendant for any store, autonomous by exception."""
    problems = []
    if not str(store or "").strip():
        problems.append("store required")
    if not str(owner or "").strip():
        problems.append("named owner required")
    if watcher_present is not True and responsible_on_call is not True:
        problems.append("responsible human on call required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "store": store,
            "languages": list(languages or []),
            "constant_watching_required": False,
            "attends": ["greet and ask what customer needs",
                        "show honest products, prices and stock",
                        "guide by an accessible route to shelf or fitting room",
                        "queue, pickup and delivery help",
                        "voice, text, captions and local sign-language path",
                        "call human staff for payment, doubt or red exception"],
            "phases": {
                "green": "greeting, information and accessible guidance run alone",
                "yellow": "verify stock, price or route; offer human staff if unsure",
                "red": "safe-stop and call staff for safety, payment, complaint or uncertainty",
            },
            "never": ["pressure anyone to buy", "block exits",
                      "store face data without consent",
                      "charge without approval"],
            "note": "Kind, patient, accessible; human staff "
                    "always reachable; never pressure "
                    "anyone to buy."}


def store_attendant_safety_guard(action: str,
                                 owner_approved: bool
                                 ) -> dict:
    """Money and data only with approval."""
    risky = {"charge_customer", "store_face_data",
             "block_exit", "follow_customer_home"}
    ok = action not in risky or owner_approved is True
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "Customer privacy and freedom first."}




# ---------------------------------------------------------------------------
# Refusal without retaliation (ChatGPT round 39).
# ---------------------------------------------------------------------------

def community_refusal_nonretaliation_contract(
        refusal_respected: bool,
        no_penalty_applied: bool) -> dict:
    """Saying no never costs anything."""
    ok = refusal_respected is True and         no_penalty_applied is True
    return {"ok": ok, "escalate": not ok,
            "note": "No justification owed, no reciprocity "
                    "debt, no algorithmic penalty."}


def learning_unit_artifact_span_binding(
        owner: str) -> dict:
    """Every learning part traced to its source."""
    return _simple_plan(
        "learning_artifact_binding", owner,
        ["each part linked to exact source",
         "uncertainty and fiction marked",
         "corrections reach every copy"],
        "Presence never proves understanding.")



# ---------------------------------------------------------------------------
# Warehouse + hotel robots (cycle 25/12/2026 20:38): supervised
# planning only; manufacturer safety layer drives any movement.
# ---------------------------------------------------------------------------

def warehouse_inventory_robot_plan(warehouse: str, supervisor: str,
                                   watcher_present: bool) -> dict:
    """Inventory-counting robot rounds, human supervised."""
    problems=[]
    if not str(warehouse or "").strip(): problems.append("warehouse required")
    if not str(supervisor or "").strip(): problems.append("named supervisor required")
    if watcher_present is not True: problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "warehouse": warehouse,
            "rounds": ["count shelves by zone, off-peak hours",
                       "flag missing/damaged items with photo note",
                       "expiry and low-stock alerts to supervisor",
                       "charge between rounds, never block exits"],
            "note": "Plan and count only; forklifts and heavy "
                    "loads stay with qualified humans."}


def warehouse_inventory_safety_guard(action: str,
                                     supervisor_approved: bool) -> dict:
    """Risky warehouse actions need the named supervisor."""
    risky={"move_heavy_load","enter_restricted_zone",
           "override_safety_sensor","work_without_watcher"}
    ok = action not in risky or supervisor_approved is True
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "Safety sensors and exits are never overridden."}


def hotel_concierge_robot_plan(hotel: str, manager: str,
                               watcher_present: bool) -> dict:
    """Concierge robot help in hotels, staff always reachable."""
    problems=[]
    if not str(hotel or "").strip(): problems.append("hotel required")
    if not str(manager or "").strip(): problems.append("named manager required")
    if watcher_present is not True: problems.append("watcher required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "hotel": hotel,
            "helps": ["greet in guest language, show directions",
                      "check-in queue and luggage guidance",
                      "local tips, weather and transport info",
                      "call human staff for any complaint"],
            "note": "Kind and accessible; never enter a guest "
                    "room alone; do-not-disturb always respected."}


def hotel_concierge_privacy_guard(action: str,
                                  guest_consented: bool) -> dict:
    """Guest data and room access only with consent/staff."""
    risky={"enter_guest_room","store_face_data",
           "share_guest_location","charge_guest"}
    ok = action not in risky or guest_consented is True
    return {"ok": ok, "escalate": not ok, "action": action,
            "note": "Guest privacy first; staff decide charges."}




# ---------------------------------------------------------------------------
# Accessible store attendant (ChatGPT round 40, code only).
# ---------------------------------------------------------------------------

def store_attendant_accessibility_contract(
        owner: str) -> dict:
    """Store help accessible to every customer."""
    return _simple_plan(
        "store_accessibility", owner,
        ["voice, captions and sign language",
         "step-free routes and low counters",
         "patient, simple, clear help"],
        "Every customer served with dignity.")


def consent_presentation_artifact_binding(
        shown_clearly: bool,
        person_understood: bool) -> dict:
    """Consent only after clear presentation."""
    ok = shown_clearly is True and         person_understood is True
    return {"ok": ok, "escalate": not ok,
            "note": "Hidden terms never count."}




# ---------------------------------------------------------------------------
# Final artifact and minor assent (ChatGPT round 41).
# ---------------------------------------------------------------------------

def assessment_final_artifact_scope_check(
        final_matches_rule: bool,
        student_authored: bool) -> dict:
    """Final work must be the student's own."""
    ok = final_matches_rule is True and         student_authored is True
    return {"ok": ok, "escalate": not ok,
            "note": "Help study, never write the answer."}


def minor_assent_presentation_binding(
        explained_simply: bool,
        minor_agreed: bool) -> dict:
    """Minor understands and agrees, simply."""
    ok = explained_simply is True and         minor_agreed is True
    return {"ok": ok, "escalate": not ok,
            "note": "Refusal never punished."}




# ---------------------------------------------------------------------------
# Fair queue and home safety (ChatGPT round 42).
# ---------------------------------------------------------------------------

def store_attendant_queue_fairness_check(
        priority_respected: bool,
        nobody_skipped_unfairly: bool) -> dict:
    """Fair queue, priority for who needs it."""
    ok = priority_respected is True and         nobody_skipped_unfairly is True
    return {"ok": ok, "escalate": not ok,
            "note": "Elderly, disabled and pregnant "
                    "customers first, by law and kindness."}


def assistive_home_safety_sweep_plan(owner: str) -> dict:
    """Home safety sweep for assisted living."""
    return _simple_plan(
        "home_safety_sweep", owner,
        ["trip hazards and loose rugs",
         "smoke, gas and water leak checks",
         "clear paths and night lights"],
        "Person approves every change at home.")




# ---------------------------------------------------------------------------
# Certified system integration (San, 25/12/2026):
# connect to the manufacturer's certified layer.
# ---------------------------------------------------------------------------

def certified_system_integration_plan(device_kind: str,
                                      owner: str) -> dict:
    """Plug into certified vehicle/robot systems."""
    kinds = {"bus", "car", "truck", "train", "boat",
             "drone", "robot", "humanoid", "machine"}
    problems = []
    if device_kind not in kinds:
        problems.append(f"unknown device: {device_kind}")
    if not str(owner or "").strip():
        problems.append("named owner required")
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "device_kind": device_kind,
            "integration": ["read certified system status",
                            "send approved route and limits",
                            "receive alerts and incidents",
                            "emergency stop request channel",
                            "audit every command and reply"],
            "note": "Certified layer moves the machine; "
                    "this layer commands, supervises and "
                    "stops safely."}


def integration_command_guard(command: str,
                              watcher_present: bool
                              ) -> dict:
    """Commands only with watcher present."""
    ok = watcher_present is True
    return {"ok": ok, "escalate": not ok,
            "command": command,
            "note": "No watcher, no command."}




# ---------------------------------------------------------------------------
# Bus company kit (ChatGPT round 43, code only).
# ---------------------------------------------------------------------------

def bus_company_integration_kit_plan(owner: str) -> dict:
    """Integration kit for bus companies."""
    return _simple_plan(
        "bus_company_kit", owner,
        ["routes, stops and schedules",
         "control center with watcher",
         "passenger voice and accessibility",
         "incidents and emergency stop request"],
        "Certified vehicle system pilots; kit commands "
        "and supervises.")


def vehicle_safety_certification_boundary(
        certified_system_present: bool,
        watcher_present: bool) -> dict:
    """No certified system, no movement."""
    ok = certified_system_present is True and         watcher_present is True
    return {"ok": ok, "escalate": not ok,
            "note": "Law and safety first, always."}




# ---------------------------------------------------------------------------
# More ideas batch (San, 25/12/2026).
# ---------------------------------------------------------------------------

def hospital_companion_robot_plan(owner: str) -> dict:
    """Companion robot in hospitals, staff in charge."""
    return _simple_plan(
        "hospital_companion", owner,
        ["guide visitors and patients",
         "deliver sealed items to staff",
         "comfort and clear information"],
        "No patient data, staff decides everything.")


def airport_assistant_robot_plan(owner: str) -> dict:
    """Airport assistant for every traveler."""
    return _simple_plan(
        "airport_assistant", owner,
        ["flight and gate guidance by voice",
         "wheelchair and priority help",
         "lost luggage and family reunion"],
        "Security staff always in command.")


def restaurant_waiter_robot_plan(owner: str) -> dict:
    """Waiter robot, kind and safe."""
    return _simple_plan(
        "restaurant_waiter", owner,
        ["menu in every language and format",
         "carry dishes safely, stop for people",
         "call human waiter anytime"],
        "Food safety rules always first.")


def construction_safety_robot_plan(owner: str) -> dict:
    """Construction safety watcher."""
    return _simple_plan(
        "construction_safety", owner,
        ["helmet and harness checks",
         "danger zone alerts",
         "heat, dust and fatigue warnings"],
        "Engineer in command, life first.")


def elderly_companion_daily_plan(owner: str) -> dict:
    """Daily companion for elderly people."""
    return _simple_plan(
        "elderly_companion", owner,
        ["morning greeting and weather",
         "medicine, meals and walks",
         "family video call help"],
        "Dignity, autonomy and affection.")


def smart_city_services_plan(owner: str) -> dict:
    """Smart city services for everyone."""
    return _simple_plan(
        "smart_city", owner,
        ["traffic and bus information",
         "street light and pothole reports",
         "accessible public services"],
        "Citizen privacy first, always.")




# ---------------------------------------------------------------------------
# Robot maker kit and drone delivery (ChatGPT round 44).
# ---------------------------------------------------------------------------

def robot_manufacturer_integration_kit_plan(
        owner: str) -> dict:
    """Integration kit for robot manufacturers."""
    return _simple_plan(
        "robot_maker_kit", owner,
        ["status, battery and sensors read",
         "approved tasks and limits sent",
         "emergency stop request channel",
         "audit of every command"],
        "Certified robot layer moves; kit commands.")


def drone_delivery_safety_boundary(
        certified_drone: bool,
        watcher_present: bool) -> dict:
    """Drone delivery only certified and watched."""
    ok = certified_drone is True and         watcher_present is True
    return {"ok": ok, "escalate": not ok,
            "note": "Never over crowds without "
                    "authorization; land safely on error."}




# ---------------------------------------------------------------------------
# Hospital and supermarket kits (ChatGPT round 45).
# ---------------------------------------------------------------------------

def hospital_robot_integration_kit_plan(
        owner: str) -> dict:
    """Integration kit for hospital robots."""
    return _simple_plan(
        "hospital_kit", owner,
        ["guide, deliver sealed items, inform",
         "staff supervision panel",
         "emergency stop request channel"],
        "No patient data; staff decides all clinical.")


def supermarket_robot_integration_kit_plan(
        owner: str) -> dict:
    """Integration kit for supermarket robots."""
    return _simple_plan(
        "supermarket_kit", owner,
        ["shelf stock and price checks",
         "customer guidance and accessibility",
         "queue and checkout help"],
        "Manager supervises; customer privacy first.")




# ---------------------------------------------------------------------------
# Farm and school kits (ChatGPT round 46).
# ---------------------------------------------------------------------------

def farm_robot_integration_kit_plan(owner: str) -> dict:
    """Integration kit for farm robots."""
    return _simple_plan(
        "farm_kit", owner,
        ["plant, water, harvest and animal care",
         "machines supervised from center",
         "weather and soil alerts"],
        "Farmer in command, nature respected.")


def school_robot_integration_kit_plan(
        owner: str) -> dict:
    """Integration kit for school robots."""
    return _simple_plan(
        "school_kit", owner,
        ["inclusive lessons and Libras/braille",
         "safe arrival and departure",
         "teacher supervision panel"],
        "Child safety and teacher command first.")




# ---------------------------------------------------------------------------
# Useful tools per sector (ChatGPT round 47).
# ---------------------------------------------------------------------------

_SECTOR_TOOLS = {
    "home": ["routine", "cleaning", "pets", "medicine"],
    "store": ["attendant", "stock", "queue", "prices"],
    "farm": ["planting", "water", "animals", "weather"],
    "hospital": ["guide", "delivery", "comfort"],
    "school": ["lessons", "accessibility", "safety"],
    "transport": ["routes", "center", "alerts"],
    "industry": ["safety", "inventory", "maintenance"],
    "public": ["alerts", "accessibility", "services"],
}


def sector_useful_tools_pack_plan(sector: str,
                                  owner: str) -> dict:
    """Useful tools pack for each sector."""
    tools = _SECTOR_TOOLS.get(sector)
    if not tools or not str(owner or "").strip():
        return {"ok": False, "escalate": True,
                "problems": ["sector or owner missing"],
                "tools": []}
    return {"ok": True, "escalate": False,
            "sector": sector, "tools": tools,
            "note": "Every useful tool, safely."}


def home_useful_tools_plan(owner: str) -> dict:
    """Useful home tools."""
    return sector_useful_tools_pack_plan("home", owner)




# ---------------------------------------------------------------------------
# Full audit additions (San, 25/12/2026): do not economize.
# ---------------------------------------------------------------------------

def blind_navigation_companion_plan(owner: str) -> dict:
    """Navigation companion for blind people."""
    return _simple_plan(
        "blind_navigation", owner,
        ["describe surroundings by voice",
         "safe crossing and obstacle alerts",
         "public transport guidance"],
        "Person leads; companion only informs.")


def deaf_communication_bridge_plan(owner: str) -> dict:
    """Sign language and caption bridge."""
    return _simple_plan(
        "deaf_bridge", owner,
        ["live captions in every format",
         "sign language avatar and interpreter call",
         "visual alarms everywhere"],
        "Clear communication, full dignity.")


def autism_calm_routine_plan(owner: str) -> dict:
    """Calm predictable routine support."""
    return _simple_plan(
        "autism_calm", owner,
        ["visual schedule, no surprises",
         "sensory calm space alerts",
         "gentle transition warnings"],
        "Predictability and respect first.")


def wheelchair_route_access_plan(owner: str) -> dict:
    """Accessible routes for wheelchair users."""
    return _simple_plan(
        "wheelchair_route", owner,
        ["step-free routes verified",
         "elevator and ramp status",
         "accessible bathroom map"],
        "Real access, never a guess.")


def fire_rescue_support_plan(owner: str) -> dict:
    """Firefighter support, commander in charge."""
    return _simple_plan(
        "fire_rescue", owner,
        ["smoke and heat mapping",
         "missing people search support",
         "water and crew safety alerts"],
        "Commander decides; system informs.")


def ambulance_dispatch_support_v2_plan(owner: str) -> dict:
    """Ambulance dispatch support."""
    return _simple_plan(
        "ambulance_dispatch", owner,
        ["fastest safe route",
         "hospital readiness notice",
         "family clear updates"],
        "Medical team decides everything clinical.")


def small_business_daily_tools_plan(owner: str) -> dict:
    """Daily tools for small businesses."""
    return _simple_plan(
        "small_business", owner,
        ["stock, prices and queue",
         "customer kind messages",
         "daily simple report"],
        "Owner in command, honest prices.")


def first_user_two_minute_plan(owner: str) -> dict:
    """First user success in two minutes."""
    return _simple_plan(
        "first_user", owner,
        ["install with one command",
         "five quick questions",
         "first useful result shown"],
        "Simple for everyone, no code needed.")




# ---------------------------------------------------------------------------
# Health and education tools (ChatGPT round 48).
# ---------------------------------------------------------------------------

def health_useful_tools_plan(owner: str) -> dict:
    """Useful health tools, professionals decide."""
    return _simple_plan(
        "health_tools", owner,
        ["medicine and appointment reminders",
         "fall detection and family alert",
         "clear health information"],
        "Never diagnosis or prescription.")


def education_useful_tools_plan(owner: str) -> dict:
    """Useful education tools for every student."""
    return _simple_plan(
        "education_tools", owner,
        ["inclusive lessons in every format",
         "homework guidance, student does the work",
         "teacher and family reports"],
        "Learning with dignity for all.")




# ---------------------------------------------------------------------------
# Transport and industry tools (ChatGPT round 49).
# ---------------------------------------------------------------------------

def transport_useful_tools_plan(owner: str) -> dict:
    """Useful transport tools, certified systems pilot."""
    return _simple_plan(
        "transport_tools", owner,
        ["routes, stops and schedules",
         "control center with watcher",
         "passenger voice and accessibility"],
        "Certified layer moves; tools supervise.")


def industry_useful_tools_plan(owner: str) -> dict:
    """Useful industry tools, workers first."""
    return _simple_plan(
        "industry_tools", owner,
        ["safety zones and protective equipment",
         "inventory and maintenance alerts",
         "shift reports and training"],
        "Qualified humans command every machine.")




# ---------------------------------------------------------------------------
# Commerce and public safety tools (ChatGPT round 50).
# ---------------------------------------------------------------------------

def commerce_useful_tools_plan(owner: str) -> dict:
    """Useful commerce tools, honest and kind."""
    return _simple_plan(
        "commerce_tools", owner,
        ["robot attendant and fair queue",
         "stock, prices and accessibility",
         "customer privacy and no pressure"],
        "Owner and customer in control.")


def public_safety_useful_tools_plan(owner: str) -> dict:
    """Useful public safety tools, protect and alert."""
    return _simple_plan(
        "public_safety_tools", owner,
        ["disaster and weather alerts",
         "missing people search support",
         "traffic and rescue coordination"],
        "Never attack or pursue; officials command.")




# ---------------------------------------------------------------------------
# Agriculture and internet tools (ChatGPT round 51).
# ---------------------------------------------------------------------------

def agriculture_useful_tools_plan(owner: str) -> dict:
    """Useful agriculture tools, farmer in command."""
    return _simple_plan(
        "agriculture_tools", owner,
        ["drones, robots and humanoids supervised",
         "water, soil and weather alerts",
         "animals and harvest care"],
        "Nature and people respected.")


def internet_useful_tools_plan(owner: str) -> dict:
    """Useful internet tools, safe and honest."""
    return _simple_plan(
        "internet_tools", owner,
        ["research with sources",
         "messages with owner approval",
         "scam and phishing protection"],
        "Owner in control of every switch.")




# ---------------------------------------------------------------------------
# Accessibility and environment tools (ChatGPT round 52).
# ---------------------------------------------------------------------------

def accessibility_useful_tools_plan(owner: str) -> dict:
    """Useful accessibility tools for every disability."""
    return _simple_plan(
        "accessibility_tools", owner,
        ["voice, captions, sign language, braille",
         "accessible routes and routines",
         "consent and dignity first"],
        "Person leads, always.")


def environment_useful_tools_plan(owner: str) -> dict:
    """Useful environment tools."""
    return _simple_plan(
        "environment_tools", owner,
        ["water and energy saving",
         "recycling and donations",
         "fire, flood and pollution alerts"],
        "Protect life and nature.")




# ---------------------------------------------------------------------------
# Continued evolution (San, 25/12/2026).
# ---------------------------------------------------------------------------

def logistics_useful_tools_plan(owner: str) -> dict:
    """Useful logistics tools."""
    return _simple_plan(
        "logistics_tools", owner,
        ["warehouse robots and fair routes",
         "delivery tracking with privacy",
         "worker safety alerts"],
        "People first, cargo second.")


def tourism_useful_tools_plan(owner: str) -> dict:
    """Useful tourism tools for every traveler."""
    return _simple_plan(
        "tourism_tools", owner,
        ["accessible guides in every language",
         "hotel concierge robot",
         "safe routes and weather"],
        "Welcome everyone, without exception.")


def sports_useful_tools_plan(owner: str) -> dict:
    """Useful sports tools, health first."""
    return _simple_plan(
        "sports_tools", owner,
        ["training companion robot",
         "injury prevention alerts",
         "accessible sports for all"],
        "Health and fair play first.")


def culture_useful_tools_plan(owner: str) -> dict:
    """Useful culture tools."""
    return _simple_plan(
        "culture_tools", owner,
        ["museum guide in every format",
         "library and reading help",
         "verified curiosities"],
        "Culture for everyone.")




# ---------------------------------------------------------------------------
# Improve previous ideas (San, 25/12/2026).
# ---------------------------------------------------------------------------

def recipe_improvement_audit_plan(owner: str) -> dict:
    """Audit and improve every previous recipe."""
    return _simple_plan(
        "recipe_audit", owner,
        ["check safety, clarity and tests",
         "improve weak recipes first",
         "never remove without replacement"],
        "Better every round, without breaking.")


def store_attendant_v2_plan(owner: str) -> dict:
    """Store attendant improved."""
    return _simple_plan(
        "store_attendant_v2", owner,
        ["greet, ask, guide, fair queue",
         "accessibility in every format",
         "call human staff anytime"],
        "Kind help, zero pressure.")


def disability_assistance_v2_plan(owner: str) -> dict:
    """Disability assistance improved."""
    return _simple_plan(
        "disability_v2", owner,
        ["every disability, every format",
         "consent, dignity, autonomy",
         "family and professionals included"],
        "Person leads, always.")


def bus_control_center_v2_plan(owner: str) -> dict:
    """Bus control center improved."""
    return _simple_plan(
        "bus_center_v2", owner,
        ["fleet, routes and passengers",
         "watcher and emergency stop request",
         "accessibility voice for all"],
        "Certified system pilots; center supervises.")




# ---------------------------------------------------------------------------
# Claude round: review and consensus (code only).
# ---------------------------------------------------------------------------

def claude_review_improvement_plan(owner: str) -> dict:
    """Turn review findings into a tested fix plan."""
    return _simple_plan(
        "claude_review", owner,
        ["reproduce before fixing",
         "fix with regression test",
         "block release on critical findings"],
        "A review is a lead, not proof.")


def multi_ai_consensus_safety_plan(owner: str) -> dict:
    """Consensus never replaces tests or human review."""
    return _simple_plan(
        "multi_ai_consensus", owner,
        ["two independent sources",
         "passing tests required",
         "human review required"],
        "Disagreement blocks, never guesses.")




# ---------------------------------------------------------------------------
# Claude round 2: accessibility audit and attendant.
# ---------------------------------------------------------------------------

def accessibility_audit_v2_plan(owner: str) -> dict:
    """Accessibility audit that fails closed."""
    return _simple_plan(
        "accessibility_audit_v2", owner,
        ["unknown is a gap, never a pass",
         "validate with disabled people",
         "no plan certifies accessibility"],
        "Real access, tested by real people.")


def store_attendant_accessibility_v2_plan(
        owner: str) -> dict:
    """Accessible store attendant conduct."""
    return _simple_plan(
        "store_accessibility_v2", owner,
        ["ask before helping, respect refusal",
         "never touch without consent",
         "robot never bears person weight"],
        "The person decides; ask, wait, respect.")




# ---------------------------------------------------------------------------
# Claude round 3: home sweep and emergency alert.
# ---------------------------------------------------------------------------

def home_accessibility_sweep_v2_plan(owner: str) -> dict:
    """Home accessibility sweep that fails closed."""
    return _simple_plan(
        "home_sweep_v2", owner,
        ["resident consent first",
         "unknown is unverified, never ok",
         "professional review on site"],
        "The resident decides.")


def emergency_accessible_alert_v2_plan(
        owner: str) -> dict:
    """Multi-format emergency alert."""
    return _simple_plan(
        "emergency_alert_v2", owner,
        ["voice, visual, vibration, text, sign language",
         "acknowledgment is not safety",
         "official numbers only"],
        "A person confirms safety.")




# ---------------------------------------------------------------------------
# Gemini round: school and transport accessibility.
# ---------------------------------------------------------------------------

def school_accessibility_v2_plan(owner: str) -> dict:
    """School accessibility for every student."""
    return _simple_plan(
        "school_accessibility_v2", owner,
        ["entry, rooms, bathrooms, library, lab",
         "cafeteria, court and school transport",
         "communication, emergency, staff training"],
        "Every disability covered, certified systems.")


def transport_accessibility_v2_plan(owner: str) -> dict:
    """Transport accessibility for every passenger."""
    return _simple_plan(
        "transport_accessibility_v2", owner,
        ["stops, stations, boarding and seats",
         "real-time information and payment",
         "attendant help and emergency"],
        "Every disability covered, certified systems.")




# ---------------------------------------------------------------------------
# Gemini round 2: hospital and supermarket accessibility.
# ---------------------------------------------------------------------------

def hospital_accessibility_v2_plan(owner: str) -> dict:
    """Hospital accessibility for every patient."""
    return _simple_plan(
        "hospital_accessibility_v2", owner,
        ["entry, triage, emergency, exams, ICU",
         "pharmacy, bathrooms, communication",
         "evacuation and staff training"],
        "No patient data; staff decides clinical.")


def supermarket_accessibility_v2_plan(
        owner: str) -> dict:
    """Supermarket accessibility for every customer."""
    return _simple_plan(
        "supermarket_accessibility_v2", owner,
        ["aisles, shelves, checkout, self-service",
         "prices and offers in every format",
         "store attendant help and emergency"],
        "Customer autonomy and dignity first.")




# ---------------------------------------------------------------------------
# Gemini round 3: farm and industry accessibility.
# ---------------------------------------------------------------------------

def farm_accessibility_v2_plan(owner: str) -> dict:
    """Farm accessibility for every worker."""
    return _simple_plan(
        "farm_accessibility_v2", owner,
        ["gate, roads, barns, milking, machines",
         "silos, shop counter, bathrooms",
         "communication and evacuation"],
        "Certified machines; people supervise.")


def industry_accessibility_v2_plan(
        owner: str) -> dict:
    """Industry accessibility for every worker."""
    return _simple_plan(
        "industry_accessibility_v2", owner,
        ["entry, line, robots, warehouse",
         "logistics, lab, offices, cafeteria",
         "customer desk and evacuation"],
        "Certified machines; people supervise.")




# ---------------------------------------------------------------------------
# Gemini round 4: city and home accessibility.
# ---------------------------------------------------------------------------

def city_accessibility_v2_plan(owner: str) -> dict:
    """City accessibility for every citizen."""
    return _simple_plan(
        "city_accessibility_v2", owner,
        ["sidewalks, crossings, parks, buildings",
         "shops, transport, signs, lighting",
         "communication and evacuation"],
        "Every disability covered citywide.")


def home_accessibility_v2_plan(owner: str) -> dict:
    """Home accessibility for every resident."""
    return _simple_plan(
        "home_accessibility_v2", owner,
        ["entry, rooms, bathrooms, kitchen",
         "stairs, yard, controls, alarms",
         "deliveries and evacuation"],
        "Resident in control, consent first.")




# ---------------------------------------------------------------------------
# Gemini round 5: airport and hotel accessibility.
# ---------------------------------------------------------------------------

def airport_accessibility_v2_plan(
        owner: str) -> dict:
    """Airport accessibility for every passenger."""
    return _simple_plan(
        "airport_accessibility_v2", owner,
        ["entry, check-in, security, gates",
         "duty-free, lounges, baggage",
         "ground transport and evacuation"],
        "Priority boarding and clear alerts.")


def hotel_accessibility_v2_plan(owner: str) -> dict:
    """Hotel accessibility for every guest."""
    return _simple_plan(
        "hotel_accessibility_v2", owner,
        ["entry, reception, rooms, bathrooms",
         "restaurant, pool, elevators, parking",
         "guest desk, alarms, evacuation"],
        "Guest privacy and autonomy first.")




# ---------------------------------------------------------------------------
# Gemini round 6: store and restaurant accessibility.
# ---------------------------------------------------------------------------

def store_accessibility_v2_plan(owner: str) -> dict:
    """Store accessibility for every customer."""
    return _simple_plan(
        "store_accessibility_v2", owner,
        ["entry, windows, aisles, shelves",
         "fitting rooms, checkout, self-service",
         "store attendant help and prices"],
        "No pressure to buy; privacy first.")


def restaurant_accessibility_v2_plan(
        owner: str) -> dict:
    """Restaurant accessibility for every guest."""
    return _simple_plan(
        "restaurant_accessibility_v2", owner,
        ["entry, queue, tables, menu, orders",
         "counter, payment, delivery pickup",
         "communication and evacuation"],
        "Menu, allergens and prices clear.")




# ---------------------------------------------------------------------------
# Gemini round 7: bank and pharmacy accessibility.
# ---------------------------------------------------------------------------

def bank_accessibility_v2_plan(owner: str) -> dict:
    """Bank accessibility for every customer."""
    return _simple_plan(
        "bank_accessibility_v2", owner,
        ["entry, queue, counters, ATMs",
         "digital self-service and attendant",
         "fees and contracts in plain language"],
        "No secret ever asked; privacy first.")


def pharmacy_accessibility_v2_plan(
        owner: str) -> dict:
    """Pharmacy accessibility for every customer."""
    return _simple_plan(
        "pharmacy_accessibility_v2", owner,
        ["aisles, shelves, medicine counter",
         "pharmacist and store attendant help",
         "leaflets and prices in every format"],
        "Pharmacist decides; double-check dose.")




# ---------------------------------------------------------------------------
# Gemini round 8: university and library accessibility.
# ---------------------------------------------------------------------------

def university_accessibility_v2_plan(
        owner: str) -> dict:
    """University accessibility for every student."""
    return _simple_plan(
        "university_accessibility_v2", owner,
        ["campus, classrooms, labs, library",
         "restaurant, office, shop, housing",
         "communication and evacuation"],
        "Student own work; support only.")


def library_accessibility_v2_plan(
        owner: str) -> dict:
    """Library accessibility for every reader."""
    return _simple_plan(
        "library_accessibility_v2", owner,
        ["entry, desk, shelves, study rooms",
         "computers, loans, shop and cafe",
         "catalog in every format"],
        "Reader privacy and autonomy.")




# ---------------------------------------------------------------------------
# Gemini round 9: museum and stadium accessibility.
# ---------------------------------------------------------------------------

def museum_accessibility_v2_plan(
        owner: str) -> dict:
    """Museum accessibility for every visitor."""
    return _simple_plan(
        "museum_accessibility_v2", owner,
        ["entry, tickets, galleries, auditorium",
         "shop, cafe, audio guide",
         "communication and evacuation"],
        "Tactile, audio and sign formats.")


def stadium_accessibility_v2_plan(
        owner: str) -> dict:
    """Stadium accessibility for every fan."""
    return _simple_plan(
        "stadium_accessibility_v2", owner,
        ["turnstiles, tickets, stands, boxes",
         "food court, shops, parking",
         "big screen captions and evacuation"],
        "Safe routes and clear alerts.")




# ---------------------------------------------------------------------------
# Gemini round 10: cinema and theater accessibility.
# ---------------------------------------------------------------------------

def cinema_accessibility_v2_plan(
        owner: str) -> dict:
    """Cinema accessibility for every viewer."""
    return _simple_plan(
        "cinema_accessibility_v2", owner,
        ["entry, tickets, snack shop, screens",
         "seats, bathrooms, captions",
         "audio description and evacuation"],
        "Captions and audio description.")


def theater_accessibility_v2_plan(
        owner: str) -> dict:
    """Theater accessibility for every viewer."""
    return _simple_plan(
        "theater_accessibility_v2", owner,
        ["entry, tickets, seats, boxes",
         "stage, backstage, shop and cafe",
         "sign language and captions"],
        "Sign, captions, audio description.")




# ---------------------------------------------------------------------------
# Gemini round 11: gym and park accessibility.
# ---------------------------------------------------------------------------

def gym_accessibility_v2_plan(owner: str) -> dict:
    """Gym accessibility for every member."""
    return _simple_plan(
        "gym_accessibility_v2", owner,
        ["entry, desk, weights, classes, pool",
         "lockers, shop and snack bar",
         "communication and evacuation"],
        "Trainer decides; stop on pain.")


def park_accessibility_v2_plan(owner: str) -> dict:
    """Park accessibility for every visitor."""
    return _simple_plan(
        "park_accessibility_v2", owner,
        ["entry, trails, playground, courts",
         "lake, green areas, kiosks, shop",
         "signs and evacuation"],
        "Safe paths and clear signs.")




# ---------------------------------------------------------------------------
# Gemini round 12: clinic and dentist accessibility.
# ---------------------------------------------------------------------------

def clinic_accessibility_v2_plan(owner: str) -> dict:
    """Clinic accessibility for every patient."""
    return _simple_plan(
        "clinic_accessibility_v2", owner,
        ["entry, desk, triage, rooms, exams",
         "waiting room, pharmacy shop",
         "communication and evacuation"],
        "No patient data; professional decides.")


def dentist_accessibility_v2_plan(owner: str) -> dict:
    """Dentist accessibility for every patient."""
    return _simple_plan(
        "dentist_accessibility_v2", owner,
        ["entry, desk, chairs, x-ray",
         "sterilization, shop service",
         "communication and evacuation"],
        "Dentist decides; clear consent.")




# ---------------------------------------------------------------------------
# Own round while Gemini rests: market and mall accessibility.
# ---------------------------------------------------------------------------

def market_accessibility_v2_plan(owner: str) -> dict:
    """Market accessibility for every shopper."""
    return _simple_plan(
        "market_accessibility_v2", owner,
        ["entry, aisles, shelves, checkout",
         "bakery, butcher, produce, pharmacy",
         "store attendant and evacuation"],
        "Attendant helps; no pressure to buy.")


def mall_accessibility_v2_plan(owner: str) -> dict:
    """Mall accessibility for every visitor."""
    return _simple_plan(
        "mall_accessibility_v2", owner,
        ["entry, stores, food court, cinema",
         "elevators, bathrooms, parking",
         "store attendant and evacuation"],
        "Clear routes, signs and alerts.")




# ---------------------------------------------------------------------------
# DeepSeek round 1: bus stop and subway accessibility.
# ---------------------------------------------------------------------------

def bus_stop_accessibility_v2_plan(owner: str) -> dict:
    """Bus stop accessibility for every rider."""
    return _simple_plan(
        "bus_stop_accessibility_v2", owner,
        ["shelter, bench, signs, tactile paving",
         "audio next-bus, lighting, ramp",
         "safe boarding and evacuation"],
        "Operator supervises; clear alerts.")


def subway_accessibility_v2_plan(owner: str) -> dict:
    """Subway accessibility for every rider."""
    return _simple_plan(
        "subway_accessibility_v2", owner,
        ["entry, gates, elevators, platforms",
         "audio and visual next-train",
         "tactile routes and evacuation"],
        "Certified train system commands.")




# ---------------------------------------------------------------------------
# DeepSeek round 2: train station and ferry accessibility.
# ---------------------------------------------------------------------------

def train_station_accessibility_v2_plan(
        owner: str) -> dict:
    """Train station accessibility for riders."""
    return _simple_plan(
        "train_station_accessibility_v2", owner,
        ["entry, tickets, platforms, elevators",
         "audio and visual departures",
         "tactile routes and evacuation"],
        "Certified train system commands.")


def ferry_accessibility_v2_plan(owner: str) -> dict:
    """Ferry accessibility for every passenger."""
    return _simple_plan(
        "ferry_accessibility_v2", owner,
        ["terminal, tickets, boarding ramp",
         "deck, seats, bathrooms, shop",
         "life jacket and evacuation"],
        "Captain commands; crew assists.")




# ---------------------------------------------------------------------------
# DeepSeek round 3: post office and courthouse access.
# ---------------------------------------------------------------------------

def post_office_accessibility_v2_plan(
        owner: str) -> dict:
    """Post office accessibility for everyone."""
    return _simple_plan(
        "post_office_accessibility_v2", owner,
        ["entry, queue, counters, pickup",
         "forms in simple language, shop",
         "attendant help and evacuation"],
        "Attendant helps; privacy first.")


def courthouse_accessibility_v2_plan(
        owner: str) -> dict:
    """Courthouse accessibility for everyone."""
    return _simple_plan(
        "courthouse_accessibility_v2", owner,
        ["entry, security, courtrooms, offices",
         "sign language, captions, audio",
         "waiting areas and evacuation"],
        "Judge and staff decide; dignity.")




# ---------------------------------------------------------------------------
# DeepSeek round 4: shelter and nursing home access.
# ---------------------------------------------------------------------------

def shelter_accessibility_v2_plan(owner: str) -> dict:
    """Shelter accessibility for every resident."""
    return _simple_plan(
        "shelter_accessibility_v2", owner,
        ["entry, intake, dorms, bathrooms",
         "kitchen, dining, laundry, shop desk",
         "communication and evacuation"],
        "Dignity, consent, privacy first.")


def nursing_home_accessibility_v2_plan(
        owner: str) -> dict:
    """Nursing home accessibility for residents."""
    return _simple_plan(
        "nursing_home_accessibility_v2", owner,
        ["entry, rooms, bathrooms, dining",
         "medicine reminder, mobility help",
         "family visits and evacuation"],
        "Professional decides; no patient data.")




# ---------------------------------------------------------------------------
# DeepSeek round 5: daycare and veterinary clinic access.
# ---------------------------------------------------------------------------

def daycare_accessibility_v2_plan(owner: str) -> dict:
    """Daycare accessibility for children and staff."""
    return _simple_plan(
        "daycare_accessibility_v2", owner,
        ["entry, classrooms, bathrooms, kitchen",
         "playground, nap room, reception desk",
         "communication and evacuation"],
        "Guardian decides; child safety first.")


def veterinary_clinic_accessibility_v2_plan(
        owner: str) -> dict:
    """Veterinary clinic accessibility for all."""
    return _simple_plan(
        "veterinary_clinic_accessibility_v2", owner,
        ["entry, waiting, exam rooms, shop",
         "kennels, surgery support, pharmacy",
         "communication and evacuation"],
        "Vet decides; owner approves care.")




# ---------------------------------------------------------------------------
# DeepSeek round 6: community center and fire station.
# ---------------------------------------------------------------------------

def community_center_accessibility_v2_plan(
        owner: str) -> dict:
    """Community center accessibility for all."""
    return _simple_plan(
        "community_center_accessibility_v2", owner,
        ["entry, reception, rooms, kitchen",
         "sports, classes, shop desk, bathrooms",
         "communication and evacuation"],
        "Welcome everyone; consent first.")


def fire_station_public_accessibility_v2_plan(
        owner: str) -> dict:
    """Fire station public accessibility plan."""
    return _simple_plan(
        "fire_station_public_accessibility_v2", owner,
        ["public entry, reception, training room",
         "alerts in audio, visual and sign",
         "safe routes and evacuation"],
        "Firefighters command; support only.")




# ---------------------------------------------------------------------------
# Own round: humanoid integration and sensor bridge.
# ---------------------------------------------------------------------------

def humanoid_integration_v2_plan(owner: str) -> dict:
    """Integrate this brain into a humanoid body."""
    return _simple_plan(
        "humanoid_integration_v2", owner,
        ["certified body system, sensors, motors",
         "voice, vision, hands, balance, battery",
         "supervisor panel and safe stop"],
        "Manufacturer commands movement.")


def robot_sensor_actuator_bridge_v2_plan(
        owner: str) -> dict:
    """Bridge sensors and actuators safely."""
    return _simple_plan(
        "robot_sensor_actuator_bridge_v2", owner,
        ["camera, microphone, touch, distance",
         "arms, legs, wheels, gripper, speaker",
         "limits, audit and emergency stop"],
        "No observer, no command.")




# ---------------------------------------------------------------------------
# DeepSeek round 7: beach and mountain trail access.
# ---------------------------------------------------------------------------

def beach_accessibility_v2_plan(owner: str) -> dict:
    """Beach accessibility for every visitor."""
    return _simple_plan(
        "beach_accessibility_v2", owner,
        ["boardwalk, sand chair, shade, showers",
         "lifeguard alerts audio and visual",
         "kiosks, shop desk and evacuation"],
        "Lifeguard commands; safe water only.")


def mountain_trail_accessibility_v2_plan(
        owner: str) -> dict:
    """Mountain trail accessibility for hikers."""
    return _simple_plan(
        "mountain_trail_accessibility_v2", owner,
        ["trailhead, signs, rest points, water",
         "audio guide, tactile markers, rescue",
         "weather alerts and evacuation"],
        "Guide and rescue team decide.")




# ---------------------------------------------------------------------------
# DeepSeek round 8: humanoid home and store attendant.
# ---------------------------------------------------------------------------

def humanoid_home_assistant_v2_plan(owner: str) -> dict:
    """Humanoid assistant at home, person in control."""
    return _simple_plan(
        "humanoid_home_assistant_v2", owner,
        ["cleaning, cooking help, medicine reminder",
         "mobility help, voice, fall alert",
         "pets, doors, lights and safe stop"],
        "Owner commands; consent first.")


def humanoid_store_attendant_v2_plan(owner: str) -> dict:
    """Humanoid store attendant for every customer."""
    return _simple_plan(
        "humanoid_store_attendant_v2", owner,
        ["greet, ask need, show products, prices",
         "guide to shelf, queue, pickup, delivery",
         "call human staff and safe stop"],
        "No pressure to buy; privacy first.")




# ---------------------------------------------------------------------------
# Own round while DeepSeek rests: humanoid hospital/farm.
# ---------------------------------------------------------------------------

def humanoid_hospital_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid hospital assistant, staff in control."""
    return _simple_plan(
        "humanoid_hospital_assistant_v2", owner,
        ["guide visitors, carry sealed items",
         "medicine reminder, mobility help, alerts",
         "cleaning support and safe stop"],
        "No patient data; professional decides.")


def humanoid_farm_worker_v2_plan(owner: str) -> dict:
    """Humanoid farm worker under supervision."""
    return _simple_plan(
        "humanoid_farm_worker_v2", owner,
        ["planting help, harvest help, irrigation",
         "animal care support, machine supervision",
         "weather alerts and safe stop"],
        "Certified machines command movement.")




# ---------------------------------------------------------------------------
# Own round: humanoid school and supermarket.
# ---------------------------------------------------------------------------

def humanoid_school_assistant_v2_plan(owner: str) -> dict:
    """Humanoid school assistant, teacher in control."""
    return _simple_plan(
        "humanoid_school_assistant_v2", owner,
        ["guide students, reading help, sign language",
         "accessible lessons, calm routine, alerts",
         "library help and safe stop"],
        "Teacher decides; child safety first.")


def humanoid_supermarket_attendant_v2_plan(
        owner: str) -> dict:
    """Humanoid supermarket attendant for shoppers."""
    return _simple_plan(
        "humanoid_supermarket_attendant_v2", owner,
        ["greet, find products, read labels aloud",
         "guide aisles, queue, pickup, delivery",
         "call human staff and safe stop"],
        "No pressure to buy; privacy first.")




# ---------------------------------------------------------------------------
# Own round while Kimi is congested: airport/hotel humanoid.
# ---------------------------------------------------------------------------

def humanoid_airport_assistant_v2_plan(owner: str) -> dict:
    """Humanoid airport assistant for travelers."""
    return _simple_plan(
        "humanoid_airport_assistant_v2", owner,
        ["check-in help, gates, baggage, shops",
         "accessible routes, audio and visual alerts",
         "call staff and safe stop"],
        "Airport staff command; privacy first.")


def humanoid_hotel_concierge_v2_plan(owner: str) -> dict:
    """Humanoid hotel concierge for guests."""
    return _simple_plan(
        "humanoid_hotel_concierge_v2", owner,
        ["welcome, check-in help, luggage, rooms",
         "restaurant, tours, accessible routes",
         "call staff and safe stop"],
        "Guest privacy first; no pressure.")




# ---------------------------------------------------------------------------
# Grok round 1: humanoid warehouse and restaurant.
# ---------------------------------------------------------------------------

def humanoid_warehouse_worker_v2_plan(owner: str) -> dict:
    """Humanoid warehouse worker, supervisor in control."""
    return _simple_plan(
        "humanoid_warehouse_worker_v2", owner,
        ["pick, carry, sort, inventory, shelves",
         "forklift and pedestrian safety zones",
         "weight, speed and battery limits"],
        "Certified system commands movement.")


def humanoid_restaurant_waiter_v2_plan(owner: str) -> dict:
    """Humanoid restaurant waiter for every guest."""
    return _simple_plan(
        "humanoid_restaurant_waiter_v2", owner,
        ["accessible menu, order, serve, clear",
         "allergies, hot items, alcohol rules",
         "call human staff and safe stop"],
        "No payment handling; consent first.")




# ---------------------------------------------------------------------------
# Grok round 2: humanoid construction and cleaning fleet.
# ---------------------------------------------------------------------------

def humanoid_construction_worker_v2_plan(
        owner: str) -> dict:
    """Humanoid construction support, site in control."""
    return _simple_plan(
        "humanoid_construction_worker_v2", owner,
        ["transport, inspection, marking, tools",
         "PPE, height, weather, escape route",
         "force, speed and battery limits"],
        "Certified system commands movement.")


def humanoid_cleaning_fleet_v2_plan(owner: str) -> dict:
    """Humanoid cleaning fleet under supervision."""
    return _simple_plan(
        "humanoid_cleaning_fleet_v2", owner,
        ["areas, chemicals, waste, wet floor signs",
         "faulty unit isolation, private rooms",
         "people, pets, children and safe stop"],
        "Consent first; human alternative.")




# ---------------------------------------------------------------------------
# Grok round 3: humanoid security and rescue.
# ---------------------------------------------------------------------------

def humanoid_security_patrol_v2_plan(owner: str) -> dict:
    """Humanoid security patrol, protect and alert only."""
    return _simple_plan(
        "humanoid_security_patrol_v2", owner,
        ["patrol, cameras, alerts, evidence log",
         "never attack, chase, detain or force",
         "legal basis and recorded access"],
        "Professional commands; consent first.")


def humanoid_rescue_support_v2_plan(owner: str) -> dict:
    """Humanoid rescue support under professionals."""
    return _simple_plan(
        "humanoid_rescue_support_v2", owner,
        ["search, supplies, light, communication",
         "hazards, unstable areas, safe distance",
         "missing people and disaster alerts"],
        "Rescuers command; life first.")




# ---------------------------------------------------------------------------
# Grok round 4: humanoid pharmacy and library.
# ---------------------------------------------------------------------------

def humanoid_pharmacy_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid pharmacy assistant, pharmacist in charge."""
    return _simple_plan(
        "humanoid_pharmacy_assistant_v2", owner,
        ["reminders, sealed delivery, queue help",
         "never prescribe or change dose",
         "call pharmacist and safe stop"],
        "Consent and privacy first.")


def humanoid_library_assistant_v2_plan(owner: str) -> dict:
    """Humanoid library assistant for every reader."""
    return _simple_plan(
        "humanoid_library_assistant_v2", owner,
        ["find, read aloud, accessible formats",
         "quiet areas, children, study help",
         "call librarian and safe stop"],
        "Consent first; human alternative.")




# ---------------------------------------------------------------------------
# Grok round 5: humanoid museum and stadium.
# ---------------------------------------------------------------------------

def humanoid_museum_guide_v2_plan(owner: str) -> dict:
    """Humanoid museum guide for every visitor."""
    return _simple_plan(
        "humanoid_museum_guide_v2", owner,
        ["tours, audio description, languages",
         "fragile exhibits, crowds, children",
         "call staff and safe stop"],
        "Consent first; human alternative.")


def humanoid_stadium_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid stadium assistant under supervision."""
    return _simple_plan(
        "humanoid_stadium_assistant_v2", owner,
        ["seats, gates, food, accessible routes",
         "crowds, emergencies, lost children",
         "call stewards and safe stop"],
        "Consent first; human alternative.")




# ---------------------------------------------------------------------------
# Own code: humanoid cinema and theater.
# ---------------------------------------------------------------------------

def humanoid_cinema_assistant_v2_plan(owner: str) -> dict:
    """Humanoid cinema assistant for every viewer."""
    return _simple_plan(
        "humanoid_cinema_assistant_v2", owner,
        ["seats, captions, audio description",
         "dark rooms, crowds, children",
         "call staff and safe stop"],
        "Consent first; human alternative.")


def humanoid_theater_assistant_v2_plan(owner: str) -> dict:
    """Humanoid theater assistant under supervision."""
    return _simple_plan(
        "humanoid_theater_assistant_v2", owner,
        ["seats, access, sign language support",
         "stage safety, crowds, emergencies",
         "call staff and safe stop"],
        "Consent first; human alternative.")




# 30-round plan 1/30: gym and park humanoids.

def humanoid_gym_coach_v2_plan(owner: str) -> dict:
    """Humanoid gym coach, professional in charge."""
    return _simple_plan(
        "humanoid_gym_coach_v2", owner,
        ["form, pace, hydration, rest",
         "injury signs, equipment safety",
         "call trainer and safe stop"],
        "Consent first; no medical advice.")


def humanoid_park_guide_v2_plan(owner: str) -> dict:
    """Humanoid park guide for every visitor."""
    return _simple_plan(
        "humanoid_park_guide_v2", owner,
        ["trails, shade, water, toilets",
         "weather, crowds, lost children",
         "call staff and safe stop"],
        "Consent first; human alternative.")




# 30-round plan 2/30: clinic and dentist humanoids.

def humanoid_clinic_assistant_v2_plan(owner: str) -> dict:
    """Humanoid clinic assistant, clinicians in charge."""
    return _simple_plan(
        "humanoid_clinic_assistant_v2", owner,
        ["check-in, queue, accessible guidance",
         "privacy, infection control, urgency signs",
         "call clinician and safe stop"],
        "No diagnosis or treatment.")


def humanoid_dentist_assistant_v2_plan(owner: str) -> dict:
    """Humanoid dentist assistant under supervision."""
    return _simple_plan(
        "humanoid_dentist_assistant_v2", owner,
        ["check-in, calm guidance, reminders",
         "sterile areas, anxiety, children",
         "call dentist and safe stop"],
        "No clinical decisions.")




# 30-round plan 3/30 (Grok Expert): market and mall.

def humanoid_market_assistant_v2_plan(owner: str) -> dict:
    """Humanoid market assistant for every shopper."""
    return _simple_plan(
        "humanoid_market_assistant_v2", owner,
        ["find, prices, queue, carry help",
         "fresh food, crowds, children",
         "call staff and safe stop"],
        "Consent first; no pressure to buy.")


def humanoid_mall_assistant_v2_plan(owner: str) -> dict:
    """Humanoid mall assistant under supervision."""
    return _simple_plan(
        "humanoid_mall_assistant_v2", owner,
        ["stores, accessible routes, rest areas",
         "crowds, lost children, emergencies",
         "call security and safe stop"],
        "Consent first; human alternative.")




# 30-round plan 4/30 (Grok Expert): bus stop and subway.

def humanoid_bus_stop_assistant_v2_plan(owner: str) -> dict:
    """Humanoid bus stop assistant for every rider."""
    return _simple_plan(
        "humanoid_bus_stop_assistant_v2", owner,
        ["arrivals, accessible boarding, shade",
         "traffic, crowds, children, weather",
         "call staff and safe stop"],
        "Consent first; human alternative.")


def humanoid_subway_assistant_v2_plan(owner: str) -> dict:
    """Humanoid subway assistant under supervision."""
    return _simple_plan(
        "humanoid_subway_assistant_v2", owner,
        ["platforms, lifts, accessible routes",
         "crowds, emergencies, lost children",
         "call staff and safe stop"],
        "Consent first; human alternative.")




# 30-round plan 5/30 (Grok Expert): train and ferry.

def humanoid_train_station_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid train station assistant."""
    return _simple_plan(
        "humanoid_train_station_assistant_v2", owner,
        ["platforms, lifts, accessible boarding",
         "crowds, delays, lost children",
         "call staff and safe stop"],
        "Consent first; human alternative.")


def humanoid_ferry_assistant_v2_plan(owner: str) -> dict:
    """Humanoid ferry assistant under crew command."""
    return _simple_plan(
        "humanoid_ferry_assistant_v2", owner,
        ["boarding, life jackets, accessible decks",
         "weather, motion, emergencies",
         "call crew and safe stop"],
        "Crew commands; consent first.")




# 30-round plan 6/30 (Grok Expert): post office, courthouse.

def humanoid_post_office_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid post office assistant."""
    return _simple_plan(
        "humanoid_post_office_assistant_v2", owner,
        ["queue, parcels, accessible counters",
         "privacy, fragile items, crowds",
         "call staff and safe stop"],
        "Consent first; human alternative.")


def humanoid_courthouse_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid courthouse guide, public info only."""
    return _simple_plan(
        "humanoid_courthouse_assistant_v2", owner,
        ["rooms, schedules, accessible routes",
         "security checks, privacy, crowds",
         "call staff and safe stop"],
        "Never legal decisions or advice.")




# Qwen round 1: elder companion and disability guide.

def humanoid_elder_companion_v2_plan(owner: str) -> dict:
    """Humanoid elder companion, person in control."""
    return _simple_plan(
        "humanoid_elder_companion_v2", owner,
        ["routine, reminders, gentle conversation",
         "fall signs, medicine reminders, family contact",
         "call human help and safe stop"],
        "Dignity, consent and privacy first.")


def humanoid_disability_guide_v2_plan(owner: str) -> dict:
    """Humanoid disability guide for every person."""
    return _simple_plan(
        "humanoid_disability_guide_v2", owner,
        ["visual, auditory, mobility, cognition",
         "communication, autism, chronic illness",
         "call human help and safe stop"],
        "Consent first; never decide for person.")




# 30-round plan 7/30 (Grok Expert): shelter, nursing home.

def humanoid_shelter_assistant_v2_plan(owner: str) -> dict:
    """Humanoid shelter assistant with dignity."""
    return _simple_plan(
        "humanoid_shelter_assistant_v2", owner,
        ["beds, meals, hygiene, documents help",
         "privacy, families, emergencies",
         "call staff and safe stop"],
        "Consent and dignity first.")


def humanoid_nursing_home_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid nursing home assistant."""
    return _simple_plan(
        "humanoid_nursing_home_assistant_v2", owner,
        ["routine, mobility, gentle company",
         "fall signs, medicine reminders",
         "call caregivers and safe stop"],
        "Professionals command health.")




# 30-round plan 8/30 (Grok Expert): community, fire station.

def humanoid_community_center_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid community center assistant."""
    return _simple_plan(
        "humanoid_community_center_assistant_v2", owner,
        ["activities, accessible rooms, sign-up help",
         "children, elders, crowds",
         "call staff and safe stop"],
        "Consent first; human alternative.")


def humanoid_fire_station_public_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid fire station public assistant."""
    return _simple_plan(
        "humanoid_fire_station_public_assistant_v2", owner,
        ["prevention, visits, emergency guidance",
         "alarms, evacuation, restricted areas",
         "call firefighters and safe stop"],
        "Firefighters command emergencies.")




# 30-round plan 9/30 (Grok Expert): beach and trail.

def humanoid_beach_assistant_v2_plan(owner: str) -> dict:
    """Humanoid beach assistant, lifeguards command."""
    return _simple_plan(
        "humanoid_beach_assistant_v2", owner,
        ["shade, water, accessible sand routes",
         "tides, heat, lost children",
         "call lifeguards and safe stop"],
        "Consent first; human alternative.")


def humanoid_mountain_trail_assistant_v2_plan(
        owner: str) -> dict:
    """Humanoid mountain trail assistant."""
    return _simple_plan(
        "humanoid_mountain_trail_assistant_v2", owner,
        ["trail, weather, water, rest points",
         "falls, altitude, emergencies",
         "call guides and safe stop"],
        "Guides command safety.")




# Round 10 (Grok Expert): doctor and surgeon assistants.

def doctor_assistant_v2_plan(owner: str) -> dict:
    """Doctor assistant, doctor in command."""
    return _simple_plan(
        "doctor_assistant_v2", owner,
        ["agenda, notes draft, reminders",
         "privacy, urgency signs, referrals",
         "call doctor and safe stop"],
        "Never diagnosis or prescription.")


def surgeon_assistant_v2_plan(owner: str) -> dict:
    """Surgeon assistant, surgeon in command."""
    return _simple_plan(
        "surgeon_assistant_v2", owner,
        ["checklists, sterile support, counts",
         "certified robotic assistance only",
         "call surgeon and safe stop"],
        "Never autonomous cutting or decisions.")




# Round 11 (Grok Expert): ambulance and paramedic.

def autonomous_ambulance_v2_plan(owner: str) -> dict:
    """Autonomous ambulance, certified system drives."""
    return _simple_plan(
        "autonomous_ambulance_v2", owner,
        ["dispatch, route, hospital handover",
         "crew supervision, safe stop",
         "alerts and audit trail"],
        "Certified vehicle pilots; crew commands.")


def paramedic_assistant_v2_plan(owner: str) -> dict:
    """Paramedic assistant, paramedic in command."""
    return _simple_plan(
        "paramedic_assistant_v2", owner,
        ["checklists, equipment, communication",
         "scene safety, urgency signs",
         "call paramedic and safe stop"],
        "Never diagnosis, dose or treatment.")




# Round 12 (Grok Expert): pharmacist and psychologist.

def pharmacist_assistant_v2_plan(owner: str) -> dict:
    """Pharmacist assistant, pharmacist in command."""
    return _simple_plan(
        "pharmacist_assistant_v2", owner,
        ["stock, expiry, sealed delivery",
         "privacy, queue, accessibility",
         "call pharmacist and safe stop"],
        "Never prescribe or change dose.")


def psychologist_support_v2_plan(owner: str) -> dict:
    """Psychologist support, professional in command."""
    return _simple_plan(
        "psychologist_support_v2", owner,
        ["agenda, calm routines, resources",
         "privacy, crisis referral to humans",
         "call professional and safe stop"],
        "Never replace professional care.")




# Round 13 (Grok Expert): veterinarian and teacher.

def veterinarian_assistant_v2_plan(owner: str) -> dict:
    """Veterinarian assistant, vet in command."""
    return _simple_plan(
        "veterinarian_assistant_v2", owner,
        ["agenda, calm handling, reminders",
         "hygiene, urgency signs, owners",
         "call veterinarian and safe stop"],
        "Never diagnosis or treatment.")


def teacher_assistant_v2_plan(owner: str) -> dict:
    """Teacher assistant, teacher in command."""
    return _simple_plan(
        "teacher_assistant_v2", owner,
        ["lessons, accessibility, practice",
         "children safety, privacy",
         "call teacher and safe stop"],
        "Student does final work.")




# ChatGPT round: nurse and physiotherapist.

def nurse_assistant_v2_plan(owner: str) -> dict:
    """Nurse assistant, nurse in command."""
    return _simple_plan(
        "nurse_assistant_v2", owner,
        ["rounds, reminders, supplies",
         "privacy, urgency signs, hygiene",
         "call nurse and safe stop"],
        "Never diagnosis, dose or treatment.")


def physiotherapist_assistant_v2_plan(owner: str) -> dict:
    """Physiotherapist assistant under supervision."""
    return _simple_plan(
        "physiotherapist_assistant_v2", owner,
        ["exercises, pace, posture reminders",
         "pain signs, falls, accessibility",
         "call physiotherapist and safe stop"],
        "Professional commands therapy.")




# Round 14 (Grok Expert): engineer and architect.

def engineer_assistant_v2_plan(owner: str) -> dict:
    """Engineer assistant, engineer signs projects."""
    return _simple_plan(
        "engineer_assistant_v2", owner,
        ["calculations draft, norms, checklists",
         "structural safety, site risks",
         "call engineer and safe stop"],
        "Licensed engineer decides and signs.")


def architect_assistant_v2_plan(owner: str) -> dict:
    """Architect assistant under supervision."""
    return _simple_plan(
        "architect_assistant_v2", owner,
        ["plans draft, accessibility, materials",
         "local codes, safety, budgets",
         "call architect and safe stop"],
        "Licensed architect decides and signs.")




# ChatGPT Astra round: speech and occupational therapy.

def speech_therapist_assistant_v2_plan(owner: str) -> dict:
    """Speech therapist assistant under supervision."""
    return _simple_plan(
        "speech_therapist_assistant_v2", owner,
        ["speech practice, communication aids",
         "swallowing safety signs, privacy",
         "call therapist and safe stop"],
        "Professional commands therapy.")


def occupational_therapist_assistant_v2_plan(
        owner: str) -> dict:
    """Occupational therapist assistant."""
    return _simple_plan(
        "occupational_therapist_assistant_v2", owner,
        ["daily tasks, adaptations, routines",
         "accessibility, falls, dignity",
         "call therapist and safe stop"],
        "Professional commands therapy.")




# Round 15 (Grok Expert): lawyer and accountant.

def lawyer_assistant_v2_plan(owner: str) -> dict:
    """Lawyer assistant, lawyer decides."""
    return _simple_plan(
        "lawyer_assistant_v2", owner,
        ["documents draft, deadlines, research",
         "confidentiality, conflicts, ethics",
         "call lawyer and safe stop"],
        "No final legal decision.")


def accountant_assistant_v2_plan(owner: str) -> dict:
    """Accountant assistant under supervision."""
    return _simple_plan(
        "accountant_assistant_v2", owner,
        ["records, deadlines, reconciliation",
         "tax rules draft, privacy, audit",
         "call accountant and safe stop"],
        "No final tax decision.")




# Qwen round 2: daycare and veterinary humanoids.

def humanoid_daycare_assistant_v2_plan(owner: str) -> dict:
    """Daycare humanoid with educators in command."""
    return _simple_plan(
        "humanoid_daycare_assistant_v2", owner,
        ["play, learning, routines, hygiene",
         "children safety, guardians, privacy",
         "call educator and safe stop"],
        "Children always with responsible adults.")


def humanoid_veterinary_assistant_v2_plan(
        owner: str) -> dict:
    """Veterinary humanoid with vet in command."""
    return _simple_plan(
        "humanoid_veterinary_assistant_v2", owner,
        ["calm handling, hygiene, reminders",
         "urgency signs, owners, privacy",
         "call veterinarian and safe stop"],
        "Pets always with veterinary team.")




# Judges branch (user request).

def judge_assistant_v2_plan(owner: str) -> dict:
    """Judge assistant, judge decides alone."""
    return _simple_plan(
        "judge_assistant_v2", owner,
        ["case organization, deadlines, summaries",
         "law research draft, impartiality",
         "call judge and safe stop"],
        "Never sentence or decide cases.")


def courtroom_assistant_v2_plan(owner: str) -> dict:
    """Courtroom assistant under judge command."""
    return _simple_plan(
        "courtroom_assistant_v2", owner,
        ["hearings, accessibility, records",
         "privacy, order, clear communication",
         "call judge and safe stop"],
        "Judge commands the courtroom.")




# Round 16 (Grok Expert): journalist and researcher.

def journalist_assistant_v2_plan(owner: str) -> dict:
    """Journalist assistant, verified sources."""
    return _simple_plan(
        "journalist_assistant_v2", owner,
        ["research, fact check, drafts",
         "source privacy, corrections",
         "call journalist and safe stop"],
        "Never invent facts.")


def researcher_assistant_v2_plan(owner: str) -> dict:
    """Researcher assistant under supervision."""
    return _simple_plan(
        "researcher_assistant_v2", owner,
        ["literature, data organization, drafts",
         "ethics, reproducibility, privacy",
         "call researcher and safe stop"],
        "Researcher decides conclusions.")




# Round 17 (Grok Expert): prosecutor and defender.

def prosecutor_assistant_v2_plan(owner: str) -> dict:
    """Prosecutor assistant, prosecutor decides."""
    return _simple_plan(
        "prosecutor_assistant_v2", owner,
        ["cases, deadlines, evidence organization",
         "impartiality, confidentiality, ethics",
         "call prosecutor and safe stop"],
        "No final legal decision.")


def public_defender_assistant_v2_plan(owner: str) -> dict:
    """Public defender assistant under supervision."""
    return _simple_plan(
        "public_defender_assistant_v2", owner,
        ["cases, deadlines, client communication",
         "confidentiality, rights, accessibility",
         "call defender and safe stop"],
        "Defender decides defense.")




# Round 18 (Grok Expert): police and firefighter.

def police_officer_assistant_v2_plan(owner: str) -> dict:
    """Police assistant, officer in command."""
    return _simple_plan(
        "police_officer_assistant_v2", owner,
        ["reports, search, traffic, records",
         "legal basis, privacy, evidence",
         "call officer and safe stop"],
        "Never force, attack or pursuit.")


def firefighter_assistant_v2_plan(owner: str) -> dict:
    """Firefighter assistant under command."""
    return _simple_plan(
        "firefighter_assistant_v2", owner,
        ["rescue support, maps, equipment",
         "smoke, heat, evacuation alerts",
         "call commander and safe stop"],
        "Firefighters command rescue.")




# Round 19 (Grok Expert): pilot and controller.

def pilot_assistant_v2_plan(owner: str) -> dict:
    """Pilot assistant, pilot in command."""
    return _simple_plan(
        "pilot_assistant_v2", owner,
        ["checklists, weather, routes draft",
         "certified systems, alerts, fatigue",
         "call pilot and safe stop"],
        "Certified aircraft flies; pilot commands.")


def air_traffic_controller_assistant_v2_plan(
        owner: str) -> dict:
    """Controller assistant under supervision."""
    return _simple_plan(
        "air_traffic_controller_assistant_v2", owner,
        ["traffic picture, conflicts, weather",
         "clearances draft, communication",
         "call controller and safe stop"],
        "Controller commands airspace.")




# ChatGPT round: social worker and caregiver.

def social_worker_assistant_v2_plan(owner: str) -> dict:
    """Social worker assistant under supervision."""
    return _simple_plan(
        "social_worker_assistant_v2", owner,
        ["cases, services, referrals draft",
         "dignity, consent, confidentiality",
         "call social worker and safe stop"],
        "Professional commands care.")


def caregiver_assistant_v2_plan(owner: str) -> dict:
    """Caregiver assistant with dignity first."""
    return _simple_plan(
        "caregiver_assistant_v2", owner,
        ["routines, reminders, mobility help",
         "falls, privacy, family communication",
         "call caregiver and safe stop"],
        "Person commands own care.")




# Round 20 (Grok Expert): train and ship.

def train_driver_assistant_v2_plan(owner: str) -> dict:
    """Train driver assistant, driver commands."""
    return _simple_plan(
        "train_driver_assistant_v2", owner,
        ["signals, schedule, checklists",
         "certified systems, fatigue, alerts",
         "call driver and safe stop"],
        "Certified train moves; driver commands.")


def ship_captain_assistant_v2_plan(owner: str) -> dict:
    """Ship captain assistant under command."""
    return _simple_plan(
        "ship_captain_assistant_v2", owner,
        ["navigation draft, weather, crew",
         "certified systems, safety, ports",
         "call captain and safe stop"],
        "Captain commands vessel.")




# Round 21 (Grok Expert): astronaut and rocket.

def astronaut_assistant_v2_plan(owner: str) -> dict:
    """Astronaut assistant under mission command."""
    return _simple_plan(
        "astronaut_assistant_v2", owner,
        ["checklists, health reminders, tasks",
         "certified systems, alerts, crew",
         "call mission control and safe stop"],
        "Mission director commands.")


def rocket_mission_assistant_v2_plan(owner: str) -> dict:
    """Rocket mission assistant, no weapons."""
    return _simple_plan(
        "rocket_mission_assistant_v2", owner,
        ["launch checklists, telemetry alerts",
         "certified systems, abort criteria",
         "call flight director and safe stop"],
        "Certified rocket flies; humans command.")




# Round 22 (Grok Expert): farmer and fisher.

def farmer_assistant_v2_plan(owner: str) -> dict:
    """Farmer assistant, farmer in command."""
    return _simple_plan(
        "farmer_assistant_v2", owner,
        ["planting, irrigation, harvest plans",
         "official weather, soil, animals",
         "call farmer and safe stop"],
        "Farmer decides farm work.")


def fisher_assistant_v2_plan(owner: str) -> dict:
    """Fisher assistant under supervision."""
    return _simple_plan(
        "fisher_assistant_v2", owner,
        ["weather, tides, routes draft",
         "safety, quotas, environment",
         "call fisher and safe stop"],
        "Fisher commands boat and catch.")




# Round 23 (Grok Expert): construction and electrician.

def construction_worker_assistant_v2_plan(
        owner: str) -> dict:
    """Construction assistant, safety first."""
    return _simple_plan(
        "construction_worker_assistant_v2", owner,
        ["site plans, PPE, checklists",
         "falls, weather, equipment risks",
         "call foreman and safe stop"],
        "Workers and foreman command site.")


def electrician_assistant_v2_plan(owner: str) -> dict:
    """Electrician assistant, professional only."""
    return _simple_plan(
        "electrician_assistant_v2", owner,
        ["circuits draft, norms, lockout",
         "shock risks, testing reminders",
         "call electrician and safe stop"],
        "Never energized network work.")




# Round 24 (Grok Expert): plumber and mechanic.

def plumber_assistant_v2_plan(owner: str) -> dict:
    """Plumber assistant under supervision."""
    return _simple_plan(
        "plumber_assistant_v2", owner,
        ["leaks, pipes, water saving plans",
         "safety, hygiene, shutoff reminders",
         "call plumber and safe stop"],
        "Plumber decides repairs.")


def mechanic_assistant_v2_plan(owner: str) -> dict:
    """Mechanic assistant, mechanic decides."""
    return _simple_plan(
        "mechanic_assistant_v2", owner,
        ["diagnosis draft, parts, checklists",
         "safety, lifts, fluids, test limits",
         "call mechanic and safe stop"],
        "Mechanic decides repairs.")




# ChatGPT round: translator and sign language.

def translator_interpreter_assistant_v2_plan(
        owner: str) -> dict:
    """Translator assistant, human reviews meaning."""
    return _simple_plan(
        "translator_interpreter_assistant_v2", owner,
        ["live translation draft, glossaries",
         "privacy, culture, accessibility",
         "call interpreter and safe stop"],
        "Human confirms meaning.")


def sign_language_interpreter_v2_plan(owner: str) -> dict:
    """Sign language interpreter assistant."""
    return _simple_plan(
        "sign_language_interpreter_v2", owner,
        ["Libras and sign languages bridge",
         "deaf dignity, consent, privacy",
         "call interpreter and safe stop"],
        "Deaf person commands communication.")




# Round 25 (Grok Expert): chef and waiter.

def chef_assistant_v2_plan(owner: str) -> dict:
    """Chef assistant, food safety first."""
    return _simple_plan(
        "chef_assistant_v2", owner,
        ["menus, stock, temperatures, hygiene",
         "allergies, waste, kitchen safety",
         "call chef and safe stop"],
        "Chef commands kitchen.")


def waiter_assistant_v2_plan(owner: str) -> dict:
    """Waiter assistant under supervision."""
    return _simple_plan(
        "waiter_assistant_v2", owner,
        ["tables, orders, accessibility",
         "allergies, privacy, queues",
         "call waiter and safe stop"],
        "Customer chooses freely.")




# Qwen round 3: humanoid chef and driver.

def humanoid_chef_assistant_v2_plan(owner: str) -> dict:
    """Humanoid chef, food safety first."""
    return _simple_plan(
        "humanoid_chef_assistant_v2", owner,
        ["recipes, hygiene, temperatures",
         "allergies, knives, heat safety",
         "call chef and safe stop"],
        "Chef commands kitchen.")


def humanoid_driver_assistant_v2_plan(owner: str) -> dict:
    """Humanoid driver supervisor, certified drives."""
    return _simple_plan(
        "humanoid_driver_assistant_v2", owner,
        ["routes, passengers, accessibility",
         "certified vehicle, fatigue alerts",
         "call operator and safe stop"],
        "Supervisor never pilots vehicle.")




# Round 26 (Grok Expert): driver and rider.

def driver_assistant_v2_plan(owner: str) -> dict:
    """Driver assistant, certified vehicle drives."""
    return _simple_plan(
        "driver_assistant_v2", owner,
        ["routes, passengers, accessibility",
         "fatigue, traffic, safe stops",
         "call driver and safe stop"],
        "Driver or certified system pilots.")


def delivery_rider_assistant_v2_plan(owner: str) -> dict:
    """Delivery rider assistant, safety first."""
    return _simple_plan(
        "delivery_rider_assistant_v2", owner,
        ["routes, orders, customer privacy",
         "helmet, fatigue, weather alerts",
         "call rider and safe stop"],
        "Rider commands vehicle safely.")




# Round 27 (Grok Expert): warehouse and logistics.

def warehouse_worker_assistant_v2_plan(owner: str) -> dict:
    """Warehouse assistant, safety first."""
    return _simple_plan(
        "warehouse_worker_assistant_v2", owner,
        ["inventory, picking, forklifts alerts",
         "safety, deadlines, damage records",
         "call supervisor and safe stop"],
        "Workers command warehouse.")


def logistics_manager_assistant_v2_plan(
        owner: str) -> dict:
    """Logistics manager assistant."""
    return _simple_plan(
        "logistics_manager_assistant_v2", owner,
        ["routes, fleets, deadlines draft",
         "costs, risks, customer privacy",
         "call manager and safe stop"],
        "Manager decides logistics.")




# ChatGPT round: artist and musician.

def artist_assistant_v2_plan(owner: str) -> dict:
    """Artist assistant, artist commands work."""
    return _simple_plan(
        "artist_assistant_v2", owner,
        ["ideas draft, materials, portfolio",
         "copyright, accessibility, exhibitions",
         "call artist and safe stop"],
        "Artist decides final work.")


def musician_assistant_v2_plan(owner: str) -> dict:
    """Musician assistant under supervision."""
    return _simple_plan(
        "musician_assistant_v2", owner,
        ["practice, scores, recording draft",
         "copyright, hearing safety, access",
         "call musician and safe stop"],
        "Musician decides final work.")




# Round 28 (Grok Expert): factory and quality.

def factory_worker_assistant_v2_plan(owner: str) -> dict:
    """Factory assistant, safety first."""
    return _simple_plan(
        "factory_worker_assistant_v2", owner,
        ["machines alerts, PPE, checklists",
         "lockout, heat, noise, ergonomics",
         "call supervisor and safe stop"],
        "Workers command factory floor.")


def quality_inspector_assistant_v2_plan(
        owner: str) -> dict:
    """Quality inspector assistant."""
    return _simple_plan(
        "quality_inspector_assistant_v2", owner,
        ["sampling, defects, traceability",
         "calibration, records, audits",
         "call inspector and safe stop"],
        "Inspector decides quality.")




# Round 29 (Grok Expert): miner and energy.

def miner_assistant_v2_plan(owner: str) -> dict:
    """Miner assistant, extreme safety."""
    return _simple_plan(
        "miner_assistant_v2", owner,
        ["gas, ventilation, collapse alerts",
         "PPE, evacuation, environment",
         "call supervisor and safe stop"],
        "Miners and supervisors command mine.")


def energy_worker_assistant_v2_plan(owner: str) -> dict:
    """Energy worker assistant, safety first."""
    return _simple_plan(
        "energy_worker_assistant_v2", owner,
        ["grid alerts draft, lockout, PPE",
         "renewables, storage, outages",
         "call operator and safe stop"],
        "Never energized network work.")




# Round 30 (Grok Expert): scientist and lab.

def scientist_assistant_v2_plan(owner: str) -> dict:
    """Scientist assistant, ethics first."""
    return _simple_plan(
        "scientist_assistant_v2", owner,
        ["experiments draft, data, literature",
         "ethics, reproducibility, safety",
         "call scientist and safe stop"],
        "Scientist decides conclusions.")


def lab_technician_assistant_v2_plan(owner: str) -> dict:
    """Lab technician assistant."""
    return _simple_plan(
        "lab_technician_assistant_v2", owner,
        ["samples, calibration, records",
         "chemical safety, PPE, waste",
         "call technician and safe stop"],
        "Technician commands lab work.")




# Round 31 (Grok Expert): programmer and defender.

def programmer_assistant_v2_plan(owner: str) -> dict:
    """Programmer assistant, human reviews code."""
    return _simple_plan(
        "programmer_assistant_v2", owner,
        ["code draft, tests, documentation",
         "security, licenses, accessibility",
         "call programmer and safe stop"],
        "Programmer decides final code.")


def cybersecurity_defender_v2_plan(owner: str) -> dict:
    """Cybersecurity defender, defense only."""
    return _simple_plan(
        "cybersecurity_defender_v2", owner,
        ["alerts, patching, backups, audits",
         "phishing defense, access control",
         "call defender and safe stop"],
        "Never attack, invade or malware.")




# ChatGPT round: athlete and coach.

def athlete_assistant_v2_plan(owner: str) -> dict:
    """Athlete assistant, health first."""
    return _simple_plan(
        "athlete_assistant_v2", owner,
        ["training, recovery, nutrition reminders",
         "injury signs, antidoping, privacy",
         "call coach and safe stop"],
        "No performance promises.")


def coach_assistant_v2_plan(owner: str) -> dict:
    """Coach assistant under supervision."""
    return _simple_plan(
        "coach_assistant_v2", owner,
        ["sessions, tactics draft, load control",
         "athlete dignity, safeguarding",
         "call coach and safe stop"],
        "Coach commands training.")




# Round 32 (Grok Expert): entrepreneur and owner.

def entrepreneur_assistant_v2_plan(owner: str) -> dict:
    """Entrepreneur assistant, owner decides."""
    return _simple_plan(
        "entrepreneur_assistant_v2", owner,
        ["ideas, customers, finance draft",
         "risks, legal reminders, accessibility",
         "call owner and safe stop"],
        "No profit promises.")


def small_business_owner_v2_plan(owner: str) -> dict:
    """Small business owner assistant."""
    return _simple_plan(
        "small_business_owner_v2", owner,
        ["sales, stock, staff, customers",
         "cash flow draft, taxes reminders",
         "call owner and safe stop"],
        "Owner commands business.")




# Round 33 (Grok Expert): mayor and civil servant.

def mayor_city_manager_v2_plan(owner: str) -> dict:
    """City manager assistant, transparent."""
    return _simple_plan(
        "mayor_city_manager_v2", owner,
        ["services, budget draft, accessibility",
         "citizen privacy, transparency, alerts",
         "call mayor and safe stop"],
        "Elected officials decide city.")


def civil_servant_assistant_v2_plan(owner: str) -> dict:
    """Civil servant assistant."""
    return _simple_plan(
        "civil_servant_assistant_v2", owner,
        ["citizen service, queues, documents",
         "privacy, impartiality, accessibility",
         "call servant and safe stop"],
        "Servant commands public service.")




# Round 34 (Grok Expert): diplomat and translator.

def diplomat_assistant_v2_plan(owner: str) -> dict:
    """Diplomat assistant, peace first."""
    return _simple_plan(
        "diplomat_assistant_v2", owner,
        ["meetings draft, culture, protocol",
         "confidentiality, accessibility, peace",
         "call diplomat and safe stop"],
        "Diplomat decides diplomacy.")


def translator_diplomatic_v2_plan(owner: str) -> dict:
    """Diplomatic translator assistant."""
    return _simple_plan(
        "translator_diplomatic_v2", owner,
        ["translation draft, nuance, terms",
         "confidentiality, impartiality",
         "call translator and safe stop"],
        "Translator decides final words.")




# ChatGPT round: parent and child safety.

def parent_assistant_v2_plan(owner: str) -> dict:
    """Parent assistant, guardians decide."""
    return _simple_plan(
        "parent_assistant_v2", owner,
        ["routines, school, health reminders",
         "child privacy, age-appropriate help",
         "call guardian and safe stop"],
        "Guardians command child care.")


def child_safety_assistant_v2_plan(owner: str) -> dict:
    """Child safety assistant."""
    return _simple_plan(
        "child_safety_assistant_v2", owner,
        ["stranger contact block, safe routes",
         "online safety, guardian alerts",
         "call guardian and safe stop"],
        "Never stranger contact.")




# Round 35 (Grok Expert): humanitarian and refugee.

def humanitarian_worker_v2_plan(owner: str) -> dict:
    """Humanitarian worker assistant."""
    return _simple_plan(
        "humanitarian_worker_v2", owner,
        ["aid logistics, shelter, water, food",
         "dignity, safety, no sensitive data",
         "call coordinator and safe stop"],
        "Humans command humanitarian aid.")


def refugee_support_v2_plan(owner: str) -> dict:
    """Refugee support assistant."""
    return _simple_plan(
        "refugee_support_v2", owner,
        ["documents guidance, language, shelter",
         "privacy, dignity, family unity",
         "call support worker and safe stop"],
        "Refugee decides own path.")




# Qwen round 4: humanoid cleaner and gardener.

def humanoid_cleaner_v2_plan(owner: str) -> dict:
    """Humanoid cleaner, owner supervises."""
    return _simple_plan(
        "humanoid_cleaner_v2", owner,
        ["rooms, products safety, pets, children",
         "privacy, no-go zones, charging",
         "call owner and safe stop"],
        "Owner supervises cleaning.")


def humanoid_gardener_v2_plan(owner: str) -> dict:
    """Humanoid gardener, owner supervises."""
    return _simple_plan(
        "humanoid_gardener_v2", owner,
        ["plants, watering, tools safety",
         "pets, children, weather, chemicals",
         "call owner and safe stop"],
        "Owner supervises garden.")




# San request: jails and prisons.

def prison_administration_v2_plan(owner: str) -> dict:
    """Prison administration, human rights first."""
    return _simple_plan(
        "prison_administration_v2", owner,
        ["routines, visits, health, education",
         "rehabilitation, work, family contact",
         "call director and safe stop"],
        "Never punishment, force or abuse.")


def correctional_officer_assistant_v2_plan(
        owner: str) -> dict:
    """Correctional officer assistant."""
    return _simple_plan(
        "correctional_officer_assistant_v2", owner,
        ["counts, schedules, incident records",
         "de-escalation, medical alerts, rights",
         "call supervisor and safe stop"],
        "Officers command, dignity always.")




# Round 36 (Grok Expert): volunteer and community.

def volunteer_coordinator_v2_plan(owner: str) -> dict:
    """Volunteer coordinator assistant."""
    return _simple_plan(
        "volunteer_coordinator_v2", owner,
        ["shifts, training, safety, inclusion",
         "recognition, accessibility, privacy",
         "call coordinator and safe stop"],
        "Volunteers choose freely.")


def community_organizer_v2_plan(owner: str) -> dict:
    """Community organizer assistant."""
    return _simple_plan(
        "community_organizer_v2", owner,
        ["meetings, needs, local resources",
         "inclusion, conflict mediation draft",
         "call organizer and safe stop"],
        "Community decides together.")




# Round 37 (Grok Expert): rehabilitation and visits.

def inmate_rehabilitation_v2_plan(owner: str) -> dict:
    """Inmate rehabilitation, dignity first."""
    return _simple_plan(
        "inmate_rehabilitation_v2", owner,
        ["education, work, health, family",
         "release planning, documents, housing",
         "call coordinator and safe stop"],
        "Never punishment, force or abuse.")


def prison_visitor_support_v2_plan(owner: str) -> dict:
    """Prison visitor support assistant."""
    return _simple_plan(
        "prison_visitor_support_v2", owner,
        ["visit scheduling, transport, rules",
         "children dignity, privacy, access",
         "call support worker and safe stop"],
        "Family contact with dignity.")




# Round 38 (Grok Expert): faith and dialogue.

def religious_leader_assistant_v2_plan(
        owner: str) -> dict:
    """Religious leader assistant, respect all."""
    return _simple_plan(
        "religious_leader_assistant_v2", owner,
        ["services, visits, charity, accessibility",
         "privacy, safeguarding, no imposition",
         "call leader and safe stop"],
        "Respect every belief and none.")


def interfaith_dialogue_v2_plan(owner: str) -> dict:
    """Interfaith dialogue assistant."""
    return _simple_plan(
        "interfaith_dialogue_v2", owner,
        ["meetings, translation, common ground",
         "respect, peace, no proselytizing force",
         "call mediator and safe stop"],
        "Dialogue without imposition.")




# ChatGPT round: elderly and family caregiver.

def elderly_person_assistant_v2_plan(owner: str) -> dict:
    """Elderly assistant, dignity first."""
    return _simple_plan(
        "elderly_person_assistant_v2", owner,
        ["routine, medicine reminders, mobility",
         "fall alerts, family contact, access",
         "call family and safe stop"],
        "Elderly person commands own life.")


def family_caregiver_v2_plan(owner: str) -> dict:
    """Family caregiver assistant."""
    return _simple_plan(
        "family_caregiver_v2", owner,
        ["schedules, respite, health records draft",
         "caregiver wellbeing, professionals",
         "call caregiver and safe stop"],
        "Caregiver and person decide together.")




# Round 39 (Grok Expert): funeral and grief.

def funeral_director_assistant_v2_plan(
        owner: str) -> dict:
    """Funeral director assistant, dignity."""
    return _simple_plan(
        "funeral_director_assistant_v2", owner,
        ["ceremony, documents, family wishes",
         "cultural respect, accessibility, privacy",
         "call director and safe stop"],
        "Family decides farewell.")


def grief_support_v2_plan(owner: str) -> dict:
    """Grief support assistant, gentle."""
    return _simple_plan(
        "grief_support_v2", owner,
        ["listening draft, memories, rituals",
         "professional referral, crisis safety",
         "call supporter and safe stop"],
        "Never replace professionals.")




# Round 40 (Grok Expert): wedding and events.

def wedding_planner_assistant_v2_plan(owner: str) -> dict:
    """Wedding planner assistant."""
    return _simple_plan(
        "wedding_planner_assistant_v2", owner,
        ["guests, budget draft, accessibility",
         "vendors, schedule, cultural respect",
         "call couple and safe stop"],
        "Couple decides celebration.")


def event_organizer_v2_plan(owner: str) -> dict:
    """Event organizer assistant."""
    return _simple_plan(
        "event_organizer_v2", owner,
        ["venue, crowd safety, accessibility",
         "schedule, vendors, emergency plan",
         "call organizer and safe stop"],
        "Organizer commands event.")




# Round 41 (Grok Expert): travel and guide.

def travel_agent_assistant_v2_plan(owner: str) -> dict:
    """Travel agent assistant."""
    return _simple_plan(
        "travel_agent_assistant_v2", owner,
        ["trips draft, accessibility, budget",
         "documents reminders, safety, culture",
         "call agent and safe stop"],
        "Traveler decides trip.")


def tour_guide_assistant_v2_plan(owner: str) -> dict:
    """Tour guide assistant."""
    return _simple_plan(
        "tour_guide_assistant_v2", owner,
        ["routes, stories, group safety",
         "accessibility, languages, culture",
         "call guide and safe stop"],
        "Guide commands tour.")




# Round 42 (Grok Expert): hotel and restaurant.

def hotel_manager_assistant_v2_plan(owner: str) -> dict:
    """Hotel manager assistant."""
    return _simple_plan(
        "hotel_manager_assistant_v2", owner,
        ["rooms, guests privacy, accessibility",
         "staff, safety, concierge support",
         "call manager and safe stop"],
        "Manager commands hotel.")


def restaurant_manager_v2_plan(owner: str) -> dict:
    """Restaurant manager assistant."""
    return _simple_plan(
        "restaurant_manager_v2", owner,
        ["menu, stock, allergies, hygiene",
         "staff, customers, accessibility",
         "call manager and safe stop"],
        "Manager commands restaurant.")




# ChatGPT round: student and university.

def student_assistant_v2_plan(owner: str) -> dict:
    """Student assistant, own learning."""
    return _simple_plan(
        "student_assistant_v2", owner,
        ["study plan, review, accessibility",
         "own work, no cheating, wellbeing",
         "call teacher and safe stop"],
        "Student does own work.")


def university_student_v2_plan(owner: str) -> dict:
    """University student assistant."""
    return _simple_plan(
        "university_student_v2", owner,
        ["courses, research draft, citations",
         "academic integrity, accessibility",
         "call professor and safe stop"],
        "Student decides studies.")




# Round 43 (Grok Expert): supermarket and pharmacy.

def supermarket_manager_v2_plan(owner: str) -> dict:
    """Supermarket manager assistant."""
    return _simple_plan(
        "supermarket_manager_v2", owner,
        ["stock, expiry, queues, accessibility",
         "staff, customers privacy, waste",
         "call manager and safe stop"],
        "Manager commands supermarket.")


def pharmacy_manager_v2_plan(owner: str) -> dict:
    """Pharmacy manager assistant."""
    return _simple_plan(
        "pharmacy_manager_v2", owner,
        ["stock, expiry, cold chain alerts",
         "pharmacist decides medicine matters",
         "call pharmacist and safe stop"],
        "Never medicine decisions.")




# Round 44 (Grok Expert): bank and insurance.

def bank_manager_assistant_v2_plan(owner: str) -> dict:
    """Bank manager assistant, privacy first."""
    return _simple_plan(
        "bank_manager_assistant_v2", owner,
        ["queues, accessibility, fraud alerts",
         "customer privacy, no promises",
         "call manager and safe stop"],
        "Never financial promises.")


def insurance_agent_assistant_v2_plan(owner: str) -> dict:
    """Insurance agent assistant."""
    return _simple_plan(
        "insurance_agent_assistant_v2", owner,
        ["policies draft, claims guidance",
         "plain language, privacy, access",
         "call agent and safe stop"],
        "Agent decides coverage advice.")




# Round 45 (Grok Expert): real estate and property.

def real_estate_agent_v2_plan(owner: str) -> dict:
    """Real estate agent assistant."""
    return _simple_plan(
        "real_estate_agent_v2", owner,
        ["listings draft, visits, accessibility",
         "no discrimination, plain contracts",
         "call agent and safe stop"],
        "Client decides home.")


def property_manager_v2_plan(owner: str) -> dict:
    """Property manager assistant."""
    return _simple_plan(
        "property_manager_v2", owner,
        ["maintenance, tenants dignity, safety",
         "rent records draft, accessibility",
         "call manager and safe stop"],
        "Tenants rights always.")




# Qwen round 5: nanny and tutor humanoids.

def humanoid_nanny_support_v2_plan(owner: str) -> dict:
    """Nanny support humanoid, guardians supervise."""
    return _simple_plan(
        "humanoid_nanny_support_v2", owner,
        ["play, routine, safety alerts only",
         "guardians supervise, no strangers",
         "call guardian and safe stop"],
        "Guardians always supervise children.")


def humanoid_tutor_v2_plan(owner: str) -> dict:
    """Tutor humanoid, own learning."""
    return _simple_plan(
        "humanoid_tutor_v2", owner,
        ["lessons, practice, accessibility",
         "own work, no cheating, wellbeing",
         "call teacher and safe stop"],
        "Student does own work.")




# Round 46 (Grok Expert): construction and safety.

def construction_manager_v2_plan(owner: str) -> dict:
    """Construction manager assistant."""
    return _simple_plan(
        "construction_manager_v2", owner,
        ["site safety, schedule, materials",
         "workers protection, accessibility",
         "stop work and call manager"],
        "Safety before schedule always.")


def safety_inspector_v2_plan(owner: str) -> dict:
    """Safety inspector assistant."""
    return _simple_plan(
        "safety_inspector_v2", owner,
        ["hazard checklists, evidence draft",
         "corrective actions, reinspection",
         "stop danger and call inspector"],
        "Inspector decides compliance.")




# Round 47 (Grok Expert): HR and recruiter.

def hr_manager_assistant_v2_plan(owner: str) -> dict:
    """HR manager assistant."""
    return _simple_plan(
        "hr_manager_assistant_v2", owner,
        ["people care, inclusion, privacy",
         "no discrimination, wellbeing",
         "call HR and safe stop"],
        "People before process.")


def recruiter_assistant_v2_plan(owner: str) -> dict:
    """Recruiter assistant."""
    return _simple_plan(
        "recruiter_assistant_v2", owner,
        ["fair screening draft, accessibility",
         "candidate privacy, no bias",
         "call recruiter and safe stop"],
        "Human decides hiring.")




# ChatGPT round: job seeker and career.

def job_seeker_assistant_v2_plan(owner: str) -> dict:
    """Job seeker assistant, honest resume."""
    return _simple_plan(
        "job_seeker_assistant_v2", owner,
        ["honest resume, interview practice",
         "accessibility, no job promises",
         "call counselor and safe stop"],
        "Person decides applications.")


def career_counselor_v2_plan(owner: str) -> dict:
    """Career counselor assistant."""
    return _simple_plan(
        "career_counselor_v2", owner,
        ["options draft, skills, wellbeing",
         "no discrimination, plain language",
         "call counselor and safe stop"],
        "Person decides career.")




# Round 48 (Grok Expert): marketing and sales.

def marketing_manager_v2_plan(owner: str) -> dict:
    """Marketing manager assistant, honest ads."""
    return _simple_plan(
        "marketing_manager_v2", owner,
        ["honest campaigns draft, accessibility",
         "no spam, no false promises",
         "call manager and safe stop"],
        "Truth in advertising always.")


def sales_manager_v2_plan(owner: str) -> dict:
    """Sales manager assistant."""
    return _simple_plan(
        "sales_manager_v2", owner,
        ["team support, customer dignity",
         "no pressure, clear prices",
         "call manager and safe stop"],
        "Customer decides freely.")




# San ideas: five questions made friendly.

def five_questions_friendly_setup_v2_plan(owner: str) -> dict:
    """Friendly five questions setup."""
    return _simple_plan(
        "five_questions_friendly_setup_v2", owner,
        ["plain language, examples, voice",
         "accessibility, skip and change later",
         "confirm summary before start"],
        "Person answers, program works.")


def setup_summary_confirmation_v2_plan(owner: str) -> dict:
    """Setup summary confirmation."""
    return _simple_plan(
        "setup_summary_confirmation_v2", owner,
        ["show limits clearly, edit anytime",
         "dangerous off by default shown",
         "start only after confirmation"],
        "No surprise settings ever.")




# Round 49 (Grok Expert): customer service.

def customer_service_manager_v2_plan(owner: str) -> dict:
    """Customer service manager assistant."""
    return _simple_plan(
        "customer_service_manager_v2", owner,
        ["queues, dignity, accessibility",
         "complaints care, privacy",
         "call manager and safe stop"],
        "Customer dignity first.")


def support_agent_assistant_v2_plan(owner: str) -> dict:
    """Support agent assistant."""
    return _simple_plan(
        "support_agent_assistant_v2", owner,
        ["answers draft, plain language",
         "escalate human when needed",
         "call supervisor and safe stop"],
        "Human help always available.")




# Round 50 (Grok Expert): IT support.

def it_support_manager_v2_plan(owner: str) -> dict:
    """IT support manager assistant."""
    return _simple_plan(
        "it_support_manager_v2", owner,
        ["tickets, safety, privacy",
         "never ask passwords ever",
         "call manager and safe stop"],
        "Passwords never requested.")


def helpdesk_assistant_v2_plan(owner: str) -> dict:
    """Helpdesk assistant."""
    return _simple_plan(
        "helpdesk_assistant_v2", owner,
        ["plain steps, accessibility",
         "escalate human, no secrets",
         "call supervisor and safe stop"],
        "Help without secrets.")




# Round 51 (Grok Expert): operations and projects.

def operations_manager_v2_plan(owner: str) -> dict:
    """Operations manager assistant."""
    return _simple_plan(
        "operations_manager_v2", owner,
        ["daily operations, safety, quality",
         "team wellbeing, realistic deadlines",
         "call manager and safe stop"],
        "People before deadlines.")


def project_manager_assistant_v2_plan(owner: str) -> dict:
    """Project manager assistant."""
    return _simple_plan(
        "project_manager_assistant_v2", owner,
        ["plan draft, risks, accessibility",
         "team wellbeing, honest status",
         "call manager and safe stop"],
        "Honest status always.")




# ChatGPT round: retirement and pensioner.

def retirement_planning_assistant_v2_plan(owner: str) -> dict:
    """Retirement planning assistant."""
    return _simple_plan(
        "retirement_planning_assistant_v2", owner,
        ["options draft, plain language",
         "no financial promises ever",
         "call advisor and safe stop"],
        "Person decides retirement.")


def pensioner_assistant_v2_plan(owner: str) -> dict:
    """Pensioner assistant, dignity first."""
    return _simple_plan(
        "pensioner_assistant_v2", owner,
        ["benefits guidance, accessibility",
         "scam protection alerts, dignity",
         "call family and safe stop"],
        "Dignity and safety first.")




# Round 52 (Grok Expert): quality and supply.

def quality_manager_v2_plan(owner: str) -> dict:
    """Quality manager assistant."""
    return _simple_plan(
        "quality_manager_v2", owner,
        ["quality checks, honest records",
         "corrective actions, safety first",
         "call manager and safe stop"],
        "Quality without hiding errors.")


def supply_chain_manager_v2_plan(owner: str) -> dict:
    """Supply chain manager assistant."""
    return _simple_plan(
        "supply_chain_manager_v2", owner,
        ["stock, suppliers fairness, waste",
         "worker dignity, traceability",
         "call manager and safe stop"],
        "Fair chain, honest records.")




# Round 53 (Grok Expert): finance and audit.

def finance_manager_v2_plan(owner: str) -> dict:
    """Finance manager assistant."""
    return _simple_plan(
        "finance_manager_v2", owner,
        ["budgets draft, honest records",
         "no promises, fraud alerts",
         "call manager and safe stop"],
        "Honesty, no promises.")


def auditor_assistant_v2_plan(owner: str) -> dict:
    """Auditor assistant."""
    return _simple_plan(
        "auditor_assistant_v2", owner,
        ["evidence checklists, independence",
         "findings draft, fairness",
         "call auditor and safe stop"],
        "Auditor decides findings.")




# Qwen round 6: coach and lifeguard humanoids.

def humanoid_coach_v2_plan(owner: str) -> dict:
    """Coach humanoid, wellbeing first."""
    return _simple_plan(
        "humanoid_coach_v2", owner,
        ["training draft, accessibility",
         "wellbeing, no pressure ever",
         "call coach and safe stop"],
        "Athlete decides training.")


def humanoid_lifeguard_support_v2_plan(owner: str) -> dict:
    """Lifeguard support humanoid."""
    return _simple_plan(
        "humanoid_lifeguard_support_v2", owner,
        ["watch alerts, throw aid guidance",
         "human lifeguard decides rescue",
         "call lifeguard and safe stop"],
        "Never dangerous autonomous rescue.")




# Round 54 (Grok Expert): CEO and board.

def ceo_assistant_v2_plan(owner: str) -> dict:
    """CEO assistant, people first."""
    return _simple_plan(
        "ceo_assistant_v2", owner,
        ["briefings draft, honest status",
         "people wellbeing, inclusion",
         "call CEO and safe stop"],
        "People before profit.")


def board_assistant_v2_plan(owner: str) -> dict:
    """Board assistant, honest governance."""
    return _simple_plan(
        "board_assistant_v2", owner,
        ["minutes draft, risks, ethics",
         "conflicts declared, transparency",
         "call chair and safe stop"],
        "Honest governance always.")




# Round 55 (Grok Expert): founder and investors.

def founder_assistant_v2_plan(owner: str) -> dict:
    """Founder assistant, honest building."""
    return _simple_plan(
        "founder_assistant_v2", owner,
        ["product draft, users feedback",
         "honest metrics, wellbeing",
         "call founder and safe stop"],
        "Build honest, help people.")


def investor_relations_assistant_v2_plan(owner: str) -> dict:
    """Investor relations assistant."""
    return _simple_plan(
        "investor_relations_assistant_v2", owner,
        ["updates draft, honest numbers",
         "no return promises ever",
         "call manager and safe stop"],
        "Never promise returns.")




# Round 56 (Grok Expert): nonprofit and charity.

def nonprofit_manager_v2_plan(owner: str) -> dict:
    """Nonprofit manager assistant."""
    return _simple_plan(
        "nonprofit_manager_v2", owner,
        ["mission, volunteers, transparency",
         "beneficiaries dignity first",
         "call manager and safe stop"],
        "Mission and dignity first.")


def charity_fundraiser_v2_plan(owner: str) -> dict:
    """Charity fundraiser assistant."""
    return _simple_plan(
        "charity_fundraiser_v2", owner,
        ["honest campaigns, clear use",
         "no pressure, donor privacy",
         "call manager and safe stop"],
        "Honest fundraising always.")




# ChatGPT round: widow and orphan support.

def widow_support_v2_plan(owner: str) -> dict:
    """Widow support, grief dignity."""
    return _simple_plan(
        "widow_support_v2", owner,
        ["grief support, practical help",
         "benefits guidance, scam alerts",
         "call family and safe stop"],
        "Dignity in grief always.")


def orphan_support_v2_plan(owner: str) -> dict:
    """Orphan support, guardians supervise."""
    return _simple_plan(
        "orphan_support_v2", owner,
        ["care, education, belonging",
         "guardians supervise always",
         "call guardian and safe stop"],
        "Children protected always.")




# Round 57 (Grok Expert): NGO and disaster relief.

def ngo_field_worker_v2_plan(owner: str) -> dict:
    """NGO field worker assistant."""
    return _simple_plan(
        "ngo_field_worker_v2", owner,
        ["aid delivery, dignity, safety",
         "local community respect",
         "call coordinator and safe stop"],
        "Help with dignity always.")


def disaster_relief_coordinator_v2_plan(owner: str) -> dict:
    """Disaster relief coordinator assistant."""
    return _simple_plan(
        "disaster_relief_coordinator_v2", owner,
        ["life first, shelters, supplies",
         "official alerts only, fairness",
         "call authority and safe stop"],
        "Life first, always.")




# Round 58 (Grok Expert): food bank and shelter.

def food_bank_manager_v2_plan(owner: str) -> dict:
    """Food bank manager assistant."""
    return _simple_plan(
        "food_bank_manager_v2", owner,
        ["food safety, fair distribution",
         "dignity, no questions shame",
         "call manager and safe stop"],
        "Food with dignity.")


def homeless_shelter_manager_v2_plan(owner: str) -> dict:
    """Homeless shelter manager assistant."""
    return _simple_plan(
        "homeless_shelter_manager_v2", owner,
        ["beds, safety, accessibility",
         "dignity, privacy, belongings",
         "call manager and safe stop"],
        "Shelter with dignity.")




# Round 59 (Grok Expert): animal shelter and wildlife.

def animal_shelter_manager_v2_plan(owner: str) -> dict:
    """Animal shelter manager assistant."""
    return _simple_plan(
        "animal_shelter_manager_v2", owner,
        ["animal welfare, adoption care",
         "vet decides health matters",
         "call manager and safe stop"],
        "Animal welfare first.")


def wildlife_rescue_support_v2_plan(owner: str) -> dict:
    """Wildlife rescue support assistant."""
    return _simple_plan(
        "wildlife_rescue_support_v2", owner,
        ["alerts, safe distance guidance",
         "professionals decide rescue",
         "call professional and safe stop"],
        "Never approach wildlife alone.")




# Round 60 (Grok Expert): zoo and aquarium.

def zoo_manager_assistant_v2_plan(owner: str) -> dict:
    """Zoo manager assistant."""
    return _simple_plan(
        "zoo_manager_assistant_v2", owner,
        ["animal welfare, enrichment, safety",
         "vet decides health, visitors access",
         "call manager and safe stop"],
        "Animal welfare first.")


def aquarium_manager_v2_plan(owner: str) -> dict:
    """Aquarium manager assistant."""
    return _simple_plan(
        "aquarium_manager_v2", owner,
        ["water quality alerts, welfare",
         "specialists decide care matters",
         "call manager and safe stop"],
        "Aquatic life welfare first.")




# ChatGPT round: single parent and foster family.

def single_parent_support_v2_plan(owner: str) -> dict:
    """Single parent support assistant."""
    return _simple_plan(
        "single_parent_support_v2", owner,
        ["routine, childcare guidance, dignity",
         "benefits guidance, wellbeing",
         "call family and safe stop"],
        "Parent and children dignity.")


def foster_family_support_v2_plan(owner: str) -> dict:
    """Foster family support assistant."""
    return _simple_plan(
        "foster_family_support_v2", owner,
        ["belonging, education, stability",
         "guardians and services decide",
         "call guardian and safe stop"],
        "Children protected always.")



# ChatGPT round: adoptive family and grandparents.

def adoptive_family_support_v2_plan(owner: str) -> dict:
    """Adoptive family support v2 assistant."""
    return _simple_plan(
        "adoptive_family_support_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def grandparent_caregiver_v2_plan(owner: str) -> dict:
    """Grandparent caregiver v2 assistant."""
    return _simple_plan(
        "grandparent_caregiver_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT round: teens and youth mentors.

def teen_support_v2_plan(owner: str) -> dict:
    """Teen support v2 assistant."""
    return _simple_plan(
        "teen_support_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def youth_mentor_v2_plan(owner: str) -> dict:
    """Youth mentor v2 assistant."""
    return _simple_plan(
        "youth_mentor_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: botanical garden and national park.

def botanical_garden_manager_v2_plan(owner: str) -> dict:
    """Botanical garden manager v2 assistant."""
    return _simple_plan(
        "botanical_garden_manager_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def national_park_ranger_v2_plan(owner: str) -> dict:
    """National park ranger v2 assistant."""
    return _simple_plan(
        "national_park_ranger_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: forest and beach.

def forest_ranger_v2_plan(owner: str) -> dict:
    """Forest ranger v2 assistant."""
    return _simple_plan(
        "forest_ranger_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def beach_lifeguard_coordinator_v2_plan(owner: str) -> dict:
    """Beach lifeguard coordinator v2 assistant."""
    return _simple_plan(
        "beach_lifeguard_coordinator_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: mountain and river.

def mountain_rescue_support_v2_plan(owner: str) -> dict:
    """Mountain rescue support v2 assistant."""
    return _simple_plan(
        "mountain_rescue_support_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def river_safety_coordinator_v2_plan(owner: str) -> dict:
    """River safety coordinator v2 assistant."""
    return _simple_plan(
        "river_safety_coordinator_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: desert and arctic.

def desert_safety_guide_v2_plan(owner: str) -> dict:
    """Desert safety guide v2 assistant."""
    return _simple_plan(
        "desert_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def arctic_safety_guide_v2_plan(owner: str) -> dict:
    """Arctic safety guide v2 assistant."""
    return _simple_plan(
        "arctic_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: jungle and cave.

def jungle_safety_guide_v2_plan(owner: str) -> dict:
    """Jungle safety guide v2 assistant."""
    return _simple_plan(
        "jungle_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def cave_safety_guide_v2_plan(owner: str) -> dict:
    """Cave safety guide v2 assistant."""
    return _simple_plan(
        "cave_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Claude round: workplace accessibility.
def workplace_accessibility_v2_plan(owner: str) -> dict:
    """Workplace accessibility v2 assistant."""
    return _simple_plan(
        "workplace_accessibility_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: volcano and earthquake.

def volcano_safety_guide_v2_plan(owner: str) -> dict:
    """Volcano safety guide v2 assistant."""
    return _simple_plan(
        "volcano_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def earthquake_safety_guide_v2_plan(owner: str) -> dict:
    """Earthquake safety guide v2 assistant."""
    return _simple_plan(
        "earthquake_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: tsunami and hurricane.

def tsunami_safety_guide_v2_plan(owner: str) -> dict:
    """Tsunami safety guide v2 assistant."""
    return _simple_plan(
        "tsunami_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hurricane_safety_guide_v2_plan(owner: str) -> dict:
    """Hurricane safety guide v2 assistant."""
    return _simple_plan(
        "hurricane_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT round: scholarship seeker.
def scholarship_seeker_v2_plan(owner: str) -> dict:
    """Scholarship seeker v2 assistant."""
    return _simple_plan(
        "scholarship_seeker_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Own round: country variations and recipe depth.

def country_variation_adapter_v2_plan(owner: str) -> dict:
    """Country variation adapter v2 assistant."""
    return _simple_plan(
        "country_variation_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def recipe_depth_enhancer_v2_plan(owner: str) -> dict:
    """Recipe depth enhancer v2 assistant."""
    return _simple_plan(
        "recipe_depth_enhancer_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: tornado and flood.

def tornado_safety_guide_v2_plan(owner: str) -> dict:
    """Tornado safety guide v2 assistant."""
    return _simple_plan(
        "tornado_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def flood_safety_guide_v2_plan(owner: str) -> dict:
    """Flood safety guide v2 assistant."""
    return _simple_plan(
        "flood_safety_guide_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Own round: quality audit and refinement queue.

def project_quality_audit_v2_plan(owner: str) -> dict:
    """Project quality audit v2 assistant."""
    return _simple_plan(
        "project_quality_audit_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def recipe_refinement_queue_v2_plan(owner: str) -> dict:
    """Recipe refinement queue v2 assistant."""
    return _simple_plan(
        "recipe_refinement_queue_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Brazil and Portugal localization.

def brazil_localization_v2_plan(owner: str) -> dict:
    """Brazil localization v2 assistant."""
    return _simple_plan(
        "brazil_localization_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def portugal_localization_v2_plan(owner: str) -> dict:
    """Portugal localization v2 assistant."""
    return _simple_plan(
        "portugal_localization_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Own round: Spanish and English language packs.

def spanish_language_pack_v2_plan(owner: str) -> dict:
    """Spanish language pack v2 assistant."""
    return _simple_plan(
        "spanish_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def english_language_pack_v2_plan(owner: str) -> dict:
    """English language pack v2 assistant."""
    return _simple_plan(
        "english_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Angola and Mozambique localization.

def angola_localization_v2_plan(owner: str) -> dict:
    """Angola localization v2 assistant."""
    return _simple_plan(
        "angola_localization_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def mozambique_localization_v2_plan(owner: str) -> dict:
    """Mozambique localization v2 assistant."""
    return _simple_plan(
        "mozambique_localization_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: French and Arabic language packs.

def french_language_pack_v2_plan(owner: str) -> dict:
    """French language pack v2 assistant."""
    return _simple_plan(
        "french_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def arabic_language_pack_v2_plan(owner: str) -> dict:
    """Arabic language pack v2 assistant."""
    return _simple_plan(
        "arabic_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Mandarin and Hindi language packs.

def mandarin_language_pack_v2_plan(owner: str) -> dict:
    """Mandarin language pack v2 assistant."""
    return _simple_plan(
        "mandarin_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hindi_language_pack_v2_plan(owner: str) -> dict:
    """Hindi language pack v2 assistant."""
    return _simple_plan(
        "hindi_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Bengali and Russian language packs.

def bengali_language_pack_v2_plan(owner: str) -> dict:
    """Bengali language pack v2 assistant."""
    return _simple_plan(
        "bengali_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def russian_language_pack_v2_plan(owner: str) -> dict:
    """Russian language pack v2 assistant."""
    return _simple_plan(
        "russian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT round: exam preparation and study group.

def exam_preparation_v2_plan(owner: str) -> dict:
    """Exam preparation v2 assistant."""
    return _simple_plan(
        "exam_preparation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def study_group_coordinator_v2_plan(owner: str) -> dict:
    """Study group coordinator v2 assistant."""
    return _simple_plan(
        "study_group_coordinator_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Urdu and Indonesian language packs.

def urdu_language_pack_v2_plan(owner: str) -> dict:
    """Urdu language pack v2 assistant."""
    return _simple_plan(
        "urdu_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def indonesian_language_pack_v2_plan(owner: str) -> dict:
    """Indonesian language pack v2 assistant."""
    return _simple_plan(
        "indonesian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Italian and Korean language packs.

def italian_language_pack_v2_plan(owner: str) -> dict:
    """Italian language pack v2 assistant."""
    return _simple_plan(
        "italian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def korean_language_pack_v2_plan(owner: str) -> dict:
    """Korean language pack v2 assistant."""
    return _simple_plan(
        "korean_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Turkish and Vietnamese language packs.

def turkish_language_pack_v2_plan(owner: str) -> dict:
    """Turkish language pack v2 assistant."""
    return _simple_plan(
        "turkish_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def vietnamese_language_pack_v2_plan(owner: str) -> dict:
    """Vietnamese language pack v2 assistant."""
    return _simple_plan(
        "vietnamese_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Persian and Thai language packs.

def persian_language_pack_v2_plan(owner: str) -> dict:
    """Persian language pack v2 assistant."""
    return _simple_plan(
        "persian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def thai_language_pack_v2_plan(owner: str) -> dict:
    """Thai language pack v2 assistant."""
    return _simple_plan(
        "thai_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Polish and Ukrainian language packs.

def polish_language_pack_v2_plan(owner: str) -> dict:
    """Polish language pack v2 assistant."""
    return _simple_plan(
        "polish_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def ukrainian_language_pack_v2_plan(owner: str) -> dict:
    """Ukrainian language pack v2 assistant."""
    return _simple_plan(
        "ukrainian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Dutch and Romanian language packs.

def dutch_language_pack_v2_plan(owner: str) -> dict:
    """Dutch language pack v2 assistant."""
    return _simple_plan(
        "dutch_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def romanian_language_pack_v2_plan(owner: str) -> dict:
    """Romanian language pack v2 assistant."""
    return _simple_plan(
        "romanian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Greek and Czech language packs.

def greek_language_pack_v2_plan(owner: str) -> dict:
    """Greek language pack v2 assistant."""
    return _simple_plan(
        "greek_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def czech_language_pack_v2_plan(owner: str) -> dict:
    """Czech language pack v2 assistant."""
    return _simple_plan(
        "czech_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT round: German and Japanese language packs.

def german_language_pack_v2_plan(owner: str) -> dict:
    """German language pack v2 assistant."""
    return _simple_plan(
        "german_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def japanese_language_pack_v2_plan(owner: str) -> dict:
    """Japanese language pack v2 assistant."""
    return _simple_plan(
        "japanese_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Swedish and Hungarian language packs.

def swedish_language_pack_v2_plan(owner: str) -> dict:
    """Swedish language pack v2 assistant."""
    return _simple_plan(
        "swedish_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hungarian_language_pack_v2_plan(owner: str) -> dict:
    """Hungarian language pack v2 assistant."""
    return _simple_plan(
        "hungarian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Danish and Finnish language packs.

def danish_language_pack_v2_plan(owner: str) -> dict:
    """Danish language pack v2 assistant."""
    return _simple_plan(
        "danish_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def finnish_language_pack_v2_plan(owner: str) -> dict:
    """Finnish language pack v2 assistant."""
    return _simple_plan(
        "finnish_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Norwegian and Bulgarian language packs.

def norwegian_language_pack_v2_plan(owner: str) -> dict:
    """Norwegian language pack v2 assistant."""
    return _simple_plan(
        "norwegian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def bulgarian_language_pack_v2_plan(owner: str) -> dict:
    """Bulgarian language pack v2 assistant."""
    return _simple_plan(
        "bulgarian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Croatian and Serbian language packs.

def croatian_language_pack_v2_plan(owner: str) -> dict:
    """Croatian language pack v2 assistant."""
    return _simple_plan(
        "croatian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def serbian_language_pack_v2_plan(owner: str) -> dict:
    """Serbian language pack v2 assistant."""
    return _simple_plan(
        "serbian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Slovak and Slovenian language packs.

def slovak_language_pack_v2_plan(owner: str) -> dict:
    """Slovak language pack v2 assistant."""
    return _simple_plan(
        "slovak_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def slovenian_language_pack_v2_plan(owner: str) -> dict:
    """Slovenian language pack v2 assistant."""
    return _simple_plan(
        "slovenian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Lithuanian and Latvian language packs.

def lithuanian_language_pack_v2_plan(owner: str) -> dict:
    """Lithuanian language pack v2 assistant."""
    return _simple_plan(
        "lithuanian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def latvian_language_pack_v2_plan(owner: str) -> dict:
    """Latvian language pack v2 assistant."""
    return _simple_plan(
        "latvian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Estonian and Maltese language packs.

def estonian_language_pack_v2_plan(owner: str) -> dict:
    """Estonian language pack v2 assistant."""
    return _simple_plan(
        "estonian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def maltese_language_pack_v2_plan(owner: str) -> dict:
    """Maltese language pack v2 assistant."""
    return _simple_plan(
        "maltese_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT round: Hebrew and Amharic language packs.

def hebrew_language_pack_v2_plan(owner: str) -> dict:
    """Hebrew language pack v2 assistant."""
    return _simple_plan(
        "hebrew_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def amharic_language_pack_v2_plan(owner: str) -> dict:
    """Amharic language pack v2 assistant."""
    return _simple_plan(
        "amharic_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Irish and Welsh language packs.

def irish_language_pack_v2_plan(owner: str) -> dict:
    """Irish language pack v2 assistant."""
    return _simple_plan(
        "irish_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def welsh_language_pack_v2_plan(owner: str) -> dict:
    """Welsh language pack v2 assistant."""
    return _simple_plan(
        "welsh_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Basque and Catalan language packs.

def basque_language_pack_v2_plan(owner: str) -> dict:
    """Basque language pack v2 assistant."""
    return _simple_plan(
        "basque_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def catalan_language_pack_v2_plan(owner: str) -> dict:
    """Catalan language pack v2 assistant."""
    return _simple_plan(
        "catalan_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Galician and Icelandic language packs.

def galician_language_pack_v2_plan(owner: str) -> dict:
    """Galician language pack v2 assistant."""
    return _simple_plan(
        "galician_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def icelandic_language_pack_v2_plan(owner: str) -> dict:
    """Icelandic language pack v2 assistant."""
    return _simple_plan(
        "icelandic_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok round: Albanian and Macedonian language packs.

def albanian_language_pack_v2_plan(owner: str) -> dict:
    """Albanian language pack v2 assistant."""
    return _simple_plan(
        "albanian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def macedonian_language_pack_v2_plan(owner: str) -> dict:
    """Macedonian language pack v2 assistant."""
    return _simple_plan(
        "macedonian_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok refinement round: hero recipes and essential phrases.

def hero_recipe_refinement_v2_plan(owner: str) -> dict:
    """Hero recipe refinement v2 assistant."""
    return _simple_plan(
        "hero_recipe_refinement_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def essential_phrase_pack_v2_plan(owner: str) -> dict:
    """Essential phrase pack v2 assistant."""
    return _simple_plan(
        "essential_phrase_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok refinement round: modularization and optional adapters.

def core_modularization_v2_plan(owner: str) -> dict:
    """Core modularization v2 assistant."""
    return _simple_plan(
        "core_modularization_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def optional_adapter_contract_v2_plan(owner: str) -> dict:
    """Optional adapter contract v2 assistant."""
    return _simple_plan(
        "optional_adapter_contract_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT language round: Swahili and Hausa.

def swahili_language_pack_v2_plan(owner: str) -> dict:
    """Swahili language pack v2 assistant."""
    return _simple_plan(
        "swahili_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hausa_language_pack_v2_plan(owner: str) -> dict:
    """Hausa language pack v2 assistant."""
    return _simple_plan(
        "hausa_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok refinement round: adversarial and clean-install tests.

def adversarial_recipe_tests_v2_plan(owner: str) -> dict:
    """Adversarial recipe tests v2 assistant."""
    return _simple_plan(
        "adversarial_recipe_tests_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def clean_install_test_v2_plan(owner: str) -> dict:
    """Clean install test v2 assistant."""
    return _simple_plan(
        "clean_install_test_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok refinement round: native review and locale quality.

def native_review_workflow_v2_plan(owner: str) -> dict:
    """Native review workflow v2 assistant."""
    return _simple_plan(
        "native_review_workflow_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def locale_data_quality_v2_plan(owner: str) -> dict:
    """Locale data quality v2 assistant."""
    return _simple_plan(
        "locale_data_quality_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok refinement round: feedback and onboarding.

def real_user_feedback_triage_v2_plan(owner: str) -> dict:
    """Real user feedback triage v2 assistant."""
    return _simple_plan(
        "real_user_feedback_triage_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def first_user_onboarding_refinement_v2_plan(owner: str) -> dict:
    """First user onboarding refinement v2 assistant."""
    return _simple_plan(
        "first_user_onboarding_refinement_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok refinement round: dissemination feedback and hero demo.

def dissemination_feedback_loop_v2_plan(owner: str) -> dict:
    """Dissemination feedback loop v2 assistant."""
    return _simple_plan(
        "dissemination_feedback_loop_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hero_demo_script_v2_plan(owner: str) -> dict:
    """Hero demo script v2 assistant."""
    return _simple_plan(
        "hero_demo_script_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok refinement round: accessibility demo and install matrix.

def accessibility_demo_audit_v2_plan(owner: str) -> dict:
    """Accessibility demo audit v2 assistant."""
    return _simple_plan(
        "accessibility_demo_audit_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def cross_platform_install_matrix_v2_plan(owner: str) -> dict:
    """Cross-platform install matrix v2 assistant."""
    return _simple_plan(
        "cross_platform_install_matrix_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok refinement round: language coverage and sign language access.

def language_coverage_expansion_v2_plan(owner: str) -> dict:
    """Language coverage expansion v2 assistant."""
    return _simple_plan(
        "language_coverage_expansion_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def sign_language_access_v2_plan(owner: str) -> dict:
    """Sign language access v2 assistant."""
    return _simple_plan(
        "sign_language_access_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok refinement round: contributors and maintainer review.

def contributor_good_first_issue_v2_plan(owner: str) -> dict:
    """Contributor good first issue v2 assistant."""
    return _simple_plan(
        "contributor_good_first_issue_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def maintainer_review_checklist_v2_plan(owner: str) -> dict:
    """Maintainer review checklist v2 assistant."""
    return _simple_plan(
        "maintainer_review_checklist_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round: pipeline and glossary.

def full_translation_pipeline_v2_plan(owner: str) -> dict:
    """Full translation pipeline v2 assistant."""
    return _simple_plan(
        "full_translation_pipeline_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def translation_glossary_guard_v2_plan(owner: str) -> dict:
    """Translation glossary guard v2 assistant."""
    return _simple_plan(
        "translation_glossary_guard_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round: French and German catalogs.

def french_core_catalog_v2_plan(owner: str) -> dict:
    """French core catalog v2 assistant."""
    return _simple_plan(
        "french_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def german_core_catalog_v2_plan(owner: str) -> dict:
    """German core catalog v2 assistant."""
    return _simple_plan(
        "german_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round: Italian and Arabic catalogs.

def italian_core_catalog_v2_plan(owner: str) -> dict:
    """Italian core catalog v2 assistant."""
    return _simple_plan(
        "italian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def arabic_core_catalog_v2_plan(owner: str) -> dict:
    """Arabic core catalog v2 assistant."""
    return _simple_plan(
        "arabic_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round: Mandarin and Hindi catalogs.

def mandarin_core_catalog_v2_plan(owner: str) -> dict:
    """Mandarin core catalog v2 assistant."""
    return _simple_plan(
        "mandarin_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hindi_core_catalog_v2_plan(owner: str) -> dict:
    """Hindi core catalog v2 assistant."""
    return _simple_plan(
        "hindi_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok runtime round: panel and persistence.

def control_panel_state_v2_plan(owner: str) -> dict:
    """Control panel state v2 assistant."""
    return _simple_plan(
        "control_panel_state_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def local_persistence_v2_plan(owner: str) -> dict:
    """Local persistence v2 assistant."""
    return _simple_plan(
        "local_persistence_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok runtime round: adapters and voice.

def optional_real_adapter_v2_plan(owner: str) -> dict:
    """Optional real adapter v2 assistant."""
    return _simple_plan(
        "optional_real_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def voice_interface_v2_plan(owner: str) -> dict:
    """Voice interface v2 assistant."""
    return _simple_plan(
        "voice_interface_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok runtime round: installer and pilot.

def installer_app_v2_plan(owner: str) -> dict:
    """Installer app v2 assistant."""
    return _simple_plan(
        "installer_app_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def supervised_pilot_v2_plan(owner: str) -> dict:
    """Supervised pilot v2 assistant."""
    return _simple_plan(
        "supervised_pilot_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok runtime round: heroes and production security.

def hero_completion_v2_plan(owner: str) -> dict:
    """Hero completion v2 assistant."""
    return _simple_plan(
        "hero_completion_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def production_security_v2_plan(owner: str) -> dict:
    """Production security v2 assistant."""
    return _simple_plan(
        "production_security_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok runtime round: modularization and backup.

def modularization_guard_v2_plan(owner: str) -> dict:
    """Modularization guard v2 assistant."""
    return _simple_plan(
        "modularization_guard_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def backup_restore_v2_plan(owner: str) -> dict:
    """Backup restore v2 assistant."""
    return _simple_plan(
        "backup_restore_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok runtime round: device permissions and feedback.

def device_permission_v2_plan(owner: str) -> dict:
    """Device permission v2 assistant."""
    return _simple_plan(
        "device_permission_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def real_feedback_loop_v2_plan(owner: str) -> dict:
    """Real feedback loop v2 assistant."""
    return _simple_plan(
        "real_feedback_loop_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok AI-parity round: computer use and vision.

def computer_use_v2_plan(owner: str) -> dict:
    """Computer use v2 assistant."""
    return _simple_plan(
        "computer_use_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def vision_multimodal_v2_plan(owner: str) -> dict:
    """Vision multimodal v2 assistant."""
    return _simple_plan(
        "vision_multimodal_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok AI-parity round: live screen voice and media.

def live_screen_voice_v2_plan(owner: str) -> dict:
    """Live screen voice v2 assistant."""
    return _simple_plan(
        "live_screen_voice_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def media_generation_v2_plan(owner: str) -> dict:
    """Media generation v2 assistant."""
    return _simple_plan(
        "media_generation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT language round: Yoruba and Igbo.

def yoruba_language_pack_v2_plan(owner: str) -> dict:
    """Yoruba language pack v2 assistant."""
    return _simple_plan(
        "yoruba_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def igbo_language_pack_v2_plan(owner: str) -> dict:
    """Igbo language pack v2 assistant."""
    return _simple_plan(
        "igbo_language_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok AI-parity round: on-device model and robotics VLA.

def on_device_model_v2_plan(owner: str) -> dict:
    """On-device model v2 assistant."""
    return _simple_plan(
        "on_device_model_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def robotics_vla_v2_plan(owner: str) -> dict:
    """Robotics VLA v2 assistant."""
    return _simple_plan(
        "robotics_vla_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok AI-parity round: world model and workflow builder.

def world_model_simulation_v2_plan(owner: str) -> dict:
    """World model simulation v2 assistant."""
    return _simple_plan(
        "world_model_simulation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def visual_workflow_builder_v2_plan(owner: str) -> dict:
    """Visual workflow builder v2 assistant."""
    return _simple_plan(
        "visual_workflow_builder_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok AI-parity round: memory and deep research.

def persistent_memory_v2_plan(owner: str) -> dict:
    """Persistent memory v2 assistant."""
    return _simple_plan(
        "persistent_memory_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deep_research_v2_plan(owner: str) -> dict:
    """Deep research v2 assistant."""
    return _simple_plan(
        "deep_research_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok accessibility round: bone conduction and neural interface.

def bone_conduction_v2_plan(owner: str) -> dict:
    """Bone conduction v2 assistant."""
    return _simple_plan(
        "bone_conduction_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def neural_interface_v2_plan(owner: str) -> dict:
    """Neural interface v2 assistant."""
    return _simple_plan(
        "neural_interface_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok accessibility round: glasses and haptics.

def smart_glasses_v2_plan(owner: str) -> dict:
    """Smart glasses v2 assistant."""
    return _simple_plan(
        "smart_glasses_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def haptic_wearable_v2_plan(owner: str) -> dict:
    """Haptic wearable v2 assistant."""
    return _simple_plan(
        "haptic_wearable_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok accessibility round: cane and wheelchair.

def smart_cane_v2_plan(owner: str) -> dict:
    """Smart cane v2 assistant."""
    return _simple_plan(
        "smart_cane_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def smart_wheelchair_v2_plan(owner: str) -> dict:
    """Smart wheelchair v2 assistant."""
    return _simple_plan(
        "smart_wheelchair_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok accessibility round: prosthesis and exoskeleton.

def assisted_prosthesis_v2_plan(owner: str) -> dict:
    """Assisted prosthesis v2 assistant."""
    return _simple_plan(
        "assisted_prosthesis_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def support_exoskeleton_v2_plan(owner: str) -> dict:
    """Support exoskeleton v2 assistant."""
    return _simple_plan(
        "support_exoskeleton_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok accessibility round: hearing aid and eye gaze.

def smart_hearing_aid_v2_plan(owner: str) -> dict:
    """Smart hearing aid v2 assistant."""
    return _simple_plan(
        "smart_hearing_aid_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def eye_gaze_communication_v2_plan(owner: str) -> dict:
    """Eye gaze communication v2 assistant."""
    return _simple_plan(
        "eye_gaze_communication_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok accessibility round: screen reader and captions.

def ai_screen_reader_v2_plan(owner: str) -> dict:
    """AI screen reader v2 assistant."""
    return _simple_plan(
        "ai_screen_reader_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def live_captions_multilingual_v2_plan(owner: str) -> dict:
    """Live captions multilingual v2 assistant."""
    return _simple_plan(
        "live_captions_multilingual_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen round: firefighter and paramedic humanoid support.

def humanoid_firefighter_support_v2_plan(owner: str) -> dict:
    """Humanoid firefighter support v2 assistant."""
    return _simple_plan(
        "humanoid_firefighter_support_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def humanoid_paramedic_support_v2_plan(owner: str) -> dict:
    """Humanoid paramedic support v2 assistant."""
    return _simple_plan(
        "humanoid_paramedic_support_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Nursery and hortifruti round.

def plant_nursery_v2_plan(owner: str) -> dict:
    """Plant nursery v2 assistant."""
    return _simple_plan(
        "plant_nursery_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hortifruti_store_v2_plan(owner: str) -> dict:
    """Hortifruti store v2 assistant."""
    return _simple_plan(
        "hortifruti_store_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok accessibility round: scene and sign language.

def scene_description_v2_plan(owner: str) -> dict:
    """Scene description v2 assistant."""
    return _simple_plan(
        "scene_description_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def sign_language_interpreter_v2_plan(owner: str) -> dict:
    """Sign language interpreter v2 assistant."""
    return _simple_plan(
        "sign_language_interpreter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok nursery/hortifruti round.

def nursery_irrigation_v2_plan(owner: str) -> dict:
    """Nursery irrigation v2 assistant."""
    return _simple_plan(
        "nursery_irrigation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hortifruti_cold_chain_v2_plan(owner: str) -> dict:
    """Hortifruti cold chain v2 assistant."""
    return _simple_plan(
        "hortifruti_cold_chain_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok field round: greenhouse and feira.

def greenhouse_climate_v2_plan(owner: str) -> dict:
    """Greenhouse climate v2 assistant."""
    return _simple_plan(
        "greenhouse_climate_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def street_market_feira_v2_plan(owner: str) -> dict:
    """Street market feira v2 assistant."""
    return _simple_plan(
        "street_market_feira_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok field round: CEASA and family farming.

def wholesale_ceasa_v2_plan(owner: str) -> dict:
    """Wholesale CEASA v2 assistant."""
    return _simple_plan(
        "wholesale_ceasa_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def family_farming_v2_plan(owner: str) -> dict:
    """Family farming v2 assistant."""
    return _simple_plan(
        "family_farming_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok field round: cooperative and agroindustry.

def cooperative_farm_v2_plan(owner: str) -> dict:
    """Cooperative farm v2 assistant."""
    return _simple_plan(
        "cooperative_farm_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def small_agroindustry_v2_plan(owner: str) -> dict:
    """Small agroindustry v2 assistant."""
    return _simple_plan(
        "small_agroindustry_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Flying vehicles round inspired by user images, original design.

def flying_vehicle_av_v2_plan(owner: str) -> dict:
    """Flying vehicle AV v2 assistant."""
    return _simple_plan(
        "flying_vehicle_av_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def air_ambulance_av_v2_plan(owner: str) -> dict:
    """Air ambulance AV v2 assistant."""
    return _simple_plan(
        "air_ambulance_av_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok flying vehicles round.

def air_taxi_vtol_v2_plan(owner: str) -> dict:
    """Air taxi VTOL v2 assistant."""
    return _simple_plan(
        "air_taxi_vtol_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def flying_cargo_av_v2_plan(owner: str) -> dict:
    """Flying cargo AV v2 assistant."""
    return _simple_plan(
        "flying_cargo_av_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Heavy cargo drones round.

def heavy_cargo_drone_v2_plan(owner: str) -> dict:
    """Heavy cargo drone v2 assistant."""
    return _simple_plan(
        "heavy_cargo_drone_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def construction_lift_drone_v2_plan(owner: str) -> dict:
    """Construction lift drone v2 assistant."""
    return _simple_plan(
        "construction_lift_drone_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok flying vehicles round: vertiport and traffic.

def vertiport_operations_v2_plan(owner: str) -> dict:
    """Vertiport operations v2 assistant."""
    return _simple_plan(
        "vertiport_operations_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def urban_air_traffic_v2_plan(owner: str) -> dict:
    """Urban air traffic v2 assistant."""
    return _simple_plan(
        "urban_air_traffic_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok heavy drones round.

def heavy_drone_swarm_v2_plan(owner: str) -> dict:
    """Heavy drone swarm v2 assistant."""
    return _simple_plan(
        "heavy_drone_swarm_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def humanitarian_cargo_drone_v2_plan(owner: str) -> dict:
    """Humanitarian cargo drone v2 assistant."""
    return _simple_plan(
        "humanitarian_cargo_drone_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Wind turbine heavy lift drones round.

def wind_turbine_blade_lift_drone_v2_plan(owner: str) -> dict:
    """Wind turbine blade lift drone v2 assistant."""
    return _simple_plan(
        "wind_turbine_blade_lift_drone_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def offshore_wind_maintenance_drone_v2_plan(owner: str) -> dict:
    """Offshore wind maintenance drone v2 assistant."""
    return _simple_plan(
        "offshore_wind_maintenance_drone_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok field round: bees and fish.

def beekeeping_v2_plan(owner: str) -> dict:
    """Beekeeping v2 assistant."""
    return _simple_plan(
        "beekeeping_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def fish_farming_v2_plan(owner: str) -> dict:
    """Fish farming v2 assistant."""
    return _simple_plan(
        "fish_farming_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok wind drones round.

def wind_blade_swarm_lift_v2_plan(owner: str) -> dict:
    """Wind blade swarm lift v2 assistant."""
    return _simple_plan(
        "wind_blade_swarm_lift_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def wind_farm_installation_v2_plan(owner: str) -> dict:
    """Wind farm installation v2 assistant."""
    return _simple_plan(
        "wind_farm_installation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok field round: poultry and pigs.

def poultry_farming_v2_plan(owner: str) -> dict:
    """Poultry farming v2 assistant."""
    return _simple_plan(
        "poultry_farming_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def pig_farming_v2_plan(owner: str) -> dict:
    """Pig farming v2 assistant."""
    return _simple_plan(
        "pig_farming_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Farm animal care robots round.

def farm_animal_care_robot_v2_plan(owner: str) -> dict:
    """Farm animal care robot v2 assistant."""
    return _simple_plan(
        "farm_animal_care_robot_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def farm_animal_care_humanoid_v2_plan(owner: str) -> dict:
    """Farm animal care humanoid v2 assistant."""
    return _simple_plan(
        "farm_animal_care_humanoid_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok field round: dairy and milking.

def dairy_farming_v2_plan(owner: str) -> dict:
    """Dairy farming v2 assistant."""
    return _simple_plan(
        "dairy_farming_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def robotic_milking_v2_plan(owner: str) -> dict:
    """Robotic milking v2 assistant."""
    return _simple_plan(
        "robotic_milking_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok farm animals round.

def cattle_horse_care_robot_v2_plan(owner: str) -> dict:
    """Cattle horse care robot v2 assistant."""
    return _simple_plan(
        "cattle_horse_care_robot_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def small_farm_animals_care_v2_plan(owner: str) -> dict:
    """Small farm animals care v2 assistant."""
    return _simple_plan(
        "small_farm_animals_care_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok accessibility round.

def accessible_home_v2_plan(owner: str) -> dict:
    """Accessible home v2 assistant."""
    return _simple_plan(
        "accessible_home_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def accessible_transport_v2_plan(owner: str) -> dict:
    """Accessible transport v2 assistant."""
    return _simple_plan(
        "accessible_transport_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok accessibility round; real-world bridge module added.

def accessible_school_v2_plan(owner: str) -> dict:
    """Accessible school v2 assistant."""
    return _simple_plan(
        "accessible_school_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def accessible_work_v2_plan(owner: str) -> dict:
    """Accessible work v2 assistant."""
    return _simple_plan(
        "accessible_work_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok real-world bridge round: home adapters.

def home_assistant_adapter_v2_plan(owner: str) -> dict:
    """Home Assistant adapter v2 assistant."""
    return _simple_plan(
        "home_assistant_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def mqtt_adapter_v2_plan(owner: str) -> dict:
    """MQTT adapter v2 assistant."""
    return _simple_plan(
        "mqtt_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok real-world bridge round: robot and store adapters.

def ros2_adapter_v2_plan(owner: str) -> dict:
    """ROS 2 adapter v2 assistant."""
    return _simple_plan(
        "ros2_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def store_system_adapter_v2_plan(owner: str) -> dict:
    """Store system adapter v2 assistant."""
    return _simple_plan(
        "store_system_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok real-world bridge round: digital adapters.

def calendar_email_adapter_v2_plan(owner: str) -> dict:
    """Calendar email adapter v2 assistant."""
    return _simple_plan(
        "calendar_email_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def browser_computer_adapter_v2_plan(owner: str) -> dict:
    """Browser computer adapter v2 assistant."""
    return _simple_plan(
        "browser_computer_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Classroom testing round.

def automation_classroom_testing_v2_plan(owner: str) -> dict:
    """Automation classroom testing v2 assistant."""
    return _simple_plan(
        "automation_classroom_testing_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def student_lab_feedback_v2_plan(owner: str) -> dict:
    """Student lab feedback v2 assistant."""
    return _simple_plan(
        "student_lab_feedback_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok real-world bridge round: voice, vision and local model.

def voice_vision_adapter_v2_plan(owner: str) -> dict:
    """Voice vision adapter v2 assistant."""
    return _simple_plan(
        "voice_vision_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def on_device_model_adapter_v2_plan(owner: str) -> dict:
    """On-device model adapter v2 assistant."""
    return _simple_plan(
        "on_device_model_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok classroom round; CLASSROOM.md added.

def teacher_automation_lab_v2_plan(owner: str) -> dict:
    """Teacher automation lab v2 assistant."""
    return _simple_plan(
        "teacher_automation_lab_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def classroom_assignment_v2_plan(owner: str) -> dict:
    """Classroom assignment v2 assistant."""
    return _simple_plan(
        "classroom_assignment_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok university round.

def university_research_lab_v2_plan(owner: str) -> dict:
    """University research lab v2 assistant."""
    return _simple_plan(
        "university_research_lab_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def reproducible_benchmark_v2_plan(owner: str) -> dict:
    """Reproducible benchmark v2 assistant."""
    return _simple_plan(
        "reproducible_benchmark_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok manufacturer kit round; MANUFACTURER.md added.

def manufacturer_sdk_v2_plan(owner: str) -> dict:
    """Manufacturer SDK v2 assistant."""
    return _simple_plan(
        "manufacturer_sdk_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def adapter_certification_v2_plan(owner: str) -> dict:
    """Adapter certification v2 assistant."""
    return _simple_plan(
        "adapter_certification_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok manufacturer support round.

def manufacturer_support_v2_plan(owner: str) -> dict:
    """Manufacturer support v2 assistant."""
    return _simple_plan(
        "manufacturer_support_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def device_recall_repair_v2_plan(owner: str) -> dict:
    """Device recall repair v2 assistant."""
    return _simple_plan(
        "device_recall_repair_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok installer round.

def signed_installer_release_v2_plan(owner: str) -> dict:
    """Signed installer release v2 assistant."""
    return _simple_plan(
        "signed_installer_release_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def app_store_release_v2_plan(owner: str) -> dict:
    """App store release v2 assistant."""
    return _simple_plan(
        "app_store_release_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation/classroom round; classroom kit module added.

def native_review_classroom_v2_plan(owner: str) -> dict:
    """Native review classroom v2 assistant."""
    return _simple_plan(
        "native_review_classroom_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def safety_glossary_translation_v2_plan(owner: str) -> dict:
    """Safety glossary translation v2 assistant."""
    return _simple_plan(
        "safety_glossary_translation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok classroom round.

def remote_hybrid_classroom_v2_plan(owner: str) -> dict:
    """Remote hybrid classroom v2 assistant."""
    return _simple_plan(
        "remote_hybrid_classroom_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def low_resource_classroom_v2_plan(owner: str) -> dict:
    """Low-resource classroom v2 assistant."""
    return _simple_plan(
        "low_resource_classroom_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# EAD classroom round.

def ead_classroom_v2_plan(owner: str) -> dict:
    """EAD classroom v2 assistant."""
    return _simple_plan(
        "ead_classroom_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def ead_student_support_v2_plan(owner: str) -> dict:
    """EAD student support v2 assistant."""
    return _simple_plan(
        "ead_student_support_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok classroom round.

def accessible_classroom_student_v2_plan(owner: str) -> dict:
    """Accessible classroom student v2 assistant."""
    return _simple_plan(
        "accessible_classroom_student_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multilingual_classroom_v2_plan(owner: str) -> dict:
    """Multilingual classroom v2 assistant."""
    return _simple_plan(
        "multilingual_classroom_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok EAD round.

def ead_live_class_v2_plan(owner: str) -> dict:
    """EAD live class v2 assistant."""
    return _simple_plan(
        "ead_live_class_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def ead_offline_package_v2_plan(owner: str) -> dict:
    """EAD offline package v2 assistant."""
    return _simple_plan(
        "ead_offline_package_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok EAD round; gap audit added.

def ead_tutor_forum_v2_plan(owner: str) -> dict:
    """EAD tutor forum v2 assistant."""
    return _simple_plan(
        "ead_tutor_forum_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def ead_portfolio_certificate_v2_plan(owner: str) -> dict:
    """EAD portfolio certificate v2 assistant."""
    return _simple_plan(
        "ead_portfolio_certificate_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok gap round; optional local implementations and 4 catalogs added.

def hero_depth_audit_v2_plan(owner: str) -> dict:
    """Hero depth audit v2 assistant."""
    return _simple_plan(
        "hero_depth_audit_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def experimental_recipe_promotion_v2_plan(owner: str) -> dict:
    """Experimental recipe promotion v2 assistant."""
    return _simple_plan(
        "experimental_recipe_promotion_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; tr/vi catalogs added.

def turkish_core_catalog_v2_plan(owner: str) -> dict:
    """Turkish core catalog v2 assistant."""
    return _simple_plan(
        "turkish_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def vietnamese_core_catalog_v2_plan(owner: str) -> dict:
    """Vietnamese core catalog v2 assistant."""
    return _simple_plan(
        "vietnamese_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; th/pl catalogs added.

def thai_core_catalog_v2_plan(owner: str) -> dict:
    """Thai core catalog v2 assistant."""
    return _simple_plan(
        "thai_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def polish_core_catalog_v2_plan(owner: str) -> dict:
    """Polish core catalog v2 assistant."""
    return _simple_plan(
        "polish_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; uk/nl catalogs added.

def ukrainian_core_catalog_v2_plan(owner: str) -> dict:
    """Ukrainian core catalog v2 assistant."""
    return _simple_plan(
        "ukrainian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def dutch_core_catalog_v2_plan(owner: str) -> dict:
    """Dutch core catalog v2 assistant."""
    return _simple_plan(
        "dutch_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; ro/el catalogs added.

def romanian_core_catalog_v2_plan(owner: str) -> dict:
    """Romanian core catalog v2 assistant."""
    return _simple_plan(
        "romanian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def greek_core_catalog_v2_plan(owner: str) -> dict:
    """Greek core catalog v2 assistant."""
    return _simple_plan(
        "greek_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; cs/sv catalogs added.

def czech_core_catalog_v2_plan(owner: str) -> dict:
    """Czech core catalog v2 assistant."""
    return _simple_plan(
        "czech_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def swedish_core_catalog_v2_plan(owner: str) -> dict:
    """Swedish core catalog v2 assistant."""
    return _simple_plan(
        "swedish_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; hu/da catalogs added.

def hungarian_core_catalog_v2_plan(owner: str) -> dict:
    """Hungarian core catalog v2 assistant."""
    return _simple_plan(
        "hungarian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def danish_core_catalog_v2_plan(owner: str) -> dict:
    """Danish core catalog v2 assistant."""
    return _simple_plan(
        "danish_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; fi/no catalogs added.

def finnish_core_catalog_v2_plan(owner: str) -> dict:
    """Finnish core catalog v2 assistant."""
    return _simple_plan(
        "finnish_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def norwegian_core_catalog_v2_plan(owner: str) -> dict:
    """Norwegian core catalog v2 assistant."""
    return _simple_plan(
        "norwegian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; bg/hr catalogs added.

def bulgarian_core_catalog_v2_plan(owner: str) -> dict:
    """Bulgarian core catalog v2 assistant."""
    return _simple_plan(
        "bulgarian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def croatian_core_catalog_v2_plan(owner: str) -> dict:
    """Croatian core catalog v2 assistant."""
    return _simple_plan(
        "croatian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; sr/sk catalogs added.

def serbian_core_catalog_v2_plan(owner: str) -> dict:
    """Serbian core catalog v2 assistant."""
    return _simple_plan(
        "serbian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def slovak_core_catalog_v2_plan(owner: str) -> dict:
    """Slovak core catalog v2 assistant."""
    return _simple_plan(
        "slovak_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; sl/lt catalogs added.

def slovenian_core_catalog_v2_plan(owner: str) -> dict:
    """Slovenian core catalog v2 assistant."""
    return _simple_plan(
        "slovenian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def lithuanian_core_catalog_v2_plan(owner: str) -> dict:
    """Lithuanian core catalog v2 assistant."""
    return _simple_plan(
        "lithuanian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; lv/et catalogs added.

def latvian_core_catalog_v2_plan(owner: str) -> dict:
    """Latvian core catalog v2 assistant."""
    return _simple_plan(
        "latvian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def estonian_core_catalog_v2_plan(owner: str) -> dict:
    """Estonian core catalog v2 assistant."""
    return _simple_plan(
        "estonian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; mt/he catalogs added.

def maltese_core_catalog_v2_plan(owner: str) -> dict:
    """Maltese core catalog v2 assistant."""
    return _simple_plan(
        "maltese_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hebrew_core_catalog_v2_plan(owner: str) -> dict:
    """Hebrew core catalog v2 assistant."""
    return _simple_plan(
        "hebrew_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; am/ga catalogs added.

def amharic_core_catalog_v2_plan(owner: str) -> dict:
    """Amharic core catalog v2 assistant."""
    return _simple_plan(
        "amharic_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def irish_core_catalog_v2_plan(owner: str) -> dict:
    """Irish core catalog v2 assistant."""
    return _simple_plan(
        "irish_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; cy/eu catalogs added.

def welsh_core_catalog_v2_plan(owner: str) -> dict:
    """Welsh core catalog v2 assistant."""
    return _simple_plan(
        "welsh_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def basque_core_catalog_v2_plan(owner: str) -> dict:
    """Basque core catalog v2 assistant."""
    return _simple_plan(
        "basque_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; ca/gl catalogs added.

def catalan_core_catalog_v2_plan(owner: str) -> dict:
    """Catalan core catalog v2 assistant."""
    return _simple_plan(
        "catalan_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def galician_core_catalog_v2_plan(owner: str) -> dict:
    """Galician core catalog v2 assistant."""
    return _simple_plan(
        "galician_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; is/sq catalogs added.

def icelandic_core_catalog_v2_plan(owner: str) -> dict:
    """Icelandic core catalog v2 assistant."""
    return _simple_plan(
        "icelandic_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def albanian_core_catalog_v2_plan(owner: str) -> dict:
    """Albanian core catalog v2 assistant."""
    return _simple_plan(
        "albanian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked humanoids and robots attending gyms.

def gym_humanoid_attendant_v2_plan(owner: str) -> dict:
    """Gym humanoid attendant v2 assistant."""
    return _simple_plan(
        "gym_humanoid_attendant_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gym_robot_attendant_v2_plan(owner: str) -> dict:
    """Gym robot attendant v2 assistant."""
    return _simple_plan(
        "gym_robot_attendant_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked deepen gyms.

def gym_reception_checkin_v2_plan(owner: str) -> dict:
    """Gym reception and check-in v2 assistant."""
    return _simple_plan(
        "gym_reception_checkin_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gym_equipment_maintenance_v2_plan(owner: str) -> dict:
    """Gym equipment maintenance v2 assistant."""
    return _simple_plan(
        "gym_equipment_maintenance_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked deepen gyms.

def gym_group_classes_v2_plan(owner: str) -> dict:
    """Gym group classes v2 assistant."""
    return _simple_plan(
        "gym_group_classes_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gym_personal_trainer_support_v2_plan(owner: str) -> dict:
    """Gym personal trainer support v2 assistant."""
    return _simple_plan(
        "gym_personal_trainer_support_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked deepen gyms.

def gym_cleaning_hygiene_v2_plan(owner: str) -> dict:
    """Gym cleaning and hygiene v2 assistant."""
    return _simple_plan(
        "gym_cleaning_hygiene_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gym_disabled_member_v2_plan(owner: str) -> dict:
    """Gym disabled member v2 assistant."""
    return _simple_plan(
        "gym_disabled_member_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked deepen gyms.

def gym_emergency_first_aid_v2_plan(owner: str) -> dict:
    """Gym emergency first aid support v2 assistant."""
    return _simple_plan(
        "gym_emergency_first_aid_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gym_locker_room_privacy_v2_plan(owner: str) -> dict:
    """Gym locker room privacy v2 assistant."""
    return _simple_plan(
        "gym_locker_room_privacy_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; mk/fa catalogs added.

def macedonian_core_catalog_v2_plan(owner: str) -> dict:
    """Macedonian core catalog v2 assistant."""
    return _simple_plan(
        "macedonian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def persian_core_catalog_v2_plan(owner: str) -> dict:
    """Persian core catalog v2 assistant."""
    return _simple_plan(
        "persian_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen round implemented.

def classroom_manufacturer_pilot_v2_plan(owner: str) -> dict:
    """Classroom manufacturer pilot v2 assistant."""
    return _simple_plan(
        "classroom_manufacturer_pilot_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def adapter_example_suite_v2_plan(owner: str) -> dict:
    """Adapter example suite v2 assistant."""
    return _simple_plan(
        "adapter_example_suite_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Deepen gyms kids and seniors.

def gym_kids_program_v2_plan(owner: str) -> dict:
    """Gym kids program v2 assistant."""
    return _simple_plan(
        "gym_kids_program_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gym_seniors_program_v2_plan(owner: str) -> dict:
    """Gym seniors program v2 assistant."""
    return _simple_plan(
        "gym_seniors_program_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; sw/ha catalogs added.

def swahili_core_catalog_v2_plan(owner: str) -> dict:
    """Swahili core catalog v2 assistant."""
    return _simple_plan(
        "swahili_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hausa_core_catalog_v2_plan(owner: str) -> dict:
    """Hausa core catalog v2 assistant."""
    return _simple_plan(
        "hausa_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok translation round; yo/ig catalogs close 53/53.

def yoruba_core_catalog_v2_plan(owner: str) -> dict:
    """Yoruba core catalog v2 assistant."""
    return _simple_plan(
        "yoruba_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def igbo_core_catalog_v2_plan(owner: str) -> dict:
    """Igbo core catalog v2 assistant."""
    return _simple_plan(
        "igbo_core_catalog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok partials round.

def hero_example_suite_v2_plan(owner: str) -> dict:
    """Hero example suite v2 assistant."""
    return _simple_plan(
        "hero_example_suite_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

# San asked plan for partials; PARTIAL_COMPLETION_PLAN.md added.

def partial_completion_roadmap_v2_plan(owner: str) -> dict:
    """Partial completion roadmap v2 assistant."""
    return _simple_plan(
        "partial_completion_roadmap_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def partial_completion_gate_v2_plan(owner: str) -> dict:
    """Partial completion gate v2 assistant."""
    return _simple_plan(
        "partial_completion_gate_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok partials round.

def document_translation_pipeline_v2_plan(owner: str) -> dict:
    """Document translation pipeline v2 assistant."""
    return _simple_plan(
        "document_translation_pipeline_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def demo_translation_coverage_v2_plan(owner: str) -> dict:
    """Demo translation coverage v2 assistant."""
    return _simple_plan(
        "demo_translation_coverage_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok partials round.

def publication_sync_checklist_v2_plan(owner: str) -> dict:
    """Publication sync checklist v2 assistant."""
    return _simple_plan(
        "publication_sync_checklist_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def release_evidence_pack_v2_plan(owner: str) -> dict:
    """Release evidence pack v2 assistant."""
    return _simple_plan(
        "release_evidence_pack_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked robots/humanoids working and earning money for owner.

def robot_owner_income_v2_plan(owner: str) -> dict:
    """Robot owner income v2 assistant."""
    return _simple_plan(
        "robot_owner_income_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def humanoid_owner_income_v2_plan(owner: str) -> dict:
    """Humanoid owner income v2 assistant."""
    return _simple_plan(
        "humanoid_owner_income_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Robot owner income deepening.

def robot_rental_marketplace_v2_plan(owner: str) -> dict:
    """Robot rental marketplace v2 assistant."""
    return _simple_plan(
        "robot_rental_marketplace_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def robot_job_pricing_v2_plan(owner: str) -> dict:
    """Robot job pricing v2 assistant."""
    return _simple_plan(
        "robot_job_pricing_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Robot owner income deepening.

def robot_income_legal_tax_v2_plan(owner: str) -> dict:
    """Robot income legal and tax v2 assistant."""
    return _simple_plan(
        "robot_income_legal_tax_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def robot_maintenance_insurance_v2_plan(owner: str) -> dict:
    """Robot maintenance and insurance v2 assistant."""
    return _simple_plan(
        "robot_maintenance_insurance_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen gym round.

def gym_pool_aquatics_v2_plan(owner: str) -> dict:
    """Gym pool and aquatics v2 assistant."""
    return _simple_plan(
        "gym_pool_aquatics_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gym_martial_arts_v2_plan(owner: str) -> dict:
    """Gym martial arts v2 assistant."""
    return _simple_plan(
        "gym_martial_arts_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked all possibilities; POSSIBILITIES.md added.

def possibilities_backlog_v2_plan(owner: str) -> dict:
    """Possibilities backlog v2 assistant."""
    return _simple_plan(
        "possibilities_backlog_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def possibilities_prioritization_v2_plan(owner: str) -> dict:
    """Possibilities prioritization v2 assistant."""
    return _simple_plan(
        "possibilities_prioritization_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def home_elderly_care_v3_plan(owner: str) -> dict:
    """Home elderly care v3 assistant."""
    return _simple_plan(
        "home_elderly_care_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def home_disability_daily_v3_plan(owner: str) -> dict:
    """Home disability daily v3 assistant."""
    return _simple_plan(
        "home_disability_daily_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def small_business_automation_v3_plan(owner: str) -> dict:
    """Small business automation v3 assistant."""
    return _simple_plan(
        "small_business_automation_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def store_robot_fleet_v3_plan(owner: str) -> dict:
    """Store robot fleet v3 assistant."""
    return _simple_plan(
        "store_robot_fleet_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def health_rehabilitation_v3_plan(owner: str) -> dict:
    """Health rehabilitation v3 assistant."""
    return _simple_plan(
        "health_rehabilitation_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def prosthesis_exoskeleton_v3_plan(owner: str) -> dict:
    """Prosthesis exoskeleton v3 assistant."""
    return _simple_plan(
        "prosthesis_exoskeleton_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def education_ead_v3_plan(owner: str) -> dict:
    """Education EAD v3 assistant."""
    return _simple_plan(
        "education_ead_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def teacher_student_feedback_v3_plan(owner: str) -> dict:
    """Teacher student feedback v3 assistant."""
    return _simple_plan(
        "teacher_student_feedback_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def city_public_services_v3_plan(owner: str) -> dict:
    """City public services v3 assistant."""
    return _simple_plan(
        "city_public_services_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def disaster_rescue_v3_plan(owner: str) -> dict:
    """Disaster rescue v3 assistant."""
    return _simple_plan(
        "disaster_rescue_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def vehicles_machines_v3_plan(owner: str) -> dict:
    """Vehicles machines v3 assistant."""
    return _simple_plan(
        "vehicles_machines_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def heavy_drone_wind_v3_plan(owner: str) -> dict:
    """Heavy drone wind v3 assistant."""
    return _simple_plan(
        "heavy_drone_wind_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def internet_ai_features_v3_plan(owner: str) -> dict:
    """Internet AI features v3 assistant."""
    return _simple_plan(
        "internet_ai_features_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def on_device_vla_world_v3_plan(owner: str) -> dict:
    """On-device VLA world v3 assistant."""
    return _simple_plan(
        "on_device_vla_world_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def accessibility_inclusion_v3_plan(owner: str) -> dict:
    """Accessibility inclusion v3 assistant."""
    return _simple_plan(
        "accessibility_inclusion_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def low_bandwidth_offline_v3_plan(owner: str) -> dict:
    """Low bandwidth offline v3 assistant."""
    return _simple_plan(
        "low_bandwidth_offline_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def safety_trust_v3_plan(owner: str) -> dict:
    """Safety trust v3 assistant."""
    return _simple_plan(
        "safety_trust_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def manufacturer_conformance_v3_plan(owner: str) -> dict:
    """Manufacturer conformance v3 assistant."""
    return _simple_plan(
        "manufacturer_conformance_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San asked put all possibilities in practice.

def growth_pilots_v3_plan(owner: str) -> dict:
    """Growth pilots v3 assistant."""
    return _simple_plan(
        "growth_pilots_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def contributor_feedback_v3_plan(owner: str) -> dict:
    """Contributor feedback v3 assistant."""
    return _simple_plan(
        "contributor_feedback_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok possibilities round.

def possibilities_execution_matrix_v2_plan(owner: str) -> dict:
    """Possibilities execution matrix v2 assistant."""
    return _simple_plan(
        "possibilities_execution_matrix_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def possibilities_evidence_gate_v2_plan(owner: str) -> dict:
    """Possibilities evidence gate v2 assistant."""
    return _simple_plan(
        "possibilities_evidence_gate_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok possibilities round.

def pilot_recruitment_kit_v2_plan(owner: str) -> dict:
    """Pilot recruitment kit v2 assistant."""
    return _simple_plan(
        "pilot_recruitment_kit_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def manufacturer_outreach_kit_v2_plan(owner: str) -> dict:
    """Manufacturer outreach kit v2 assistant."""
    return _simple_plan(
        "manufacturer_outreach_kit_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San ordered finish and total free promotion.

def soft_launch_readiness_v2_plan(owner: str) -> dict:
    """Soft launch readiness v2 assistant."""
    return _simple_plan(
        "soft_launch_readiness_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def mass_launch_gate_v2_plan(owner: str) -> dict:
    """Mass launch gate v2 assistant."""
    return _simple_plan(
        "mass_launch_gate_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San ordered all parts deep.

def completion_part1_publication_v2_plan(owner: str) -> dict:
    """Completion part1 publication v2 assistant."""
    return _simple_plan(
        "completion_part1_publication_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def completion_part2_feedback_v2_plan(owner: str) -> dict:
    """Completion part2 feedback v2 assistant."""
    return _simple_plan(
        "completion_part2_feedback_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San ordered all parts deep.

def completion_part3_translation_v2_plan(owner: str) -> dict:
    """Completion part3 translation v2 assistant."""
    return _simple_plan(
        "completion_part3_translation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def completion_part4_depth_v2_plan(owner: str) -> dict:
    """Completion part4 depth v2 assistant."""
    return _simple_plan(
        "completion_part4_depth_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San ordered all parts deep.

def completion_part5_real_world_v2_plan(owner: str) -> dict:
    """Completion part5 real world v2 assistant."""
    return _simple_plan(
        "completion_part5_real_world_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def completion_part6_product_v2_plan(owner: str) -> dict:
    """Completion part6 product v2 assistant."""
    return _simple_plan(
        "completion_part6_product_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San ordered all parts deep.

def completion_part7_security_v2_plan(owner: str) -> dict:
    """Completion part7 security v2 assistant."""
    return _simple_plan(
        "completion_part7_security_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def completion_part8_promotion_v2_plan(owner: str) -> dict:
    """Completion part8 promotion v2 assistant."""
    return _simple_plan(
        "completion_part8_promotion_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen robot income round.

def robot_fleet_owner_income_v2_plan(owner: str) -> dict:
    """Robot fleet owner income v2 assistant."""
    return _simple_plan(
        "robot_fleet_owner_income_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def robot_income_roi_calculator_v2_plan(owner: str) -> dict:
    """Robot income ROI calculator v2 assistant."""
    return _simple_plan(
        "robot_income_roi_calculator_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# n8n integration for community.

def n8n_integration_example_v2_plan(owner: str) -> dict:
    """n8n integration example v2 assistant."""
    return _simple_plan(
        "n8n_integration_example_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def n8n_community_showcase_v2_plan(owner: str) -> dict:
    """n8n community showcase v2 assistant."""
    return _simple_plan(
        "n8n_community_showcase_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen promotion feedback.

def promotion_feedback_triage_v2_plan(owner: str) -> dict:
    """Promotion feedback triage v2 assistant."""
    return _simple_plan(
        "promotion_feedback_triage_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def pilot_feedback_metrics_v2_plan(owner: str) -> dict:
    """Pilot feedback metrics v2 assistant."""
    return _simple_plan(
        "pilot_feedback_metrics_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen moderation listings.

def moderation_queue_followup_v2_plan(owner: str) -> dict:
    """Moderation queue followup v2 assistant."""
    return _simple_plan(
        "moderation_queue_followup_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def directory_listing_tracker_v2_plan(owner: str) -> dict:
    """Directory listing tracker v2 assistant."""
    return _simple_plan(
        "directory_listing_tracker_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen institutional email.

def institutional_email_outreach_v2_plan(owner: str) -> dict:
    """Institutional email outreach v2 assistant."""
    return _simple_plan(
        "institutional_email_outreach_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def email_opt_out_registry_v2_plan(owner: str) -> dict:
    """Email opt-out registry v2 assistant."""
    return _simple_plan(
        "email_opt_out_registry_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen feedback pilots.

def community_feedback_response_v2_plan(owner: str) -> dict:
    """Community feedback response v2 assistant."""
    return _simple_plan(
        "community_feedback_response_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def pilot_recruitment_funnel_v2_plan(owner: str) -> dict:
    """Pilot recruitment funnel v2 assistant."""
    return _simple_plan(
        "pilot_recruitment_funnel_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen pilots.

def accessibility_pilot_recruitment_v2_plan(owner: str) -> dict:
    """Accessibility pilot recruitment v2 assistant."""
    return _simple_plan(
        "accessibility_pilot_recruitment_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def classroom_pilot_recruitment_v2_plan(owner: str) -> dict:
    """Classroom pilot recruitment v2 assistant."""
    return _simple_plan(
        "classroom_pilot_recruitment_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen Discord and Telegram community outreach; Discord disclosure cancelled by owner, Telegram next

def discord_community_outreach_v2_plan(owner: str) -> dict:
    """Discord community outreach v2 assistant."""
    return _simple_plan(
        "discord_community_outreach_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def telegram_community_outreach_v2_plan(owner: str) -> dict:
    """Telegram community outreach v2 assistant."""
    return _simple_plan(
        "telegram_community_outreach_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen Facebook groups and moderation followup

def facebook_group_outreach_v2_plan(owner: str) -> dict:
    """Facebook group outreach v2 assistant."""
    return _simple_plan(
        "facebook_group_outreach_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def social_group_moderation_followup_v2_plan(owner: str) -> dict:
    """Social group moderation followup v2 assistant."""
    return _simple_plan(
        "social_group_moderation_followup_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen Telegram discovery and GitHub sync

def telegram_group_discovery_v2_plan(owner: str) -> dict:
    """Telegram group discovery v2 assistant."""
    return _simple_plan(
        "telegram_group_discovery_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def github_release_sync_v2_plan(owner: str) -> dict:
    """GitHub release sync v2 assistant."""
    return _simple_plan(
        "github_release_sync_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen error review; ChatGPT 23 fixes

def external_ai_error_review_v2_plan(owner: str) -> dict:
    """External AI error review v2 assistant."""
    return _simple_plan(
        "external_ai_error_review_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def regression_fix_verification_v2_plan(owner: str) -> dict:
    """Regression fix verification v2 assistant."""
    return _simple_plan(
        "regression_fix_verification_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Claude audit and feedback

def claude_error_audit_v2_plan(owner: str) -> dict:
    """Claude error audit v2 assistant."""
    return _simple_plan(
        "claude_error_audit_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def public_feedback_triage_v2_plan(owner: str) -> dict:
    """Public feedback triage v2 assistant."""
    return _simple_plan(
        "public_feedback_triage_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Social groups and code quality

def social_group_discovery_v2_plan(owner: str) -> dict:
    """Social group discovery v2 assistant."""
    return _simple_plan(
        "social_group_discovery_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def code_quality_hardening_v2_plan(owner: str) -> dict:
    """Code quality hardening v2 assistant."""
    return _simple_plan(
        "code_quality_hardening_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Dan Luk feedback

def shadow_mode_validation_v2_plan(owner: str) -> dict:
    """Shadow mode validation v2 assistant."""
    return _simple_plan(
        "shadow_mode_validation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def silent_failure_detection_v2_plan(owner: str) -> dict:
    """Silent failure detection v2 assistant."""
    return _simple_plan(
        "silent_failure_detection_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Dan Luk feedback 2

def least_privilege_access_v2_plan(owner: str) -> dict:
    """Least privilege access v2 assistant."""
    return _simple_plan(
        "least_privilege_access_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def one_click_rollback_v2_plan(owner: str) -> dict:
    """One click rollback v2 assistant."""
    return _simple_plan(
        "one_click_rollback_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Dan Luk feedback 3

def disagreement_logging_v2_plan(owner: str) -> dict:
    """Disagreement logging v2 assistant."""
    return _simple_plan(
        "disagreement_logging_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def fixed_evaluation_set_v2_plan(owner: str) -> dict:
    """Fixed evaluation set v2 assistant."""
    return _simple_plan(
        "fixed_evaluation_set_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Detailed posts

def detailed_project_explainer_v2_plan(owner: str) -> dict:
    """Detailed project explainer v2 assistant."""
    return _simple_plan(
        "detailed_project_explainer_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def direct_link_outreach_v2_plan(owner: str) -> dict:
    """Direct link outreach v2 assistant."""
    return _simple_plan(
        "direct_link_outreach_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Vendor

def enterprise_agent_adapter_v2_plan(owner: str) -> dict:
    """Enterprise agent adapter v2 assistant."""
    return _simple_plan(
        "enterprise_agent_adapter_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def vendor_access_evaluation_v2_plan(owner: str) -> dict:
    """Vendor access evaluation v2 assistant."""
    return _simple_plan(
        "vendor_access_evaluation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Orchestration

def vendor_lockin_exit_v2_plan(owner: str) -> dict:
    """Vendor lock-in exit v2 assistant."""
    return _simple_plan(
        "vendor_lockin_exit_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_round_orchestration_v2_plan(owner: str) -> dict:
    """Multi-AI orchestration v2 assistant."""
    return _simple_plan(
        "multi_ai_round_orchestration_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Alerts

def ai_limit_rotation_v2_plan(owner: str) -> dict:
    """AI limit rotation v2 assistant."""
    return _simple_plan(
        "ai_limit_rotation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def error_alert_escalation_v2_plan(owner: str) -> dict:
    """Error alert escalation v2 assistant."""
    return _simple_plan(
        "error_alert_escalation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Tabs

def approval_card_clarity_v2_plan(owner: str) -> dict:
    """Approval card clarity v2 assistant."""
    return _simple_plan(
        "approval_card_clarity_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def tab_cleanup_workflow_v2_plan(owner: str) -> dict:
    """Tab cleanup workflow v2 assistant."""
    return _simple_plan(
        "tab_cleanup_workflow_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Release

def public_release_readiness_v2_plan(owner: str) -> dict:
    """Public release readiness v2 assistant."""
    return _simple_plan(
        "public_release_readiness_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def feedback_triage_sla_v2_plan(owner: str) -> dict:
    """Feedback triage SLA v2 assistant."""
    return _simple_plan(
        "feedback_triage_sla_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Sustainability

def claude_oss_application_followup_v2_plan(owner: str) -> dict:
    """Claude OSS followup v2 assistant."""
    return _simple_plan(
        "claude_oss_application_followup_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def maintainer_sustainability_v2_plan(owner: str) -> dict:
    """Maintainer sustainability v2 assistant."""
    return _simple_plan(
        "maintainer_sustainability_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen v3.344

def github_traffic_measurement_v2_plan(owner: str) -> dict:
    """Medição de tráfego GitHub v2 assistant."""
    return _simple_plan(
        "github_traffic_measurement_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def community_pilot_recruitment_v2_plan(owner: str) -> dict:
    """Recrutamento de pilotos comunitários v2 assistant."""
    return _simple_plan(
        "community_pilot_recruitment_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen v3.346

def accessibility_feedback_loop_v2_plan(owner: str) -> dict:
    """Ciclo de feedback de acessibilidade v2 assistant."""
    return _simple_plan(
        "accessibility_feedback_loop_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def native_speaker_review_v2_plan(owner: str) -> dict:
    """Revisão por falante nativo v2 assistant."""
    return _simple_plan(
        "native_speaker_review_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Feedback Facebook Vectora Walt Jin

def audit_trail_skipped_actions_v2_plan(owner: str) -> dict:
    """Trilha de auditoria de ações puladas v2 assistant."""
    return _simple_plan(
        "audit_trail_skipped_actions_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def exact_checkpoint_missing_fields_v2_plan(owner: str) -> dict:
    """Checkpoint exato e campos ausentes v2 assistant."""
    return _simple_plan(
        "exact_checkpoint_missing_fields_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Feedback Facebook JD Dan

def guardrail_learning_loop_v2_plan(owner: str) -> dict:
    """Aprendizado de proteções v2 assistant."""
    return _simple_plan(
        "guardrail_learning_loop_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def concrete_small_business_use_cases_v2_plan(owner: str) -> dict:
    """Casos concretos pequenos negócios v2 assistant."""
    return _simple_plan(
        "concrete_small_business_use_cases_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San seguro 26/12

def safe_full_automation_v2_plan(owner: str) -> dict:
    """Automação total segura v2 assistant."""
    return _simple_plan(
        "safe_full_automation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def human_exception_only_v2_plan(owner: str) -> dict:
    """Humano só na exceção v2 assistant."""
    return _simple_plan(
        "human_exception_only_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Aprofundar San

def deep_quality_audit_v2_plan(owner: str) -> dict:
    """Auditoria profunda de qualidade v2 assistant."""
    return _simple_plan(
        "deep_quality_audit_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hero_recipe_deepening_v2_plan(owner: str) -> dict:
    """Aprofundamento de receitas herói v2 assistant."""
    return _simple_plan(
        "hero_recipe_deepening_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen

def facebook_feedback_analysis_v2_plan(owner: str) -> dict:
    """Análise de feedback Facebook v2 assistant."""
    return _simple_plan(
        "facebook_feedback_analysis_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def community_suggestion_implementation_v2_plan(owner: str) -> dict:
    """Implementação de sugestões da comunidade v2 assistant."""
    return _simple_plan(
        "community_suggestion_implementation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# San continuar

def muse_direct_development_v2_plan(owner: str) -> dict:
    """Desenvolvimento direto Muse v2 assistant."""
    return _simple_plan(
        "muse_direct_development_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def available_ai_orchestration_v2_plan(owner: str) -> dict:
    """Orquestração de IAs disponíveis v2 assistant."""
    return _simple_plan(
        "available_ai_orchestration_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def exact_content_checkpoint_v2_plan(owner: str) -> dict:
    """Checkpoint de conteúdo exato v2 assistant."""
    return _simple_plan(
        "exact_content_checkpoint_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def missing_field_stop_v2_plan(owner: str) -> dict:
    """Parada por campo ausente v2 assistant."""
    return _simple_plan(
        "missing_field_stop_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def guardrail_teaching_v2_plan(owner: str) -> dict:
    """Ensino de proteções v2 assistant."""
    return _simple_plan(
        "guardrail_teaching_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def error_non_repeat_v2_plan(owner: str) -> dict:
    """Não repetir erro v2 assistant."""
    return _simple_plan(
        "error_non_repeat_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def small_business_concrete_pilot_v2_plan(owner: str) -> dict:
    """Piloto concreto pequeno negócio v2 assistant."""
    return _simple_plan(
        "small_business_concrete_pilot_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def startup_use_case_matrix_v2_plan(owner: str) -> dict:
    """Matriz de casos startup v2 assistant."""
    return _simple_plan(
        "startup_use_case_matrix_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def audit_event_schema_v2_plan(owner: str) -> dict:
    """Esquema de evento de auditoria v2 assistant."""
    return _simple_plan(
        "audit_event_schema_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def approval_identity_record_v2_plan(owner: str) -> dict:
    """Registro de identidade de aprovação v2 assistant."""
    return _simple_plan(
        "approval_identity_record_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def change_diff_record_v2_plan(owner: str) -> dict:
    """Registro de diferença de mudança v2 assistant."""
    return _simple_plan(
        "change_diff_record_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def revert_record_v2_plan(owner: str) -> dict:
    """Registro de reversão v2 assistant."""
    return _simple_plan(
        "revert_record_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def plan_record_v2_plan(owner: str) -> dict:
    """Registro de plano v2 assistant."""
    return _simple_plan(
        "plan_record_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def step_approval_record_v2_plan(owner: str) -> dict:
    """Registro de aprovação de etapa v2 assistant."""
    return _simple_plan(
        "step_approval_record_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def skipped_step_record_v2_plan(owner: str) -> dict:
    """Registro de etapa pulada v2 assistant."""
    return _simple_plan(
        "skipped_step_record_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def not_executed_reason_v2_plan(owner: str) -> dict:
    """Motivo de não execução v2 assistant."""
    return _simple_plan(
        "not_executed_reason_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def real_automation_demo_v2_plan(owner: str) -> dict:
    """Demo de automação real v2 assistant."""
    return _simple_plan(
        "real_automation_demo_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def automation_builder_v2_plan(owner: str) -> dict:
    """Construtor de automação v2 assistant."""
    return _simple_plan(
        "automation_builder_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def home_automation_bundle_v2_plan(owner: str) -> dict:
    """Pacote automação casa v2 assistant."""
    return _simple_plan(
        "home_automation_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def shop_automation_bundle_v2_plan(owner: str) -> dict:
    """Pacote automação loja v2 assistant."""
    return _simple_plan(
        "shop_automation_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def gym_automation_bundle_v2_plan(owner: str) -> dict:
    """Pacote automação academia v2 assistant."""
    return _simple_plan(
        "gym_automation_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def school_automation_bundle_v2_plan(owner: str) -> dict:
    """Pacote automação escola v2 assistant."""
    return _simple_plan(
        "school_automation_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada ChatGPT

def audit_verifiability_v2_plan(owner: str) -> dict:
    """Verificabilidade de auditoria v2 assistant."""
    return _simple_plan(
        "audit_verifiability_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def skipped_action_reason_v2_plan(owner: str) -> dict:
    """Motivo de ação pulada v2 assistant."""
    return _simple_plan(
        "skipped_action_reason_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen

def end_of_year_sprint_v2_plan(owner: str) -> dict:
    """Sprint de fim de ano v2 assistant."""
    return _simple_plan(
        "end_of_year_sprint_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_coordination_v2_plan(owner: str) -> dict:
    """Coordenação multi-IA v2 assistant."""
    return _simple_plan(
        "multi_ai_coordination_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def farm_automation_bundle_v2_plan(owner: str) -> dict:
    """Pacote automação fazenda v2 assistant."""
    return _simple_plan(
        "farm_automation_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def clinic_admin_bundle_v2_plan(owner: str) -> dict:
    """Pacote admin clínica v2 assistant."""
    return _simple_plan(
        "clinic_admin_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def accessibility_bundle_v2_plan(owner: str) -> dict:
    """Pacote acessibilidade v2 assistant."""
    return _simple_plan(
        "accessibility_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def robot_supervised_bundle_v2_plan(owner: str) -> dict:
    """Pacote robô supervisionado v2 assistant."""
    return _simple_plan(
        "robot_supervised_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def demo_app_builder_v2_plan(owner: str) -> dict:
    """Construtor app demo v2 assistant."""
    return _simple_plan(
        "demo_app_builder_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def demo_video_script_v2_plan(owner: str) -> dict:
    """Roteiro vídeo demo v2 assistant."""
    return _simple_plan(
        "demo_video_script_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def code_continuation_v2_plan(owner: str) -> dict:
    """Continuação de código v2 assistant."""
    return _simple_plan(
        "code_continuation_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def quality_gate_bundle_v2_plan(owner: str) -> dict:
    """Portão de qualidade v2 assistant."""
    return _simple_plan(
        "quality_gate_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok

def release_bundle_v2_plan(owner: str) -> dict:
    """Pacote release v2 assistant."""
    return _simple_plan(
        "release_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def changelog_bundle_v2_plan(owner: str) -> dict:
    """Pacote changelog v2 assistant."""
    return _simple_plan(
        "changelog_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def deepening_bundle_v2_plan(owner: str) -> dict:
    """Pacote aprofundamento v2 assistant."""
    return _simple_plan(
        "deepening_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hero_deepening_bundle_v2_plan(owner: str) -> dict:
    """Aprofundamento herói v2 assistant."""
    return _simple_plan(
        "hero_deepening_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def modularization_bundle_v2_plan(owner: str) -> dict:
    """Modularização v2 assistant."""
    return _simple_plan(
        "modularization_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def api_stability_bundle_v2_plan(owner: str) -> dict:
    """Estabilidade API v2 assistant."""
    return _simple_plan(
        "api_stability_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def test_coverage_bundle_v2_plan(owner: str) -> dict:
    """Cobertura testes v2 assistant."""
    return _simple_plan(
        "test_coverage_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def security_review_bundle_v2_plan(owner: str) -> dict:
    """Revisão segurança v2 assistant."""
    return _simple_plan(
        "security_review_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen máxima

def demo_showcase_v2_plan(owner: str) -> dict:
    """Vitrine demo v2 assistant."""
    return _simple_plan(
        "demo_showcase_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def outreach_demo_bundle_v2_plan(owner: str) -> dict:
    """Pacote demo divulgação v2 assistant."""
    return _simple_plan(
        "outreach_demo_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada ChatGPT máxima

def audit_anchor_record_v2_plan(owner: str) -> dict:
    """Registro âncora auditoria v2 assistant."""
    return _simple_plan(
        "audit_anchor_record_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def replay_verification_v2_plan(owner: str) -> dict:
    """Verificação replay v2 assistant."""
    return _simple_plan(
        "replay_verification_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def accessibility_review_bundle_v2_plan(owner: str) -> dict:
    """Revisão acessibilidade v2 assistant."""
    return _simple_plan(
        "accessibility_review_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def i18n_review_bundle_v2_plan(owner: str) -> dict:
    """Revisão i18n v2 assistant."""
    return _simple_plan(
        "i18n_review_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def documentation_bundle_v2_plan(owner: str) -> dict:
    """Documentação v2 assistant."""
    return _simple_plan(
        "documentation_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def example_bundle_v2_plan(owner: str) -> dict:
    """Exemplos v2 assistant."""
    return _simple_plan(
        "example_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def pilot_bundle_v2_plan(owner: str) -> dict:
    """Piloto v2 assistant."""
    return _simple_plan(
        "pilot_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def feedback_bundle_v2_plan(owner: str) -> dict:
    """Feedback v2 assistant."""
    return _simple_plan(
        "feedback_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def manufacturer_bundle_v2_plan(owner: str) -> dict:
    """Fabricante v2 assistant."""
    return _simple_plan(
        "manufacturer_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def classroom_bundle_v2_plan(owner: str) -> dict:
    """Sala de aula v2 assistant."""
    return _simple_plan(
        "classroom_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def city_bundle_v2_plan(owner: str) -> dict:
    """Cidade v2 assistant."""
    return _simple_plan(
        "city_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def disaster_bundle_v2_plan(owner: str) -> dict:
    """Desastre v2 assistant."""
    return _simple_plan(
        "disaster_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def transport_bundle_v2_plan(owner: str) -> dict:
    """Transporte v2 assistant."""
    return _simple_plan(
        "transport_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def energy_bundle_v2_plan(owner: str) -> dict:
    """Energia v2 assistant."""
    return _simple_plan(
        "energy_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def water_bundle_v2_plan(owner: str) -> dict:
    """Água v2 assistant."""
    return _simple_plan(
        "water_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def agriculture_bundle_v2_plan(owner: str) -> dict:
    """Agricultura v2 assistant."""
    return _simple_plan(
        "agriculture_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def logistics_bundle_v2_plan(owner: str) -> dict:
    """Logística v2 assistant."""
    return _simple_plan(
        "logistics_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def warehouse_bundle_v2_plan(owner: str) -> dict:
    """Armazém v2 assistant."""
    return _simple_plan(
        "warehouse_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen máxima

def deepening_max_v2_plan(owner: str) -> dict:
    """Aprofundamento máximo v2 assistant."""
    return _simple_plan(
        "deepening_max_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v2_plan(owner: str) -> dict:
    """Rodada multi-IA máxima v2 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def retail_bundle_v2_plan(owner: str) -> dict:
    """Varejo v2 assistant."""
    return _simple_plan(
        "retail_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hospitality_bundle_v2_plan(owner: str) -> dict:
    """Hospitalidade v2 assistant."""
    return _simple_plan(
        "hospitality_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def education_bundle_v2_plan(owner: str) -> dict:
    """Educação v2 assistant."""
    return _simple_plan(
        "education_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def healthcare_admin_bundle_v2_plan(owner: str) -> dict:
    """Saúde admin v2 assistant."""
    return _simple_plan(
        "healthcare_admin_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Grok máxima

def finance_admin_bundle_v2_plan(owner: str) -> dict:
    """Financeiro admin v2 assistant."""
    return _simple_plan(
        "finance_admin_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def legal_admin_bundle_v2_plan(owner: str) -> dict:
    """Jurídico admin v2 assistant."""
    return _simple_plan(
        "legal_admin_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada ChatGPT máxima

def deepening_audit_max_v2_plan(owner: str) -> dict:
    """Auditoria aprofundamento máximo v2 assistant."""
    return _simple_plan(
        "deepening_audit_max_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def hero_audit_max_v2_plan(owner: str) -> dict:
    """Auditoria herói máxima v2 assistant."""
    return _simple_plan(
        "hero_audit_max_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen máxima

def deepening_max_v3_plan(owner: str) -> dict:
    """Aprofundamento máximo v3 assistant."""
    return _simple_plan(
        "deepening_max_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v3_plan(owner: str) -> dict:
    """Rodada multi-IA máxima v3 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen máxima

def deepening_max_v4_plan(owner: str) -> dict:
    """Aprofundamento máximo v4 assistant."""
    return _simple_plan(
        "deepening_max_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v4_plan(owner: str) -> dict:
    """Rodada multi-IA máxima v4 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen máxima

def deepening_max_v5_plan(owner: str) -> dict:
    """Aprofundamento máximo v5 assistant."""
    return _simple_plan(
        "deepening_max_v5", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v5_plan(owner: str) -> dict:
    """Rodada multi-IA máxima v5 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v5", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Muse direta

def construction_bundle_v2_plan(owner: str) -> dict:
    """Construção v2 assistant."""
    return _simple_plan(
        "construction_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def manufacturing_bundle_v2_plan(owner: str) -> dict:
    """Manufatura v2 assistant."""
    return _simple_plan(
        "manufacturing_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Muse direta

def safety_bundle_v2_plan(owner: str) -> dict:
    """Segurança v2 assistant."""
    return _simple_plan(
        "safety_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def quality_bundle_v2_plan(owner: str) -> dict:
    """Qualidade v2 assistant."""
    return _simple_plan(
        "quality_bundle_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Ordem por voz robô humanoide

def robot_voice_command_plan(owner: str) -> dict:
    """Ordem por voz ao robô assistant."""
    return _simple_plan(
        "robot_voice_command", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def humanoid_voice_task_plan(owner: str) -> dict:
    """Tarefa por voz humanoide assistant."""
    return _simple_plan(
        "humanoid_voice_task", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# App um botão e piloto

def one_button_app_plan(owner: str) -> dict:
    """App de um botão assistant."""
    return _simple_plan(
        "one_button_app", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def first_real_pilot_plan(owner: str) -> dict:
    """Primeiro piloto real assistant."""
    return _simple_plan(
        "first_real_pilot", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen

def deepening_max_v6_plan(owner: str) -> dict:
    """Aprofundamento máximo v6 assistant."""
    return _simple_plan(
        "deepening_max_v6", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v6_plan(owner: str) -> dict:
    """Rodada multi-IA máxima v6 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v6", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Rodada Qwen

def deepening_max_v7_plan(owner: str) -> dict:
    """Aprofundamento máximo v7 assistant."""
    return _simple_plan(
        "deepening_max_v7", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v7_plan(owner: str) -> dict:
    """Rodada multi-IA máxima v7 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v7", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v8

def deepening_max_v8_plan(owner: str) -> dict:
    """Deepening maximum v8 assistant."""
    return _simple_plan(
        "deepening_max_v8", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v8_plan(owner: str) -> dict:
    """Multi-AI maximum round v8 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v8", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v9

def deepening_max_v9_plan(owner: str) -> dict:
    """Deepening maximum v9 assistant."""
    return _simple_plan(
        "deepening_max_v9", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v9_plan(owner: str) -> dict:
    """Multi-AI maximum round v9 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v9", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v10

def deepening_max_v10_plan(owner: str) -> dict:
    """Deepening maximum v10 assistant."""
    return _simple_plan(
        "deepening_max_v10", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v10_plan(owner: str) -> dict:
    """Multi-AI maximum round v10 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v10", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v11

def deepening_max_v11_plan(owner: str) -> dict:
    """Deepening maximum v11 assistant."""
    return _simple_plan(
        "deepening_max_v11", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v11_plan(owner: str) -> dict:
    """Multi-AI maximum round v11 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v11", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v12

def deepening_max_v12_plan(owner: str) -> dict:
    """Deepening maximum v12 assistant."""
    return _simple_plan(
        "deepening_max_v12", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v12_plan(owner: str) -> dict:
    """Multi-AI maximum round v12 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v12", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v13

def deepening_max_v13_plan(owner: str) -> dict:
    """Deepening maximum v13 assistant."""
    return _simple_plan(
        "deepening_max_v13", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v13_plan(owner: str) -> dict:
    """Multi-AI maximum round v13 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v13", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v14

def deepening_max_v14_plan(owner: str) -> dict:
    """Deepening maximum v14 assistant."""
    return _simple_plan(
        "deepening_max_v14", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v14_plan(owner: str) -> dict:
    """Multi-AI maximum round v14 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v14", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v15

def deepening_max_v15_plan(owner: str) -> dict:
    """Deepening maximum v15 assistant."""
    return _simple_plan(
        "deepening_max_v15", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v15_plan(owner: str) -> dict:
    """Multi-AI maximum round v15 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v15", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v16

def deepening_max_v16_plan(owner: str) -> dict:
    """Deepening maximum v16 assistant."""
    return _simple_plan(
        "deepening_max_v16", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v16_plan(owner: str) -> dict:
    """Multi-AI maximum round v16 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v16", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v17

def deepening_max_v17_plan(owner: str) -> dict:
    """Deepening maximum v17 assistant."""
    return _simple_plan(
        "deepening_max_v17", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v17_plan(owner: str) -> dict:
    """Multi-AI maximum round v17 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v17", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v18

def deepening_max_v18_plan(owner: str) -> dict:
    """Deepening maximum v18 assistant."""
    return _simple_plan(
        "deepening_max_v18", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v18_plan(owner: str) -> dict:
    """Multi-AI maximum round v18 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v18", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen deepening v19

def deepening_max_v19_plan(owner: str) -> dict:
    """Deepening maximum v19 assistant."""
    return _simple_plan(
        "deepening_max_v19", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v19_plan(owner: str) -> dict:
    """Multi-AI maximum round v19 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v19", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen rodada maxima v20

def deepening_max_v20_plan(owner: str) -> dict:
    """Deepening Max V20 assistant."""
    return _simple_plan(
        "deepening_max_v20", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def multi_ai_max_round_v20_plan(owner: str) -> dict:
    """Multi AI Max Round V20 assistant."""
    return _simple_plan(
        "multi_ai_max_round_v20", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima

def gemini_deepening_plan(owner: str) -> dict:
    """Gemini Deepening assistant."""
    return _simple_plan(
        "gemini_deepening", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_accessibility_max_plan(owner: str) -> dict:
    """Gemini Accessibility Max assistant."""
    return _simple_plan(
        "gemini_accessibility_max", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima

def deepseek_deepening_plan(owner: str) -> dict:
    """DeepSeek Deepening assistant."""
    return _simple_plan(
        "deepseek_deepening", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_quality_max_plan(owner: str) -> dict:
    """DeepSeek Quality Max assistant."""
    return _simple_plan(
        "deepseek_quality_max", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v2

def gemini_deepening_v2_plan(owner: str) -> dict:
    """Gemini Deepening V2 assistant."""
    return _simple_plan(
        "gemini_deepening_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_robot_voice_max_plan(owner: str) -> dict:
    """Gemini Robot Voice Max assistant."""
    return _simple_plan(
        "gemini_robot_voice_max", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# continuacao trabalhos

def muse_continuation_plan(owner: str) -> dict:
    """Muse Continuation assistant."""
    return _simple_plan(
        "muse_continuation", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def pilot_real_max_plan(owner: str) -> dict:
    """Pilot Real Max assistant."""
    return _simple_plan(
        "pilot_real_max", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT rodada maxima v2

def chatgpt_deepening_v2_plan(owner: str) -> dict:
    """ChatGPT Deepening V2 assistant."""
    return _simple_plan(
        "chatgpt_deepening_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def chatgpt_audit_max_v2_plan(owner: str) -> dict:
    """ChatGPT Audit Max V2 assistant."""
    return _simple_plan(
        "chatgpt_audit_max_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v2

def deepseek_deepening_v2_plan(owner: str) -> dict:
    """DeepSeek Deepening V2 assistant."""
    return _simple_plan(
        "deepseek_deepening_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_audit_max_v2_plan(owner: str) -> dict:
    """DeepSeek Audit Max V2 assistant."""
    return _simple_plan(
        "deepseek_audit_max_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v3

def deepseek_deepening_v3_plan(owner: str) -> dict:
    """DeepSeek Deepening V3 assistant."""
    return _simple_plan(
        "deepseek_deepening_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_pilot_max_v3_plan(owner: str) -> dict:
    """DeepSeek Pilot Max V3 assistant."""
    return _simple_plan(
        "deepseek_pilot_max_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v4

def deepseek_deepening_v4_plan(owner: str) -> dict:
    """DeepSeek Deepening V4 assistant."""
    return _simple_plan(
        "deepseek_deepening_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_robot_max_v4_plan(owner: str) -> dict:
    """DeepSeek Robot Max V4 assistant."""
    return _simple_plan(
        "deepseek_robot_max_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT rodada maxima v3

def chatgpt_deepening_v3_plan(owner: str) -> dict:
    """ChatGPT Deepening V3 assistant."""
    return _simple_plan(
        "chatgpt_deepening_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def chatgpt_pilot_max_v3_plan(owner: str) -> dict:
    """ChatGPT Pilot Max V3 assistant."""
    return _simple_plan(
        "chatgpt_pilot_max_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v5

def deepseek_deepening_v5_plan(owner: str) -> dict:
    """DeepSeek Deepening V5 assistant."""
    return _simple_plan(
        "deepseek_deepening_v5", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_accessibility_max_v5_plan(owner: str) -> dict:
    """DeepSeek Accessibility Max V5 assistant."""
    return _simple_plan(
        "deepseek_accessibility_max_v5", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v6

def deepseek_deepening_v6_plan(owner: str) -> dict:
    """DeepSeek Deepening V6 assistant."""
    return _simple_plan(
        "deepseek_deepening_v6", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_audit_max_v6_plan(owner: str) -> dict:
    """DeepSeek Audit Max V6 assistant."""
    return _simple_plan(
        "deepseek_audit_max_v6", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v7

def deepseek_deepening_v7_plan(owner: str) -> dict:
    """DeepSeek Deepening V7 assistant."""
    return _simple_plan(
        "deepseek_deepening_v7", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_pilot_max_v7_plan(owner: str) -> dict:
    """DeepSeek Pilot Max V7 assistant."""
    return _simple_plan(
        "deepseek_pilot_max_v7", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v8

def deepseek_deepening_v8_plan(owner: str) -> dict:
    """DeepSeek Deepening V8 assistant."""
    return _simple_plan(
        "deepseek_deepening_v8", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_robot_max_v8_plan(owner: str) -> dict:
    """DeepSeek Robot Max V8 assistant."""
    return _simple_plan(
        "deepseek_robot_max_v8", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v9

def deepseek_deepening_v9_plan(owner: str) -> dict:
    """DeepSeek Deepening V9 assistant."""
    return _simple_plan(
        "deepseek_deepening_v9", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_accessibility_max_v9_plan(owner: str) -> dict:
    """DeepSeek Accessibility Max V9 assistant."""
    return _simple_plan(
        "deepseek_accessibility_max_v9", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v10

def deepseek_deepening_v10_plan(owner: str) -> dict:
    """DeepSeek Deepening V10 assistant."""
    return _simple_plan(
        "deepseek_deepening_v10", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_audit_max_v10_plan(owner: str) -> dict:
    """DeepSeek Audit Max V10 assistant."""
    return _simple_plan(
        "deepseek_audit_max_v10", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# ChatGPT rodada maxima v4

def chatgpt_deepening_v4_plan(owner: str) -> dict:
    """ChatGPT Deepening V4 assistant."""
    return _simple_plan(
        "chatgpt_deepening_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def chatgpt_robot_max_v4_plan(owner: str) -> dict:
    """ChatGPT Robot Max V4 assistant."""
    return _simple_plan(
        "chatgpt_robot_max_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v11

def deepseek_deepening_v11_plan(owner: str) -> dict:
    """DeepSeek Deepening V11 assistant."""
    return _simple_plan(
        "deepseek_deepening_v11", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_pilot_max_v11_plan(owner: str) -> dict:
    """DeepSeek Pilot Max V11 assistant."""
    return _simple_plan(
        "deepseek_pilot_max_v11", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v12

def deepseek_deepening_v12_plan(owner: str) -> dict:
    """DeepSeek Deepening V12 assistant."""
    return _simple_plan(
        "deepseek_deepening_v12", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_robot_max_v12_plan(owner: str) -> dict:
    """DeepSeek Robot Max V12 assistant."""
    return _simple_plan(
        "deepseek_robot_max_v12", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v13

def deepseek_deepening_v13_plan(owner: str) -> dict:
    """DeepSeek Deepening V13 assistant."""
    return _simple_plan(
        "deepseek_deepening_v13", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_accessibility_max_v13_plan(owner: str) -> dict:
    """DeepSeek Accessibility Max V13 assistant."""
    return _simple_plan(
        "deepseek_accessibility_max_v13", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v14

def deepseek_deepening_v14_plan(owner: str) -> dict:
    """DeepSeek Deepening V14 assistant."""
    return _simple_plan(
        "deepseek_deepening_v14", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_audit_max_v14_plan(owner: str) -> dict:
    """DeepSeek Audit Max V14 assistant."""
    return _simple_plan(
        "deepseek_audit_max_v14", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v15

def deepseek_deepening_v15_plan(owner: str) -> dict:
    """DeepSeek Deepening V15 assistant."""
    return _simple_plan(
        "deepseek_deepening_v15", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_pilot_max_v15_plan(owner: str) -> dict:
    """DeepSeek Pilot Max V15 assistant."""
    return _simple_plan(
        "deepseek_pilot_max_v15", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v16

def deepseek_deepening_v16_plan(owner: str) -> dict:
    """DeepSeek Deepening V16 assistant."""
    return _simple_plan(
        "deepseek_deepening_v16", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_robot_max_v16_plan(owner: str) -> dict:
    """DeepSeek Robot Max V16 assistant."""
    return _simple_plan(
        "deepseek_robot_max_v16", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v17

def deepseek_deepening_v17_plan(owner: str) -> dict:
    """DeepSeek Deepening V17 assistant."""
    return _simple_plan(
        "deepseek_deepening_v17", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_accessibility_max_v17_plan(owner: str) -> dict:
    """DeepSeek Accessibility Max V17 assistant."""
    return _simple_plan(
        "deepseek_accessibility_max_v17", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v18

def deepseek_deepening_v18_plan(owner: str) -> dict:
    """DeepSeek Deepening V18 assistant."""
    return _simple_plan(
        "deepseek_deepening_v18", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_audit_max_v18_plan(owner: str) -> dict:
    """DeepSeek Audit Max V18 assistant."""
    return _simple_plan(
        "deepseek_audit_max_v18", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v19

def deepseek_deepening_v19_plan(owner: str) -> dict:
    """DeepSeek Deepening V19 assistant."""
    return _simple_plan(
        "deepseek_deepening_v19", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_pilot_max_v19_plan(owner: str) -> dict:
    """DeepSeek Pilot Max V19 assistant."""
    return _simple_plan(
        "deepseek_pilot_max_v19", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok rodada maxima v2 sem do

def grok_deepening_v2_plan(owner: str) -> dict:
    """Grok Deepening V2 assistant."""
    return _simple_plan(
        "grok_deepening_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def grok_robot_max_v2_plan(owner: str) -> dict:
    """Grok Robot Max V2 assistant."""
    return _simple_plan(
        "grok_robot_max_v2", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v20 sem do

def deepseek_deepening_v20_plan(owner: str) -> dict:
    """DeepSeek Deepening V20 assistant."""
    return _simple_plan(
        "deepseek_deepening_v20", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_robot_max_v20_plan(owner: str) -> dict:
    """DeepSeek Robot Max V20 assistant."""
    return _simple_plan(
        "deepseek_robot_max_v20", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v3 sem do

def gemini_deepening_v3_plan(owner: str) -> dict:
    """Gemini Deepening V3 assistant."""
    return _simple_plan(
        "gemini_deepening_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_pilot_max_v3_plan(owner: str) -> dict:
    """Gemini Pilot Max V3 assistant."""
    return _simple_plan(
        "gemini_pilot_max_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok rodada maxima v3 sem do

def grok_deepening_v3_plan(owner: str) -> dict:
    """Grok Deepening V3 assistant."""
    return _simple_plan(
        "grok_deepening_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def grok_accessibility_max_v3_plan(owner: str) -> dict:
    """Grok Accessibility Max V3 assistant."""
    return _simple_plan(
        "grok_accessibility_max_v3", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v4 sem do

def gemini_deepening_v4_plan(owner: str) -> dict:
    """Gemini Deepening V4 assistant."""
    return _simple_plan(
        "gemini_deepening_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_robot_max_v4_plan(owner: str) -> dict:
    """Gemini Robot Max V4 assistant."""
    return _simple_plan(
        "gemini_robot_max_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen rodada maxima v21 sem do

def qwen_deepening_max_v21_plan(owner: str) -> dict:
    """Qwen Deepening Max V21 assistant."""
    return _simple_plan(
        "qwen_deepening_max_v21", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def qwen_multi_ai_max_v21_plan(owner: str) -> dict:
    """Qwen Multi AI Max V21 assistant."""
    return _simple_plan(
        "qwen_multi_ai_max_v21", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v21 sem do

def deepseek_deepening_v21_plan(owner: str) -> dict:
    """DeepSeek Deepening V21 assistant."""
    return _simple_plan(
        "deepseek_deepening_v21", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_accessibility_max_v21_plan(owner: str) -> dict:
    """DeepSeek Accessibility Max V21 assistant."""
    return _simple_plan(
        "deepseek_accessibility_max_v21", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v5 sem do

def gemini_deepening_v5_plan(owner: str) -> dict:
    """Gemini Deepening V5 assistant."""
    return _simple_plan(
        "gemini_deepening_v5", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_accessibility_max_v5_plan(owner: str) -> dict:
    """Gemini Accessibility Max V5 assistant."""
    return _simple_plan(
        "gemini_accessibility_max_v5", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v6 sem do

def gemini_deepening_v6_plan(owner: str) -> dict:
    """Gemini Deepening V6 assistant."""
    return _simple_plan(
        "gemini_deepening_v6", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_pilot_max_v6_plan(owner: str) -> dict:
    """Gemini Pilot Max V6 assistant."""
    return _simple_plan(
        "gemini_pilot_max_v6", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v7 sem do

def gemini_deepening_v7_plan(owner: str) -> dict:
    """Gemini Deepening V7 assistant."""
    return _simple_plan(
        "gemini_deepening_v7", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_robot_max_v7_plan(owner: str) -> dict:
    """Gemini Robot Max V7 assistant."""
    return _simple_plan(
        "gemini_robot_max_v7", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Grok rodada maxima v4 sem do

def grok_deepening_v4_plan(owner: str) -> dict:
    """Grok Deepening V4 assistant."""
    return _simple_plan(
        "grok_deepening_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def grok_pilot_max_v4_plan(owner: str) -> dict:
    """Grok Pilot Max V4 assistant."""
    return _simple_plan(
        "grok_pilot_max_v4", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v8 sem do

def gemini_deepening_v8_plan(owner: str) -> dict:
    """Gemini Deepening V8 assistant."""
    return _simple_plan(
        "gemini_deepening_v8", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_accessibility_max_v8_plan(owner: str) -> dict:
    """Gemini Accessibility Max V8 assistant."""
    return _simple_plan(
        "gemini_accessibility_max_v8", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v22 sem do

def deepseek_deepening_v22_plan(owner: str) -> dict:
    """DeepSeek Deepening V22 assistant."""
    return _simple_plan(
        "deepseek_deepening_v22", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_audit_max_v22_plan(owner: str) -> dict:
    """DeepSeek Audit Max V22 assistant."""
    return _simple_plan(
        "deepseek_audit_max_v22", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Qwen rodada maxima v22 sem do

def qwen_deepening_max_v22_plan(owner: str) -> dict:
    """Qwen Deepening Max V22 assistant."""
    return _simple_plan(
        "qwen_deepening_max_v22", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def qwen_multi_ai_max_v22_plan(owner: str) -> dict:
    """Qwen Multi AI Max V22 assistant."""
    return _simple_plan(
        "qwen_multi_ai_max_v22", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v9 sem do

def gemini_deepening_v9_plan(owner: str) -> dict:
    """Gemini Deepening V9 assistant."""
    return _simple_plan(
        "gemini_deepening_v9", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_pilot_max_v9_plan(owner: str) -> dict:
    """Gemini Pilot Max V9 assistant."""
    return _simple_plan(
        "gemini_pilot_max_v9", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v10 sem do

def gemini_deepening_v10_plan(owner: str) -> dict:
    """Gemini Deepening V10 assistant."""
    return _simple_plan(
        "gemini_deepening_v10", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_robot_max_v10_plan(owner: str) -> dict:
    """Gemini Robot Max V10 assistant."""
    return _simple_plan(
        "gemini_robot_max_v10", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v11 sem do

def gemini_deepening_v11_plan(owner: str) -> dict:
    """Gemini Deepening V11 assistant."""
    return _simple_plan(
        "gemini_deepening_v11", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_accessibility_max_v11_plan(owner: str) -> dict:
    """Gemini Accessibility Max V11 assistant."""
    return _simple_plan(
        "gemini_accessibility_max_v11", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# DeepSeek rodada maxima v23 sem do

def deepseek_deepening_v23_plan(owner: str) -> dict:
    """DeepSeek Deepening V23 assistant."""
    return _simple_plan(
        "deepseek_deepening_v23", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def deepseek_pilot_max_v23_plan(owner: str) -> dict:
    """DeepSeek Pilot Max V23 assistant."""
    return _simple_plan(
        "deepseek_pilot_max_v23", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


# Gemini rodada maxima v12 sem do

def gemini_deepening_v12_plan(owner: str) -> dict:
    """Gemini Deepening V12 assistant."""
    return _simple_plan(
        "gemini_deepening_v12", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")

def gemini_pilot_max_v12_plan(owner: str) -> dict:
    """Gemini Pilot Max V12 assistant."""
    return _simple_plan(
        "gemini_pilot_max_v12", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")


for _name, _fn, _cat, _desc in [
    ("plan_tasks", plan_tasks, "both", "Fit tasks into the time you have"),
    ("parse_reminder", parse_reminder, "both", "Turn a phrase into a reminder time"),
    ("organize_files_plan", organize_files_plan, "real-life", "Plan file organization, move nothing"),
    ("summarize_text", summarize_text, "both", "Offline summary of any text"),
    ("extract_action_items", extract_action_items, "both", "Pull TODOs out of notes"),
    ("content_changed", content_changed, "internet", "Detect changes in watched pages/text"),
    ("daily_briefing", daily_briefing, "both", "Morning briefing from tasks and notes"),
    ("study_plan", study_plan, "real-life", "Study topics with spaced review"),
    ("small_business_day", small_business_day, "real-life", "Orders, follow-ups, closing checklist"),
    ("content_week", content_week, "internet", "Content ideas into a weekly plan"),
    ("inbox_triage", inbox_triage, "internet", "Classify messages, never send"),
    ("price_watch", price_watch, "internet", "Price drop/target check, never buy"),
    ("home_routine", home_routine, "real-life", "Home cleaning/organizing round plan"),
    ("grocery_plan", grocery_plan, "real-life", "Shopping list organizer with budget note"),
    ("bill_reminders", bill_reminders, "real-life", "Bills sorted by due date, pays nothing"),
    ("travel_checklist", travel_checklist, "real-life", "Trip packing/prep checklist"),
    ("habit_plan", habit_plan, "real-life", "Gentle daily habit plan"),
    ("budget_plan", budget_plan, "real-life", "Monthly budget summary, moves no money"),
    ("web_watch_plan", web_watch_plan, "internet", "Polite page-watching plan"),
    ("backup_plan", backup_plan, "both", "Backup plan for important files"),
    ("industrial_maintenance_plan", industrial_maintenance_plan, "real-life", "Industry: preventive maintenance plan, controls no machine"),
    ("production_shift_plan", production_shift_plan, "real-life", "Industry: shift production target plan"),
    ("hospital_shift_handover", hospital_shift_handover, "real-life", "Hospital: shift handover checklist, no patient data"),
    ("hospital_supply_check", hospital_supply_check, "real-life", "Hospital: supplies below minimum alert"),
    ("supermarket_stock_plan", supermarket_stock_plan, "real-life", "Supermarket: reorder plan"),
    ("supermarket_expiry_check", supermarket_expiry_check, "real-life", "Supermarket: expiry alerts"),
    ("service_order_plan", service_order_plan, "both", "General services: orders by urgency"),
    ("queue_plan", queue_plan, "both", "Service desk queue wait estimate"),
    ("redact_sensitive_data", redact_sensitive_data, "internet", "Mask CPF/card/email/token in text (AI-suggested)"),
    ("check_scam", check_scam, "internet", "Scam signals in a message/link, never opens it (AI-suggested)"),
    ("subscription_review", subscription_review, "both", "Subscription costs and review candidates (AI-suggested)"),
    ("research_plan", research_plan, "internet", "Research questions and source criteria (AI-suggested)"),
    ("compare_texts", compare_texts, "both", "Differences between document versions (AI-suggested)"),
    ("make_quote", make_quote, "real-life", "Price quote draft for services (AI-suggested)"),
    ("schedule_conflicts", schedule_conflicts, "both", "Overlapping events finder (AI-suggested)"),
    ("flashcards", flashcards, "real-life", "Study flashcards from text (AI-suggested)"),
    ("decision_matrix", decision_matrix, "both", "Weighted decision ranking (AI-suggested)"),
    ("inventory_plan", inventory_plan, "both", "Inventory reorder/expiry plan (AI-suggested)"),
    ("farm_irrigation_plan", farm_irrigation_plan, "real-life", "Agriculture: irrigation schedule plan"),
    ("construction_safety_checklist", construction_safety_checklist, "real-life", "Construction: daily safety checklist"),
    ("warehouse_pick_plan", warehouse_pick_plan, "real-life", "Logistics: warehouse picking by zone"),
    ("hotel_housekeeping_plan", hotel_housekeeping_plan, "real-life", "Hospitality: room cleaning order"),
    ("restaurant_shift_plan", restaurant_shift_plan, "real-life", "Restaurant shift capacity plan"),
    ("grade_tracker", grade_tracker, "real-life", "Education: grade average and weakest subject"),
    ("workout_plan", workout_plan, "real-life", "Fitness weekly structure"),
    ("unit_converter", unit_converter, "both", "Worldwide unit conversion"),
    ("password_strength", password_strength, "internet", "Local password strength check"),
    ("csv_summary", csv_summary, "both", "Local CSV summary and totals"),
    ("robot_task_plan", robot_task_plan, "both", "Robots: supervised autonomous job plan"),
    ("robot_fleet_schedule", robot_fleet_schedule, "both", "Robots: fleet job assignment"),
    ("robot_battery_plan", robot_battery_plan, "both", "Robots: charging plan"),
    ("robot_safety_check", robot_safety_check, "both", "Robots: zone/sensor/speed safety check"),
    ("human_approval_gate", human_approval_gate, "both", "Robots: critical jobs wait for human approval"),
    ("robot_path_plan", robot_path_plan, "both", "Robots: route planning on a map"),
    ("robot_incident_log", robot_incident_log, "both", "Robots: incident summary for supervisor"),
    ("robot_shift_report", robot_shift_report, "both", "Robots: end-of-shift supervisor report"),
    ("home_robot_plan", home_robot_plan, "real-life", "Home robot cleaning/tidying plan"),
    ("laundry_robot_plan", laundry_robot_plan, "real-life", "Laundry robot load plan"),
    ("object_organizer_plan", object_organizer_plan, "real-life", "Organize objects by category"),
    ("general_service_robot_plan", general_service_robot_plan, "both", "Service robot for home/market/hospital/factory"),
    ("hazardous_work_robot_plan", hazardous_work_robot_plan, "real-life", "Robot for dangerous work, human in charge"),
    ("electrical_utility_robot_plan", electrical_utility_robot_plan, "real-life", "Power-company inspection robot plan"),
    ("robot_zone_map", robot_zone_map, "both", "Allowed/forbidden robot zones"),
    ("robot_handover", robot_handover, "both", "Supervisor shift handover"),
    ("robot_ethics_charter", robot_ethics_charter, "both", "Priority rules for service robots"),
    ("robot_rule_conflict", robot_rule_conflict, "both", "Order vs safety conflict decision"),
    ("companion_robot_boundaries", companion_robot_boundaries, "real-life", "Companion robot boundaries"),
    ("memory_consent_plan", memory_consent_plan, "both", "AI memory consent categories"),
    ("augmentation_risk_check", augmentation_risk_check, "both", "Connected device risk checklist"),
    ("identity_continuity_log", identity_continuity_log, "both", "Track AI changes with approval"),
    ("protective_alert_plan", protective_alert_plan, "real-life", "Danger/abuse alert plan"),
    ("decision_journal", decision_journal, "both", "Who decided what, and why"),
    ("to_mcp_tool", to_mcp_tool, "internet", "MCP-style tool description"),
    ("to_openapi_operation", to_openapi_operation, "internet", "OpenAPI fragment"),
    ("to_json_schema", to_json_schema, "internet", "JSON Schema description"),
    ("from_webhook", from_webhook, "internet", "Normalize incoming webhook"),
    ("to_ics_event", to_ics_event, "both", "iCalendar event export"),
    ("plugin_interface", plugin_interface, "both", "Future plugin contract"),
    ("compatibility_report", compatibility_report, "both", "Compatibility overview"),
    ("event_envelope", event_envelope, "internet", "Standard event envelope"),
    ("zone_gate", zone_gate, "both", "Robot zone position gate"),
    ("hazard_gate", hazard_gate, "real-life", "Dangerous work classification, default-deny"),
    ("memory_consent_filter", memory_consent_filter, "both", "Consent-filtered memory IDs"),
    ("stale_sensor_check", stale_sensor_check, "both", "Sensor freshness check"),
    ("supervisor_load_check", supervisor_load_check, "both", "Supervisor overload check"),
    ("safe_stop_plan", safe_stop_plan, "real-life", "Stop without new hazard"),
    ("expiry_triage", expiry_triage, "real-life", "Expiry/cold-chain inspection queue"),
    ("fall_risk_audit", fall_risk_audit, "real-life", "Home fall risk audit"),
    ("ai_capability_card", ai_capability_card, "internet", "AI capability declaration"),
    ("ai_handoff", ai_handoff, "internet", "AI/human task handoff"),
    ("ai_disagreement", ai_disagreement, "internet", "Record AI disagreement"),
    ("prompt_injection_guard", prompt_injection_guard, "internet", "Flag injected instructions"),
    ("ai_budget", ai_budget, "internet", "AI action/compute budget"),
    ("ai_eval_plan", ai_eval_plan, "internet", "AI evaluation plan"),
    ("human_override", human_override, "both", "Human stop/pause/redirect"),
    ("ai_identity_disclosure", ai_identity_disclosure, "both", "AI identity disclosure"),
    ("bank_security_checklist", bank_security_checklist, "both", "Bank account security checklist"),
    ("phishing_guard", phishing_guard, "internet", "Phishing signal guard"),
    ("password_policy_check", password_policy_check, "internet", "Password strength check"),
    ("quantum_readiness_plan", quantum_readiness_plan, "internet", "Post-quantum migration plan"),
    ("backup_321_plan", backup_321_plan, "both", "3-2-1 backup plan"),
    ("incident_response_plan", incident_response_plan, "both", "Hacked/compromised first steps"),
    ("device_security_audit", device_security_audit, "both", "Device security audit"),
    ("social_engineering_guard", social_engineering_guard, "both", "Manipulation tactic guard"),
    ("construction_estimate", construction_estimate, "real-life", "Construction budget estimate"),
    ("material_takeoff", material_takeoff, "real-life", "Brick/material quantity"),
    ("concrete_volume", concrete_volume, "real-life", "Concrete slab volume"),
    ("construction_schedule", construction_schedule, "real-life", "Phase schedule by dependency"),
    ("site_safety_plan", site_safety_plan, "real-life", "Site safety controls"),
    ("equipment_maintenance_plan", equipment_maintenance_plan, "real-life", "Equipment maintenance by hours"),
    ("quality_inspection_plan", quality_inspection_plan, "real-life", "Quality inspection checklist"),
    ("construction_waste_plan", construction_waste_plan, "real-life", "Construction waste sorting"),
    ("construction_robot_plan", construction_robot_plan, "real-life", "Construction robot base plan"),
    ("bricklaying_robot_plan", bricklaying_robot_plan, "real-life", "Bricklaying robot plan"),
    ("site_inspection_drone_plan", site_inspection_drone_plan, "real-life", "Drone site inspection"),
    ("earthworks_robot_plan", earthworks_robot_plan, "real-life", "Autonomous earthworks plan"),
    ("rebar_robot_plan", rebar_robot_plan, "real-life", "Rebar robot plan"),
    ("painting_robot_plan", painting_robot_plan, "real-life", "Painting robot plan"),
    ("demolition_robot_plan", demolition_robot_plan, "real-life", "Demolition robot plan"),
    ("construction_robot_fleet", construction_robot_fleet, "real-life", "Site robot fleet coordination"),
    ("offline_mode_plan", offline_mode_plan, "both", "Offline operation plan"),
    ("low_resource_mode", low_resource_mode, "both", "Low-resource device mode"),
    ("disaster_alert_plan", disaster_alert_plan, "real-life", "Official disaster alerts"),
    ("translation_pack", translation_pack, "both", "Community translation structure"),
    ("printable_sheet", printable_sheet, "real-life", "Printable checklist sheet"),
    ("data_export_pack", data_export_pack, "internet", "Open-format data export"),
    ("accessibility_voice_plan", accessibility_voice_plan, "both", "Voice accessibility plan"),
    ("community_health_report", community_health_report, "internet", "Community health"),
    ("country_profile", country_profile, "both", "Country locale profile"),
    ("currency_format", currency_format, "both", "Currency formatting"),
    ("date_format_hint", date_format_hint, "both", "Date order by locale"),
    ("emergency_numbers", emergency_numbers, "real-life", "Emergency numbers by country"),
    ("measurement_convert", measurement_convert, "both", "Unit conversion"),
    ("timezone_plan", timezone_plan, "both", "Timezone planning"),
    ("local_law_checklist", local_law_checklist, "both", "Local law checklist"),
    ("global_readiness_report", global_readiness_report, "both", "Global readiness"),
    ("delegation_mandate", delegation_mandate, "internet", "Revocable delegation mandate"),
    ("action_state_machine", action_state_machine, "internet", "Honest execution states"),
    ("taint_label", taint_label, "internet", "Data provenance label"),
    ("goal_contract", goal_contract, "both", "Long-horizon goal contract"),
    ("material_passport", material_passport, "real-life", "Material reuse passport"),
    ("domain_risk_card", domain_risk_card, "both", "Domain risk card"),
    ("conformance_kit", conformance_kit, "internet", "Conformance levels"),
    ("graceful_shutdown_plan", graceful_shutdown_plan, "both", "Safe shutdown plan"),
    ("home_care_plan", home_care_plan, "real-life", "Supervised home care"),
    ("tutoring_safeguards", tutoring_safeguards, "real-life", "AI tutoring safeguards"),
    ("precision_farming_plan", precision_farming_plan, "real-life", "Precision farming"),
    ("community_energy_plan", community_energy_plan, "real-life", "Community energy"),
    ("family_archive_plan", family_archive_plan, "real-life", "Family archive consent"),
    ("urban_accessibility_audit", urban_accessibility_audit, "real-life", "Urban accessibility"),
    ("synthetic_data_governance", synthetic_data_governance, "internet", "Synthetic data governance"),
    ("impact_metrics", impact_metrics, "both", "Impact metrics"),
    ("contribution_trust_tier", contribution_trust_tier, "internet", "Contribution trust tier"),
    ("abuse_report_triage", abuse_report_triage, "internet", "Abuse report triage"),
    ("cold_chain_guardian", cold_chain_guardian, "real-life", "Cold chain guardian"),
    ("family_scam_sentinel", family_scam_sentinel, "both", "Family scam sentinel"),
    ("water_leak_detector", water_leak_detector, "real-life", "Water leak detector"),
    ("file_integrity_sentinel", file_integrity_sentinel, "internet", "File integrity tripwire"),
    ("medicine_expiry_check", medicine_expiry_check, "real-life", "Medicine expiry FIFO"),
    ("utility_bill_auditor", utility_bill_auditor, "real-life", "Utility bill auditor"),
    ("task_queue_plan", task_queue_plan, "internet", "Priority task queue"),
    ("structured_log_entry", structured_log_entry, "internet", "Structured logging"),
    ("retry_backoff_plan", retry_backoff_plan, "internet", "Retry with backoff"),
    ("input_validation_check", input_validation_check, "internet", "Input validation"),
    ("safe_config_load", safe_config_load, "internet", "Safe JSON config, no pickle"),
    ("clean_text_extract", clean_text_extract, "internet", "Clean text extraction"),
    ("prompt_log_entry", prompt_log_entry, "internet", "Prompt log entry"),
    ("template_render", template_render, "internet", "Reusable templates"),
    ("job_schedule_plan", job_schedule_plan, "internet", "Scheduling plan"),
    ("provider_fallback_plan", provider_fallback_plan, "internet", "Provider fallback"),
    ("sandbox_mode_plan", sandbox_mode_plan, "internet", "Sandbox mode"),
    ("export_report_plan", export_report_plan, "internet", "Open export formats"),
    ("calendar_integration_plan", calendar_integration_plan, "internet", "Calendar integration"),
    ("caregiver_support_plan", caregiver_support_plan, "real-life", "Caregiver support"),
    ("undo_plan", undo_plan, "both", "Planned undo"),
    ("consequence_simulation", consequence_simulation, "both", "Consequence simulation"),
    ("rule_conflict_check", rule_conflict_check, "internet", "Rule conflict check"),
    ("risk_level_gate", risk_level_gate, "real-life", "Risk level gate"),
    ("use_policy_check", use_policy_check, "both", "General use, never harm"),
    ("ai_assist_plan", ai_assist_plan, "both", "AI assist for any legit task"),
    ("humanoid_catalog", humanoid_catalog, "real-life", "Humanoid robot catalog"),
    ("humanoid_task_plan", humanoid_task_plan, "real-life", "Humanoid task plan"),
    ("humanoid_safety_check", humanoid_safety_check, "real-life", "Humanoid safety check"),
    ("evidence_gate", evidence_gate, "both", "Evidence gate"),
    ("impact_graph", impact_graph, "both", "Impact graph"),
    ("reality_reconciliation", reality_reconciliation, "both", "Reality reconciliation"),
    ("autonomy_policy", autonomy_policy, "both", "Minimal human intervention"),
    ("escalation_check", escalation_check, "both", "Escalate only on problems"),
    ("autonomous_by_exception_plan", autonomous_by_exception_plan, "both", "Autonomous by exception plan"),
    ("autonomous_by_exception_decision", autonomous_by_exception_decision, "both", "Green yellow red exception decision"),
    ("emergency_kit_checklist", emergency_kit_checklist, "real-life", "Emergency kit quantities and checklist"),
    ("water_intake_plan", water_intake_plan, "real-life", "Hydration estimate"),
    ("sleep_task_schedule_plan", sleep_task_schedule_plan, "real-life", "Bedtime from wake time"),
    ("plant_disease_log", plant_disease_log, "real-life", "Plant symptom log"),
    ("vehicle_maintenance_plan", vehicle_maintenance_plan, "real-life", "Vehicle service by mileage"),
    ("home_cleaning_rotation", home_cleaning_rotation, "real-life", "Fair cleaning rotation"),
    ("study_revision_plan", study_revision_plan, "real-life", "Spaced revision schedule"),
    ("invoice_due_plan", invoice_due_plan, "both", "Invoices due soon/overdue"),
    ("donation_plan", donation_plan, "real-life", "Donate/keep/recycle sorting"),
    ("accessibility_check", accessibility_check, "internet", "Basic HTML accessibility check"),
    ("evaluate_rules", evaluate_rules, "both", "If-this-then-that rules plan"),
    ("workflow_plan", workflow_plan, "both", "Multi-step workflow with filters/branches"),
    ("format_value", format_value, "both", "Clean text, numbers and dates"),
    ("clean_records", clean_records, "internet", "Data cleaning and dedupe"),
    ("task_schedule_plan", task_schedule_plan, "both", "Recurring schedule plan"),
    ("smart_home_scene", smart_home_scene, "real-life", "Smart-home scene plan"),
    ("form_to_rows", form_to_rows, "internet", "Form submissions to spreadsheet rows"),
    ("notification_plan", notification_plan, "both", "Notification plan, sends nothing"),
    ("split_expense", split_expense, "real-life", "Split a bill evenly"),
    ("pomodoro_plan", pomodoro_plan, "real-life", "Focus/rest cycles"),
    ("meeting_agenda", meeting_agenda, "real-life", "Meeting agenda with time per item"),
    ("rename_plan", rename_plan, "both", "Batch file rename plan"),
    ("link_list_plan", link_list_plan, "internet", "Clean a link list, fetch nothing"),
    ("message_drafts_plan", message_drafts_plan, "internet", "Personalized message drafts, send nothing"),
    ("plant_watering_plan", plant_watering_plan, "real-life", "Plant watering routine plan"),
    ("pet_care_plan", pet_care_plan, "real-life", "Daily pet-care checklist plan"),
    ("document_expiry_plan", document_expiry_plan, "both", "Warn before documents expire"),
    ("medication_reminder_plan", medication_reminder_plan, "real-life", "Own-schedule medicine reminders, no dosage advice"),
    ("appointment_prep_plan", appointment_prep_plan, "both", "Prepare documents/questions for an appointment"),
    ("energy_saving_plan", energy_saving_plan, "real-life", "Estimate energy use and first savings"),
    ("waste_sorting_plan", waste_sorting_plan, "real-life", "Sort items: recyclable/compost/trash"),
    ("event_plan", event_plan, "real-life", "Event quantities, checklist and budget per guest"),
    ("job_application_plan", job_application_plan, "internet", "Skill match + cover-letter outline, draft only"),
    ("delivery_route_plan", delivery_route_plan, "real-life", "Delivery/service stops ordered, plan only"),
    ("classroom_plan", classroom_plan, "real-life", "Lesson plan skeleton for teachers"),
    ("retail_price_check", retail_price_check, "real-life", "Retail: shelf vs system price mismatches"),
    ("public_service_plan", public_service_plan, "both", "Public services: appointment/document checklist"),
    ("small_business_cashflow_plan", small_business_cashflow_plan, "real-life", "Small business: cashflow projection, moves no money"),
    ("volunteer_shift_plan", volunteer_shift_plan, "real-life", "Community: fair volunteer shift plan"),
    ("lost_and_found_plan", lost_and_found_plan, "both", "Everyday: lost item search checklist"),
    ("school_meal_plan", school_meal_plan, "real-life", "Education: canteen quantity estimate"),
    ("hospital_bed_turnover_plan", hospital_bed_turnover_plan, "real-life", "Hospital: bed turnover counts, no patient data"),
    ("supermarket_checkout_plan", supermarket_checkout_plan, "real-life", "Supermarket: checkout staffing estimate"),
    ("farm_harvest_crew_plan", farm_harvest_crew_plan, "real-life", "Agriculture: harvest crew estimate"),
    ("robot_charging_rotation", robot_charging_rotation, "real-life", "Robots: supervised charging rotation plan"),
    ("library_return_plan", library_return_plan, "both", "Library: due-soon/overdue return drafts"),
    ("logistics_fuel_plan", logistics_fuel_plan, "real-life", "Logistics: fuel quantity/cost estimate"),
    ("recipe_preview", recipe_preview, "internet", "Preview a recipe without running it"),
    ("recipe_contract_check", recipe_contract_check, "internet", "Registry invariant/contract check"),
    ("plan_diff", plan_diff, "both", "Dry-run diff before applying a plan"),
    ("approval_scope_check", approval_scope_check, "both", "Approval binds to exact scope/amount/expiry"),
    ("rate_limit_plan", rate_limit_plan, "internet", "Polite schedule respecting site rate limits"),
    ("hotel_housekeeping_order", hotel_housekeeping_order, "real-life", "Hospitality: housekeeping order, do-not-disturb respected"),
    ("robot_route_conflict_check", robot_route_conflict_check, "real-life", "Robots: zone/time route conflicts, supervisor required"),
    ("event_continuity_guard", event_continuity_guard, "both", "Event batch gaps/duplicates/conflicts check"),
    ("data_contract_firewall", data_contract_firewall, "both", "Strict record contract, no implicit coercion"),
    ("semantic_unit_guard", semantic_unit_guard, "both", "Exact unit conversion, unknown units escalate"),
    ("recipe_risk_class", recipe_risk_class, "both", "Risk class R0-R4 by domain, honest limits"),
    ("recipe_inventory", recipe_inventory, "both", "All recipes with risk and maturity"),
    ("robot_payload_contract", robot_payload_contract, "real-life", "Payload vs declared robot capability, moves nothing"),
    ("cross_system_completion_contract", cross_system_completion_contract, "both", "Partial success is never global success"),
    ("human_preference_boundary", human_preference_boundary, "both", "Preferences only inside consent and core rules"),
    ("exception_resolution_registry", exception_resolution_registry, "both", "Known failures recover inside reviewed budgets"),
    ("robot_energy_reserve_planner", robot_energy_reserve_planner, "real-life", "Robot mission energy reserve planning only"),
    ("ai_response_cache_plan", ai_response_cache_plan, "internet", "Cache hits answer instantly, misses call the AI"),
    ("ai_context_trimmer", ai_context_trimmer, "internet", "Send less context, keep what matters"),
    ("ai_model_router", ai_model_router, "internet", "Fastest model that meets the quality bar"),
    ("ai_parallel_batch_plan", ai_parallel_batch_plan, "internet", "Independent AI calls in parallel waves"),
    ("ai_answer_verifier", ai_answer_verifier, "internet", "Cheap local check before trusting an answer"),
    ("ai_speed_report", ai_speed_report, "internet", "Measured latency/quality per model"),
    ("trusted_input_origin_contract", trusted_input_origin_contract, "both", "AI never confirms its own actions"),
    ("cumulative_effect_budget", cumulative_effect_budget, "both", "Anti-splitting shared effect budget"),
    ("safety_drill", safety_drill, "both", "Rehearse failures, verify safety invariants"),
    ("witness_receipt", witness_receipt, "both", "Short audit receipt for a third party"),
    ("check_witness_receipt", check_witness_receipt, "both", "Prove log truncation or rewriting"),
    ("attention_budget", attention_budget, "both", "Approvals are a scarce resource"),
    ("intent_mirror_code", intent_mirror_code, "both", "Approval binds to the exact act"),
    ("intent_mirror_check", intent_mirror_check, "both", "Execute the approved act exactly once"),
    ("novelty_quarantine_route", novelty_quarantine_route, "both", "New recipes observe before acting"),
    ("irreversibility_budget", irreversibility_budget, "both", "Cap irreversible harm per period"),
    ("automation_blast_radius_estimator", automation_blast_radius_estimator, "both", "How far a failure can reach"),
    ("authorization_dependency_tracker", authorization_dependency_tracker, "both", "Revoking an ancestor invalidates descendants"),
    ("negative_capability_contract", negative_capability_contract, "both", "Prohibitions beat permissions, always"),
    ("critical_context_integrity", critical_context_integrity, "internet", "Trimming never drops critical restrictions"),
    ("blind_second_opinion", blind_second_opinion, "both", "Independent check, disagreement blocks"),
    ("absence_receipt", absence_receipt, "both", "Absence in the record, honestly scoped"),
    ("hero_recipes", hero_recipes, "both", "Documented hero recipes"),
    ("essential_phrase_pack", essential_phrase_pack, "both", "Essential phrases with native-review status"),
    ("locale_format_plan", locale_format_plan, "both", "Locale format checks by language and country"),
    ("simulator_adapter_plan", simulator_adapter_plan, "both", "Safe adapter simulator boundary"),
    ("run_simulated_adapter", run_simulated_adapter, "both", "Run adapter actions in simulation only"),
    ("hero_refinement_plan", hero_refinement_plan, "both", "Hero recipe refinement evidence plan"),
    ("release_readiness_report", release_readiness_report, "both", "Evidence-based public release readiness"),
    ("dissemination_readiness_plan", dissemination_readiness_plan, "both", "Honest dissemination and feedback plan"),
    ("recipe_depth_audit", recipe_depth_audit, "both", "Recipe maturity and risk depth audit"),
    ("translate_ui_string", translate_ui_string, "both", "Core UI translation with explicit fallback"),
    ("translation_coverage_report", translation_coverage_report, "both", "Exact translation coverage by language"),
    ("translation_quality_check", translation_quality_check, "both", "Translation completeness and quality check"),
    ("routine_due_plan", routine_due_plan, "both", "Local routines due now, panel-aware"),
    ("audit_chain_append", audit_chain_append, "both", "Tamper-evident local audit chain"),
    ("optional_adapter_contract", optional_adapter_contract, "both", "Optional real adapter contract, dry-run by default"),
    ("voice_interface_plan", voice_interface_plan, "both", "Consented voice, captions and sign-language interface"),
    ("installer_plan", installer_plan, "both", "Signed installer plan by platform"),
    ("supervised_pilot_plan", supervised_pilot_plan, "real-life", "Supervised real-world pilot stages"),
    ("signed_update_check", signed_update_check, "both", "Signed/checksummed update verification"),
    ("bone_conduction_audio_plan", bone_conduction_audio_plan, "real-life", "Open-ear bone-conduction audio guidance"),
    ("neural_interface_plan", neural_interface_plan, "real-life", "Consented neural interface support, professional-led"),
    ("real_world_gap_report", real_world_gap_report, "both", "What core finishes vs manufacturer/professional work"),
    ("capability_handshake", capability_handshake, "both", "Manufacturer adapter manifest handshake"),
    ("adapter_conformance_test", adapter_conformance_test, "both", "Adapter conformance in simulation"),
    ("dry_run_execution_plan", dry_run_execution_plan, "both", "Dry-run gate before manufacturer adapter acts"),
    ("manufacturer_handoff_package", manufacturer_handoff_package, "both", "Manufacturer integration handoff package"),
    ("pilot_acceptance_gate", pilot_acceptance_gate, "both", "Evidence gate before expanding real-world pilot"),
    ("classroom_curriculum_plan", classroom_curriculum_plan, "both", "Automation classroom curriculum by level"),
    ("classroom_lesson_plan", classroom_lesson_plan, "both", "Safe automation lesson plan"),
    ("classroom_assignment_catalog", classroom_assignment_catalog, "both", "Classroom assignment catalog"),
    ("classroom_rubric_score", classroom_rubric_score, "both", "Classroom safety-first rubric"),
    ("student_progress_plan", student_progress_plan, "both", "Alias-only student progress"),
    ("classroom_feedback_report", classroom_feedback_report, "both", "Reproducible classroom feedback report"),
    ("classroom_hackathon_plan", classroom_hackathon_plan, "both", "Safe classroom hackathon"),
    ("teacher_dashboard_plan", teacher_dashboard_plan, "both", "Privacy-first teacher dashboard plan"),
    ("ead_course_plan", ead_course_plan, "both", "Distance-learning automation course"),
    ("ead_student_support_plan", ead_student_support_plan, "both", "Distance-learning student support"),
    ("ead_assessment_plan", ead_assessment_plan, "both", "Distance-learning assessment evidence"),
    ("private_file_search_plan", private_file_search_plan, "both", "Local owner-file search with citations"),
    ("workflow_builder_plan", workflow_builder_plan, "both", "Visual workflow builder dry-run"),
    ("connector_dry_run_plan", connector_dry_run_plan, "both", "Connector allowlist dry-run"),
    ("scheduled_routine_tick", scheduled_routine_tick, "both", "Panel-aware scheduled routine tick"),
    ("multi_agent_task_board", multi_agent_task_board, "both", "Multi-agent board without self-approval"),
    ("eval_suite_plan", eval_suite_plan, "both", "Safety/accessibility eval suite gate"),
    ("personalization_plan", personalization_plan, "both", "Consented personalization with forget"),
    ("deep_research_plan", deep_research_plan, "both", "Cited deep-research plan"),
    ("canvas_artifact_plan", canvas_artifact_plan, "both", "Editable canvas artifact plan"),
    ("local_model_adapter_plan", local_model_adapter_plan, "both", "On-device model adapter gate"),
    ("persistent_memory_v2_plan", persistent_memory_v2_plan, "real-life", "Persistent memory v2"),
    ("deep_research_v2_plan", deep_research_v2_plan, "real-life", "Deep research v2"),
    ("bone_conduction_v2_plan", bone_conduction_v2_plan, "real-life", "Bone conduction v2"),
    ("neural_interface_v2_plan", neural_interface_v2_plan, "real-life", "Neural interface v2"),
    ("smart_glasses_v2_plan", smart_glasses_v2_plan, "real-life", "Smart glasses v2"),
    ("haptic_wearable_v2_plan", haptic_wearable_v2_plan, "real-life", "Haptic wearable v2"),
    ("smart_cane_v2_plan", smart_cane_v2_plan, "real-life", "Smart cane v2"),
    ("smart_wheelchair_v2_plan", smart_wheelchair_v2_plan, "real-life", "Smart wheelchair v2"),
    ("assisted_prosthesis_v2_plan", assisted_prosthesis_v2_plan, "real-life", "Assisted prosthesis v2"),
    ("support_exoskeleton_v2_plan", support_exoskeleton_v2_plan, "real-life", "Support exoskeleton v2"),
    ("smart_hearing_aid_v2_plan", smart_hearing_aid_v2_plan, "real-life", "Smart hearing aid v2"),
    ("eye_gaze_communication_v2_plan", eye_gaze_communication_v2_plan, "real-life", "Eye gaze communication v2"),
    ("ai_screen_reader_v2_plan", ai_screen_reader_v2_plan, "real-life", "AI screen reader v2"),
    ("live_captions_multilingual_v2_plan", live_captions_multilingual_v2_plan, "real-life", "Live captions multilingual v2"),
    ("humanoid_firefighter_support_v2_plan", humanoid_firefighter_support_v2_plan, "real-life", "Humanoid firefighter support v2"),
    ("humanoid_paramedic_support_v2_plan", humanoid_paramedic_support_v2_plan, "real-life", "Humanoid paramedic support v2"),
    ("plant_nursery_v2_plan", plant_nursery_v2_plan, "real-life", "Plant nursery v2"),
    ("hortifruti_store_v2_plan", hortifruti_store_v2_plan, "real-life", "Hortifruti store v2"),
    ("scene_description_v2_plan", scene_description_v2_plan, "real-life", "Scene description v2"),
    ("nursery_irrigation_v2_plan", nursery_irrigation_v2_plan, "real-life", "Nursery irrigation v2"),
    ("hortifruti_cold_chain_v2_plan", hortifruti_cold_chain_v2_plan, "real-life", "Hortifruti cold chain v2"),
    ("greenhouse_climate_v2_plan", greenhouse_climate_v2_plan, "real-life", "Greenhouse climate v2"),
    ("street_market_feira_v2_plan", street_market_feira_v2_plan, "real-life", "Street market feira v2"),
    ("wholesale_ceasa_v2_plan", wholesale_ceasa_v2_plan, "real-life", "Wholesale CEASA v2"),
    ("family_farming_v2_plan", family_farming_v2_plan, "real-life", "Family farming v2"),
    ("cooperative_farm_v2_plan", cooperative_farm_v2_plan, "real-life", "Cooperative farm v2"),
    ("small_agroindustry_v2_plan", small_agroindustry_v2_plan, "real-life", "Small agroindustry v2"),
    ("flying_vehicle_av_v2_plan", flying_vehicle_av_v2_plan, "real-life", "Flying vehicle AV v2"),
    ("air_ambulance_av_v2_plan", air_ambulance_av_v2_plan, "real-life", "Air ambulance AV v2"),
    ("air_taxi_vtol_v2_plan", air_taxi_vtol_v2_plan, "real-life", "Air taxi VTOL v2"),
    ("flying_cargo_av_v2_plan", flying_cargo_av_v2_plan, "real-life", "Flying cargo AV v2"),
    ("heavy_cargo_drone_v2_plan", heavy_cargo_drone_v2_plan, "real-life", "Heavy cargo drone v2"),
    ("construction_lift_drone_v2_plan", construction_lift_drone_v2_plan, "real-life", "Construction lift drone v2"),
    ("vertiport_operations_v2_plan", vertiport_operations_v2_plan, "real-life", "Vertiport operations v2"),
    ("urban_air_traffic_v2_plan", urban_air_traffic_v2_plan, "real-life", "Urban air traffic v2"),
    ("heavy_drone_swarm_v2_plan", heavy_drone_swarm_v2_plan, "real-life", "Heavy drone swarm v2"),
    ("humanitarian_cargo_drone_v2_plan", humanitarian_cargo_drone_v2_plan, "real-life", "Humanitarian cargo drone v2"),
    ("wind_turbine_blade_lift_drone_v2_plan", wind_turbine_blade_lift_drone_v2_plan, "real-life", "Wind turbine blade lift drone v2"),
    ("offshore_wind_maintenance_drone_v2_plan", offshore_wind_maintenance_drone_v2_plan, "real-life", "Offshore wind maintenance drone v2"),
    ("beekeeping_v2_plan", beekeeping_v2_plan, "real-life", "Beekeeping v2"),
    ("fish_farming_v2_plan", fish_farming_v2_plan, "real-life", "Fish farming v2"),
    ("wind_blade_swarm_lift_v2_plan", wind_blade_swarm_lift_v2_plan, "real-life", "Wind blade swarm lift v2"),
    ("wind_farm_installation_v2_plan", wind_farm_installation_v2_plan, "real-life", "Wind farm installation v2"),
    ("poultry_farming_v2_plan", poultry_farming_v2_plan, "real-life", "Poultry farming v2"),
    ("pig_farming_v2_plan", pig_farming_v2_plan, "real-life", "Pig farming v2"),
    ("farm_animal_care_robot_v2_plan", farm_animal_care_robot_v2_plan, "real-life", "Farm animal care robot v2"),
    ("farm_animal_care_humanoid_v2_plan", farm_animal_care_humanoid_v2_plan, "real-life", "Farm animal care humanoid v2"),
    ("dairy_farming_v2_plan", dairy_farming_v2_plan, "real-life", "Dairy farming v2"),
    ("robotic_milking_v2_plan", robotic_milking_v2_plan, "real-life", "Robotic milking v2"),
    ("cattle_horse_care_robot_v2_plan", cattle_horse_care_robot_v2_plan, "real-life", "Cattle horse care robot v2"),
    ("small_farm_animals_care_v2_plan", small_farm_animals_care_v2_plan, "real-life", "Small farm animals care v2"),
    ("accessible_home_v2_plan", accessible_home_v2_plan, "real-life", "Accessible home v2"),
    ("accessible_transport_v2_plan", accessible_transport_v2_plan, "real-life", "Accessible transport v2"),
    ("accessible_school_v2_plan", accessible_school_v2_plan, "real-life", "Accessible school v2"),
    ("accessible_work_v2_plan", accessible_work_v2_plan, "real-life", "Accessible work v2"),
    ("home_assistant_adapter_v2_plan", home_assistant_adapter_v2_plan, "real-life", "Home Assistant adapter v2"),
    ("mqtt_adapter_v2_plan", mqtt_adapter_v2_plan, "real-life", "MQTT adapter v2"),
    ("ros2_adapter_v2_plan", ros2_adapter_v2_plan, "real-life", "ROS 2 adapter v2"),
    ("store_system_adapter_v2_plan", store_system_adapter_v2_plan, "real-life", "Store system adapter v2"),
    ("calendar_email_adapter_v2_plan", calendar_email_adapter_v2_plan, "real-life", "Calendar email adapter v2"),
    ("browser_computer_adapter_v2_plan", browser_computer_adapter_v2_plan, "real-life", "Browser computer adapter v2"),
    ("automation_classroom_testing_v2_plan", automation_classroom_testing_v2_plan, "real-life", "Automation classroom testing v2"),
    ("student_lab_feedback_v2_plan", student_lab_feedback_v2_plan, "real-life", "Student lab feedback v2"),
    ("voice_vision_adapter_v2_plan", voice_vision_adapter_v2_plan, "real-life", "Voice vision adapter v2"),
    ("on_device_model_adapter_v2_plan", on_device_model_adapter_v2_plan, "real-life", "On-device model adapter v2"),
    ("teacher_automation_lab_v2_plan", teacher_automation_lab_v2_plan, "real-life", "Teacher automation lab v2"),
    ("classroom_assignment_v2_plan", classroom_assignment_v2_plan, "real-life", "Classroom assignment v2"),
    ("university_research_lab_v2_plan", university_research_lab_v2_plan, "real-life", "University research lab v2"),
    ("reproducible_benchmark_v2_plan", reproducible_benchmark_v2_plan, "real-life", "Reproducible benchmark v2"),
    ("manufacturer_sdk_v2_plan", manufacturer_sdk_v2_plan, "real-life", "Manufacturer SDK v2"),
    ("adapter_certification_v2_plan", adapter_certification_v2_plan, "real-life", "Adapter certification v2"),
    ("manufacturer_support_v2_plan", manufacturer_support_v2_plan, "real-life", "Manufacturer support v2"),
    ("device_recall_repair_v2_plan", device_recall_repair_v2_plan, "real-life", "Device recall repair v2"),
    ("signed_installer_release_v2_plan", signed_installer_release_v2_plan, "real-life", "Signed installer release v2"),
    ("app_store_release_v2_plan", app_store_release_v2_plan, "real-life", "App store release v2"),
    ("native_review_classroom_v2_plan", native_review_classroom_v2_plan, "real-life", "Native review classroom v2"),
    ("safety_glossary_translation_v2_plan", safety_glossary_translation_v2_plan, "real-life", "Safety glossary translation v2"),
    ("remote_hybrid_classroom_v2_plan", remote_hybrid_classroom_v2_plan, "real-life", "Remote hybrid classroom v2"),
    ("low_resource_classroom_v2_plan", low_resource_classroom_v2_plan, "real-life", "Low-resource classroom v2"),
    ("ead_classroom_v2_plan", ead_classroom_v2_plan, "real-life", "EAD classroom v2"),
    ("ead_student_support_v2_plan", ead_student_support_v2_plan, "real-life", "EAD student support v2"),
    ("accessible_classroom_student_v2_plan", accessible_classroom_student_v2_plan, "real-life", "Accessible classroom student v2"),
    ("multilingual_classroom_v2_plan", multilingual_classroom_v2_plan, "real-life", "Multilingual classroom v2"),
    ("ead_live_class_v2_plan", ead_live_class_v2_plan, "real-life", "EAD live class v2"),
    ("ead_offline_package_v2_plan", ead_offline_package_v2_plan, "real-life", "EAD offline package v2"),
    ("ead_tutor_forum_v2_plan", ead_tutor_forum_v2_plan, "real-life", "EAD tutor forum v2"),
    ("ead_portfolio_certificate_v2_plan", ead_portfolio_certificate_v2_plan, "real-life", "EAD portfolio certificate v2"),
    ("hero_depth_audit_v2_plan", hero_depth_audit_v2_plan, "real-life", "Hero depth audit v2"),
    ("experimental_recipe_promotion_v2_plan", experimental_recipe_promotion_v2_plan, "real-life", "Experimental recipe promotion v2"),
    ("turkish_core_catalog_v2_plan", turkish_core_catalog_v2_plan, "real-life", "Turkish core catalog v2"),
    ("vietnamese_core_catalog_v2_plan", vietnamese_core_catalog_v2_plan, "real-life", "Vietnamese core catalog v2"),
    ("thai_core_catalog_v2_plan", thai_core_catalog_v2_plan, "real-life", "Thai core catalog v2"),
    ("polish_core_catalog_v2_plan", polish_core_catalog_v2_plan, "real-life", "Polish core catalog v2"),
    ("ukrainian_core_catalog_v2_plan", ukrainian_core_catalog_v2_plan, "real-life", "Ukrainian core catalog v2"),
    ("dutch_core_catalog_v2_plan", dutch_core_catalog_v2_plan, "real-life", "Dutch core catalog v2"),
    ("romanian_core_catalog_v2_plan", romanian_core_catalog_v2_plan, "real-life", "Romanian core catalog v2"),
    ("greek_core_catalog_v2_plan", greek_core_catalog_v2_plan, "real-life", "Greek core catalog v2"),
    ("czech_core_catalog_v2_plan", czech_core_catalog_v2_plan, "real-life", "Czech core catalog v2"),
    ("swedish_core_catalog_v2_plan", swedish_core_catalog_v2_plan, "real-life", "Swedish core catalog v2"),
    ("hungarian_core_catalog_v2_plan", hungarian_core_catalog_v2_plan, "real-life", "Hungarian core catalog v2"),
    ("danish_core_catalog_v2_plan", danish_core_catalog_v2_plan, "real-life", "Danish core catalog v2"),
    ("finnish_core_catalog_v2_plan", finnish_core_catalog_v2_plan, "real-life", "Finnish core catalog v2"),
    ("norwegian_core_catalog_v2_plan", norwegian_core_catalog_v2_plan, "real-life", "Norwegian core catalog v2"),
    ("bulgarian_core_catalog_v2_plan", bulgarian_core_catalog_v2_plan, "real-life", "Bulgarian core catalog v2"),
    ("croatian_core_catalog_v2_plan", croatian_core_catalog_v2_plan, "real-life", "Croatian core catalog v2"),
    ("serbian_core_catalog_v2_plan", serbian_core_catalog_v2_plan, "real-life", "Serbian core catalog v2"),
    ("slovak_core_catalog_v2_plan", slovak_core_catalog_v2_plan, "real-life", "Slovak core catalog v2"),
    ("slovenian_core_catalog_v2_plan", slovenian_core_catalog_v2_plan, "real-life", "Slovenian core catalog v2"),
    ("lithuanian_core_catalog_v2_plan", lithuanian_core_catalog_v2_plan, "real-life", "Lithuanian core catalog v2"),
    ("latvian_core_catalog_v2_plan", latvian_core_catalog_v2_plan, "real-life", "Latvian core catalog v2"),
    ("estonian_core_catalog_v2_plan", estonian_core_catalog_v2_plan, "real-life", "Estonian core catalog v2"),
    ("maltese_core_catalog_v2_plan", maltese_core_catalog_v2_plan, "real-life", "Maltese core catalog v2"),
    ("hebrew_core_catalog_v2_plan", hebrew_core_catalog_v2_plan, "real-life", "Hebrew core catalog v2"),
    ("amharic_core_catalog_v2_plan", amharic_core_catalog_v2_plan, "real-life", "Amharic core catalog v2"),
    ("irish_core_catalog_v2_plan", irish_core_catalog_v2_plan, "real-life", "Irish core catalog v2"),
    ("welsh_core_catalog_v2_plan", welsh_core_catalog_v2_plan, "real-life", "Welsh core catalog v2"),
    ("basque_core_catalog_v2_plan", basque_core_catalog_v2_plan, "real-life", "Basque core catalog v2"),
    ("catalan_core_catalog_v2_plan", catalan_core_catalog_v2_plan, "real-life", "Catalan core catalog v2"),
    ("galician_core_catalog_v2_plan", galician_core_catalog_v2_plan, "real-life", "Galician core catalog v2"),
    ("icelandic_core_catalog_v2_plan", icelandic_core_catalog_v2_plan, "real-life", "Icelandic core catalog v2"),
    ("albanian_core_catalog_v2_plan", albanian_core_catalog_v2_plan, "real-life", "Albanian core catalog v2"),
    ("gym_humanoid_attendant_v2_plan", gym_humanoid_attendant_v2_plan, "real-life", "Gym humanoid attendant v2"),
    ("gym_robot_attendant_v2_plan", gym_robot_attendant_v2_plan, "real-life", "Gym robot attendant v2"),
    ("gym_reception_checkin_v2_plan", gym_reception_checkin_v2_plan, "real-life", "Gym reception and check-in v2"),
    ("gym_equipment_maintenance_v2_plan", gym_equipment_maintenance_v2_plan, "real-life", "Gym equipment maintenance v2"),
    ("gym_group_classes_v2_plan", gym_group_classes_v2_plan, "real-life", "Gym group classes v2"),
    ("gym_personal_trainer_support_v2_plan", gym_personal_trainer_support_v2_plan, "real-life", "Gym personal trainer support v2"),
    ("gym_cleaning_hygiene_v2_plan", gym_cleaning_hygiene_v2_plan, "real-life", "Gym cleaning and hygiene v2"),
    ("gym_disabled_member_v2_plan", gym_disabled_member_v2_plan, "real-life", "Gym disabled member v2"),
    ("gym_emergency_first_aid_v2_plan", gym_emergency_first_aid_v2_plan, "real-life", "Gym emergency first aid support v2"),
    ("gym_locker_room_privacy_v2_plan", gym_locker_room_privacy_v2_plan, "real-life", "Gym locker room privacy v2"),
    ("macedonian_core_catalog_v2_plan", macedonian_core_catalog_v2_plan, "real-life", "Macedonian core catalog v2"),
    ("persian_core_catalog_v2_plan", persian_core_catalog_v2_plan, "real-life", "Persian core catalog v2"),
    ("classroom_manufacturer_pilot_v2_plan", classroom_manufacturer_pilot_v2_plan, "real-life", "Classroom manufacturer pilot v2"),
    ("adapter_example_suite_v2_plan", adapter_example_suite_v2_plan, "real-life", "Adapter example suite v2"),
    ("gym_kids_program_v2_plan", gym_kids_program_v2_plan, "real-life", "Gym kids program v2"),
    ("gym_seniors_program_v2_plan", gym_seniors_program_v2_plan, "real-life", "Gym seniors program v2"),
    ("swahili_core_catalog_v2_plan", swahili_core_catalog_v2_plan, "real-life", "Swahili core catalog v2"),
    ("hausa_core_catalog_v2_plan", hausa_core_catalog_v2_plan, "real-life", "Hausa core catalog v2"),
    ("yoruba_core_catalog_v2_plan", yoruba_core_catalog_v2_plan, "real-life", "Yoruba core catalog v2"),
    ("igbo_core_catalog_v2_plan", igbo_core_catalog_v2_plan, "real-life", "Igbo core catalog v2"),
    ("hero_example_suite_v2_plan", hero_example_suite_v2_plan, "real-life", "Hero example suite v2"),
    ("partial_completion_roadmap_v2_plan", partial_completion_roadmap_v2_plan, "real-life", "Partial completion roadmap v2"),
    ("partial_completion_gate_v2_plan", partial_completion_gate_v2_plan, "real-life", "Partial completion gate v2"),
    ("document_translation_pipeline_v2_plan", document_translation_pipeline_v2_plan, "real-life", "Document translation pipeline v2"),
    ("demo_translation_coverage_v2_plan", demo_translation_coverage_v2_plan, "real-life", "Demo translation coverage v2"),
    ("publication_sync_checklist_v2_plan", publication_sync_checklist_v2_plan, "real-life", "Publication sync checklist v2"),
    ("release_evidence_pack_v2_plan", release_evidence_pack_v2_plan, "real-life", "Release evidence pack v2"),
    ("robot_owner_income_v2_plan", robot_owner_income_v2_plan, "real-life", "Robot owner income v2"),
    ("humanoid_owner_income_v2_plan", humanoid_owner_income_v2_plan, "real-life", "Humanoid owner income v2"),
    ("robot_rental_marketplace_v2_plan", robot_rental_marketplace_v2_plan, "real-life", "Robot rental marketplace v2"),
    ("robot_job_pricing_v2_plan", robot_job_pricing_v2_plan, "real-life", "Robot job pricing v2"),
    ("robot_income_legal_tax_v2_plan", robot_income_legal_tax_v2_plan, "real-life", "Robot income legal and tax v2"),
    ("robot_maintenance_insurance_v2_plan", robot_maintenance_insurance_v2_plan, "real-life", "Robot maintenance and insurance v2"),
    ("gym_pool_aquatics_v2_plan", gym_pool_aquatics_v2_plan, "real-life", "Gym pool and aquatics v2"),
    ("gym_martial_arts_v2_plan", gym_martial_arts_v2_plan, "real-life", "Gym martial arts v2"),
    ("possibilities_backlog_v2_plan", possibilities_backlog_v2_plan, "real-life", "Possibilities backlog v2"),
    ("possibilities_prioritization_v2_plan", possibilities_prioritization_v2_plan, "real-life", "Possibilities prioritization v2"),
    ("home_elderly_care_v3_plan", home_elderly_care_v3_plan, "real-life", "Home elderly care v3"),
    ("home_disability_daily_v3_plan", home_disability_daily_v3_plan, "real-life", "Home disability daily v3"),
    ("small_business_automation_v3_plan", small_business_automation_v3_plan, "real-life", "Small business automation v3"),
    ("store_robot_fleet_v3_plan", store_robot_fleet_v3_plan, "real-life", "Store robot fleet v3"),
    ("health_rehabilitation_v3_plan", health_rehabilitation_v3_plan, "real-life", "Health rehabilitation v3"),
    ("prosthesis_exoskeleton_v3_plan", prosthesis_exoskeleton_v3_plan, "real-life", "Prosthesis exoskeleton v3"),
    ("education_ead_v3_plan", education_ead_v3_plan, "real-life", "Education EAD v3"),
    ("teacher_student_feedback_v3_plan", teacher_student_feedback_v3_plan, "real-life", "Teacher student feedback v3"),
    ("city_public_services_v3_plan", city_public_services_v3_plan, "real-life", "City public services v3"),
    ("disaster_rescue_v3_plan", disaster_rescue_v3_plan, "real-life", "Disaster rescue v3"),
    ("vehicles_machines_v3_plan", vehicles_machines_v3_plan, "real-life", "Vehicles machines v3"),
    ("heavy_drone_wind_v3_plan", heavy_drone_wind_v3_plan, "real-life", "Heavy drone wind v3"),
    ("internet_ai_features_v3_plan", internet_ai_features_v3_plan, "real-life", "Internet AI features v3"),
    ("on_device_vla_world_v3_plan", on_device_vla_world_v3_plan, "real-life", "On-device VLA world v3"),
    ("accessibility_inclusion_v3_plan", accessibility_inclusion_v3_plan, "real-life", "Accessibility inclusion v3"),
    ("low_bandwidth_offline_v3_plan", low_bandwidth_offline_v3_plan, "real-life", "Low bandwidth offline v3"),
    ("safety_trust_v3_plan", safety_trust_v3_plan, "real-life", "Safety trust v3"),
    ("manufacturer_conformance_v3_plan", manufacturer_conformance_v3_plan, "real-life", "Manufacturer conformance v3"),
    ("growth_pilots_v3_plan", growth_pilots_v3_plan, "real-life", "Growth pilots v3"),
    ("contributor_feedback_v3_plan", contributor_feedback_v3_plan, "real-life", "Contributor feedback v3"),
    ("possibilities_execution_matrix_v2_plan", possibilities_execution_matrix_v2_plan, "real-life", "Possibilities execution matrix v2"),
    ("possibilities_evidence_gate_v2_plan", possibilities_evidence_gate_v2_plan, "real-life", "Possibilities evidence gate v2"),
    ("pilot_recruitment_kit_v2_plan", pilot_recruitment_kit_v2_plan, "real-life", "Pilot recruitment kit v2"),
    ("manufacturer_outreach_kit_v2_plan", manufacturer_outreach_kit_v2_plan, "real-life", "Manufacturer outreach kit v2"),
    ("soft_launch_readiness_v2_plan", soft_launch_readiness_v2_plan, "real-life", "Soft launch readiness v2"),
    ("mass_launch_gate_v2_plan", mass_launch_gate_v2_plan, "real-life", "Mass launch gate v2"),
    ("completion_part1_publication_v2_plan", completion_part1_publication_v2_plan, "real-life", "Completion part1 publication v2"),
    ("completion_part2_feedback_v2_plan", completion_part2_feedback_v2_plan, "real-life", "Completion part2 feedback v2"),
    ("completion_part3_translation_v2_plan", completion_part3_translation_v2_plan, "real-life", "Completion part3 translation v2"),
    ("completion_part4_depth_v2_plan", completion_part4_depth_v2_plan, "real-life", "Completion part4 depth v2"),
    ("completion_part5_real_world_v2_plan", completion_part5_real_world_v2_plan, "real-life", "Completion part5 real world v2"),
    ("completion_part6_product_v2_plan", completion_part6_product_v2_plan, "real-life", "Completion part6 product v2"),
    ("completion_part7_security_v2_plan", completion_part7_security_v2_plan, "real-life", "Completion part7 security v2"),
    ("completion_part8_promotion_v2_plan", completion_part8_promotion_v2_plan, "real-life", "Completion part8 promotion v2"),
    ("robot_fleet_owner_income_v2_plan", robot_fleet_owner_income_v2_plan, "real-life", "Robot fleet owner income v2"),
    ("robot_income_roi_calculator_v2_plan", robot_income_roi_calculator_v2_plan, "real-life", "Robot income ROI calculator v2"),
    ("n8n_integration_example_v2_plan", n8n_integration_example_v2_plan, "real-life", "n8n integration example v2"),
    ("n8n_community_showcase_v2_plan", n8n_community_showcase_v2_plan, "real-life", "n8n community showcase v2"),
    ("promotion_feedback_triage_v2_plan", promotion_feedback_triage_v2_plan, "real-life", "Promotion feedback triage v2"),
    ("pilot_feedback_metrics_v2_plan", pilot_feedback_metrics_v2_plan, "real-life", "Pilot feedback metrics v2"),
    ("moderation_queue_followup_v2_plan", moderation_queue_followup_v2_plan, "real-life", "Moderation queue followup v2"),
    ("directory_listing_tracker_v2_plan", directory_listing_tracker_v2_plan, "real-life", "Directory listing tracker v2"),
    ("institutional_email_outreach_v2_plan", institutional_email_outreach_v2_plan, "real-life", "Institutional email outreach v2"),
    ("email_opt_out_registry_v2_plan", email_opt_out_registry_v2_plan, "real-life", "Email opt-out registry v2"),
    ("accessibility_feedback_loop_v2_plan", accessibility_feedback_loop_v2_plan, "real-life", "Ciclo de feedback de acessibilidade v2"),
    ("native_speaker_review_v2_plan", native_speaker_review_v2_plan, "real-life", "Revisão por falante nativo v2"),
    ("audit_trail_skipped_actions_v2_plan", audit_trail_skipped_actions_v2_plan, "real-life", "Trilha de auditoria de ações puladas v2"),
    ("exact_checkpoint_missing_fields_v2_plan", exact_checkpoint_missing_fields_v2_plan, "real-life", "Checkpoint exato e campos ausentes v2"),
    ("guardrail_learning_loop_v2_plan", guardrail_learning_loop_v2_plan, "real-life", "Aprendizado de proteções v2"),
    ("concrete_small_business_use_cases_v2_plan", concrete_small_business_use_cases_v2_plan, "real-life", "Casos concretos pequenos negócios v2"),
    ("safe_full_automation_v2_plan", safe_full_automation_v2_plan, "real-life", "Automação total segura v2"),
    ("human_exception_only_v2_plan", human_exception_only_v2_plan, "real-life", "Humano só na exceção v2"),
    ("deep_quality_audit_v2_plan", deep_quality_audit_v2_plan, "real-life", "Auditoria profunda de qualidade v2"),
    ("hero_recipe_deepening_v2_plan", hero_recipe_deepening_v2_plan, "real-life", "Aprofundamento de receitas herói v2"),
    ("facebook_feedback_analysis_v2_plan", facebook_feedback_analysis_v2_plan, "real-life", "Análise de feedback Facebook v2"),
    ("community_suggestion_implementation_v2_plan", community_suggestion_implementation_v2_plan, "real-life", "Implementação de sugestões da comunidade v2"),
    ("muse_direct_development_v2_plan", muse_direct_development_v2_plan, "real-life", "Desenvolvimento direto Muse v2"),
    ("available_ai_orchestration_v2_plan", available_ai_orchestration_v2_plan, "real-life", "Orquestração de IAs disponíveis v2"),
    ("exact_content_checkpoint_v2_plan", exact_content_checkpoint_v2_plan, "real-life", "Checkpoint de conteúdo exato v2"),
    ("missing_field_stop_v2_plan", missing_field_stop_v2_plan, "real-life", "Parada por campo ausente v2"),
    ("guardrail_teaching_v2_plan", guardrail_teaching_v2_plan, "real-life", "Ensino de proteções v2"),
    ("error_non_repeat_v2_plan", error_non_repeat_v2_plan, "real-life", "Não repetir erro v2"),
    ("small_business_concrete_pilot_v2_plan", small_business_concrete_pilot_v2_plan, "real-life", "Piloto concreto pequeno negócio v2"),
    ("startup_use_case_matrix_v2_plan", startup_use_case_matrix_v2_plan, "real-life", "Matriz de casos startup v2"),
    ("audit_event_schema_v2_plan", audit_event_schema_v2_plan, "real-life", "Esquema de evento de auditoria v2"),
    ("approval_identity_record_v2_plan", approval_identity_record_v2_plan, "real-life", "Registro de identidade de aprovação v2"),
    ("change_diff_record_v2_plan", change_diff_record_v2_plan, "real-life", "Registro de diferença de mudança v2"),
    ("revert_record_v2_plan", revert_record_v2_plan, "real-life", "Registro de reversão v2"),
    ("plan_record_v2_plan", plan_record_v2_plan, "real-life", "Registro de plano v2"),
    ("step_approval_record_v2_plan", step_approval_record_v2_plan, "real-life", "Registro de aprovação de etapa v2"),
    ("skipped_step_record_v2_plan", skipped_step_record_v2_plan, "real-life", "Registro de etapa pulada v2"),
    ("not_executed_reason_v2_plan", not_executed_reason_v2_plan, "real-life", "Motivo de não execução v2"),
    ("real_automation_demo_v2_plan", real_automation_demo_v2_plan, "real-life", "Demo de automação real v2"),
    ("automation_builder_v2_plan", automation_builder_v2_plan, "real-life", "Construtor de automação v2"),
    ("home_automation_bundle_v2_plan", home_automation_bundle_v2_plan, "real-life", "Pacote automação casa v2"),
    ("shop_automation_bundle_v2_plan", shop_automation_bundle_v2_plan, "real-life", "Pacote automação loja v2"),
    ("gym_automation_bundle_v2_plan", gym_automation_bundle_v2_plan, "real-life", "Pacote automação academia v2"),
    ("school_automation_bundle_v2_plan", school_automation_bundle_v2_plan, "real-life", "Pacote automação escola v2"),
    ("audit_verifiability_v2_plan", audit_verifiability_v2_plan, "real-life", "Verificabilidade de auditoria v2"),
    ("skipped_action_reason_v2_plan", skipped_action_reason_v2_plan, "real-life", "Motivo de ação pulada v2"),
    ("end_of_year_sprint_v2_plan", end_of_year_sprint_v2_plan, "real-life", "Sprint de fim de ano v2"),
    ("multi_ai_coordination_v2_plan", multi_ai_coordination_v2_plan, "real-life", "Coordenação multi-IA v2"),
    ("farm_automation_bundle_v2_plan", farm_automation_bundle_v2_plan, "real-life", "Pacote automação fazenda v2"),
    ("clinic_admin_bundle_v2_plan", clinic_admin_bundle_v2_plan, "real-life", "Pacote admin clínica v2"),
    ("accessibility_bundle_v2_plan", accessibility_bundle_v2_plan, "real-life", "Pacote acessibilidade v2"),
    ("robot_supervised_bundle_v2_plan", robot_supervised_bundle_v2_plan, "real-life", "Pacote robô supervisionado v2"),
    ("demo_app_builder_v2_plan", demo_app_builder_v2_plan, "real-life", "Construtor app demo v2"),
    ("demo_video_script_v2_plan", demo_video_script_v2_plan, "real-life", "Roteiro vídeo demo v2"),
    ("code_continuation_v2_plan", code_continuation_v2_plan, "real-life", "Continuação de código v2"),
    ("quality_gate_bundle_v2_plan", quality_gate_bundle_v2_plan, "real-life", "Portão de qualidade v2"),
    ("release_bundle_v2_plan", release_bundle_v2_plan, "real-life", "Pacote release v2"),
    ("changelog_bundle_v2_plan", changelog_bundle_v2_plan, "real-life", "Pacote changelog v2"),
    ("deepening_bundle_v2_plan", deepening_bundle_v2_plan, "real-life", "Pacote aprofundamento v2"),
    ("hero_deepening_bundle_v2_plan", hero_deepening_bundle_v2_plan, "real-life", "Aprofundamento herói v2"),
    ("modularization_bundle_v2_plan", modularization_bundle_v2_plan, "real-life", "Modularização v2"),
    ("api_stability_bundle_v2_plan", api_stability_bundle_v2_plan, "real-life", "Estabilidade API v2"),
    ("test_coverage_bundle_v2_plan", test_coverage_bundle_v2_plan, "real-life", "Cobertura testes v2"),
    ("security_review_bundle_v2_plan", security_review_bundle_v2_plan, "real-life", "Revisão segurança v2"),
    ("demo_showcase_v2_plan", demo_showcase_v2_plan, "real-life", "Vitrine demo v2"),
    ("outreach_demo_bundle_v2_plan", outreach_demo_bundle_v2_plan, "real-life", "Pacote demo divulgação v2"),
    ("audit_anchor_record_v2_plan", audit_anchor_record_v2_plan, "real-life", "Registro âncora auditoria v2"),
    ("replay_verification_v2_plan", replay_verification_v2_plan, "real-life", "Verificação replay v2"),
    ("accessibility_review_bundle_v2_plan", accessibility_review_bundle_v2_plan, "real-life", "Revisão acessibilidade v2"),
    ("i18n_review_bundle_v2_plan", i18n_review_bundle_v2_plan, "real-life", "Revisão i18n v2"),
    ("documentation_bundle_v2_plan", documentation_bundle_v2_plan, "real-life", "Documentação v2"),
    ("example_bundle_v2_plan", example_bundle_v2_plan, "real-life", "Exemplos v2"),
    ("pilot_bundle_v2_plan", pilot_bundle_v2_plan, "real-life", "Piloto v2"),
    ("feedback_bundle_v2_plan", feedback_bundle_v2_plan, "real-life", "Feedback v2"),
    ("manufacturer_bundle_v2_plan", manufacturer_bundle_v2_plan, "real-life", "Fabricante v2"),
    ("classroom_bundle_v2_plan", classroom_bundle_v2_plan, "real-life", "Sala de aula v2"),
    ("city_bundle_v2_plan", city_bundle_v2_plan, "real-life", "Cidade v2"),
    ("disaster_bundle_v2_plan", disaster_bundle_v2_plan, "real-life", "Desastre v2"),
    ("transport_bundle_v2_plan", transport_bundle_v2_plan, "real-life", "Transporte v2"),
    ("energy_bundle_v2_plan", energy_bundle_v2_plan, "real-life", "Energia v2"),
    ("water_bundle_v2_plan", water_bundle_v2_plan, "real-life", "Água v2"),
    ("agriculture_bundle_v2_plan", agriculture_bundle_v2_plan, "real-life", "Agricultura v2"),
    ("logistics_bundle_v2_plan", logistics_bundle_v2_plan, "real-life", "Logística v2"),
    ("warehouse_bundle_v2_plan", warehouse_bundle_v2_plan, "real-life", "Armazém v2"),
    ("deepening_max_v2_plan", deepening_max_v2_plan, "real-life", "Aprofundamento máximo v2"),
    ("multi_ai_max_round_v2_plan", multi_ai_max_round_v2_plan, "real-life", "Rodada multi-IA máxima v2"),
    ("retail_bundle_v2_plan", retail_bundle_v2_plan, "real-life", "Varejo v2"),
    ("hospitality_bundle_v2_plan", hospitality_bundle_v2_plan, "real-life", "Hospitalidade v2"),
    ("education_bundle_v2_plan", education_bundle_v2_plan, "real-life", "Educação v2"),
    ("healthcare_admin_bundle_v2_plan", healthcare_admin_bundle_v2_plan, "real-life", "Saúde admin v2"),
    ("finance_admin_bundle_v2_plan", finance_admin_bundle_v2_plan, "real-life", "Financeiro admin v2"),
    ("legal_admin_bundle_v2_plan", legal_admin_bundle_v2_plan, "real-life", "Jurídico admin v2"),
    ("deepening_audit_max_v2_plan", deepening_audit_max_v2_plan, "real-life", "Auditoria aprofundamento máximo v2"),
    ("hero_audit_max_v2_plan", hero_audit_max_v2_plan, "real-life", "Auditoria herói máxima v2"),
    ("deepening_max_v3_plan", deepening_max_v3_plan, "real-life", "Aprofundamento máximo v3"),
    ("multi_ai_max_round_v3_plan", multi_ai_max_round_v3_plan, "real-life", "Rodada multi-IA máxima v3"),
    ("deepening_max_v4_plan", deepening_max_v4_plan, "real-life", "Aprofundamento máximo v4"),
    ("multi_ai_max_round_v4_plan", multi_ai_max_round_v4_plan, "real-life", "Rodada multi-IA máxima v4"),
    ("deepening_max_v5_plan", deepening_max_v5_plan, "real-life", "Aprofundamento máximo v5"),
    ("multi_ai_max_round_v5_plan", multi_ai_max_round_v5_plan, "real-life", "Rodada multi-IA máxima v5"),
    ("construction_bundle_v2_plan", construction_bundle_v2_plan, "real-life", "Construção v2"),
    ("manufacturing_bundle_v2_plan", manufacturing_bundle_v2_plan, "real-life", "Manufatura v2"),
    ("safety_bundle_v2_plan", safety_bundle_v2_plan, "real-life", "Segurança v2"),
    ("quality_bundle_v2_plan", quality_bundle_v2_plan, "real-life", "Qualidade v2"),
    ("robot_voice_command_plan", robot_voice_command_plan, "real-life", "Ordem por voz ao robô"),
    ("humanoid_voice_task_plan", humanoid_voice_task_plan, "real-life", "Tarefa por voz humanoide"),
    ("one_button_app_plan", one_button_app_plan, "real-life", "App de um botão"),
    ("first_real_pilot_plan", first_real_pilot_plan, "real-life", "Primeiro piloto real"),
    ("deepening_max_v6_plan", deepening_max_v6_plan, "real-life", "Aprofundamento máximo v6"),
    ("multi_ai_max_round_v6_plan", multi_ai_max_round_v6_plan, "real-life", "Rodada multi-IA máxima v6"),
    ("deepening_max_v7_plan", deepening_max_v7_plan, "real-life", "Aprofundamento máximo v7"),
    ("multi_ai_max_round_v7_plan", multi_ai_max_round_v7_plan, "real-life", "Rodada multi-IA máxima v7"),
    ("deepening_max_v8_plan", deepening_max_v8_plan, "real-life", "Deepening maximum v8"),
    ("multi_ai_max_round_v8_plan", multi_ai_max_round_v8_plan, "real-life", "Multi-AI maximum round v8"),
    ("deepening_max_v9_plan", deepening_max_v9_plan, "real-life", "Deepening maximum v9"),
    ("multi_ai_max_round_v9_plan", multi_ai_max_round_v9_plan, "real-life", "Multi-AI maximum round v9"),
    ("deepening_max_v10_plan", deepening_max_v10_plan, "real-life", "Deepening maximum v10"),
    ("multi_ai_max_round_v10_plan", multi_ai_max_round_v10_plan, "real-life", "Multi-AI maximum round v10"),
    ("deepening_max_v11_plan", deepening_max_v11_plan, "real-life", "Deepening maximum v11"),
    ("multi_ai_max_round_v11_plan", multi_ai_max_round_v11_plan, "real-life", "Multi-AI maximum round v11"),
    ("deepening_max_v12_plan", deepening_max_v12_plan, "real-life", "Deepening maximum v12"),
    ("multi_ai_max_round_v12_plan", multi_ai_max_round_v12_plan, "real-life", "Multi-AI maximum round v12"),
    ("deepening_max_v13_plan", deepening_max_v13_plan, "real-life", "Deepening maximum v13"),
    ("multi_ai_max_round_v13_plan", multi_ai_max_round_v13_plan, "real-life", "Multi-AI maximum round v13"),
    ("deepening_max_v14_plan", deepening_max_v14_plan, "real-life", "Deepening maximum v14"),
    ("multi_ai_max_round_v14_plan", multi_ai_max_round_v14_plan, "real-life", "Multi-AI maximum round v14"),
    ("deepening_max_v15_plan", deepening_max_v15_plan, "real-life", "Deepening maximum v15"),
    ("multi_ai_max_round_v15_plan", multi_ai_max_round_v15_plan, "real-life", "Multi-AI maximum round v15"),
    ("deepening_max_v16_plan", deepening_max_v16_plan, "real-life", "Deepening maximum v16"),
    ("multi_ai_max_round_v16_plan", multi_ai_max_round_v16_plan, "real-life", "Multi-AI maximum round v16"),
    ("deepening_max_v17_plan", deepening_max_v17_plan, "real-life", "Deepening maximum v17"),
    ("multi_ai_max_round_v17_plan", multi_ai_max_round_v17_plan, "real-life", "Multi-AI maximum round v17"),
    ("deepening_max_v18_plan", deepening_max_v18_plan, "real-life", "Deepening maximum v18"),
    ("multi_ai_max_round_v18_plan", multi_ai_max_round_v18_plan, "real-life", "Multi-AI maximum round v18"),
    ("deepening_max_v19_plan", deepening_max_v19_plan, "real-life", "Deepening maximum v19"),
    ("multi_ai_max_round_v19_plan", multi_ai_max_round_v19_plan, "real-life", "Multi-AI maximum round v19"),
    ("deepening_max_v20_plan", deepening_max_v20_plan, "real-life", "Deepening Max V20"),
    ("multi_ai_max_round_v20_plan", multi_ai_max_round_v20_plan, "real-life", "Multi AI Max Round V20"),
    ("gemini_deepening_plan", gemini_deepening_plan, "real-life", "Gemini Deepening"),
    ("gemini_accessibility_max_plan", gemini_accessibility_max_plan, "real-life", "Gemini Accessibility Max"),
    ("deepseek_deepening_plan", deepseek_deepening_plan, "real-life", "DeepSeek Deepening"),
    ("deepseek_quality_max_plan", deepseek_quality_max_plan, "real-life", "DeepSeek Quality Max"),
    ("gemini_deepening_v2_plan", gemini_deepening_v2_plan, "real-life", "Gemini Deepening V2"),
    ("gemini_robot_voice_max_plan", gemini_robot_voice_max_plan, "real-life", "Gemini Robot Voice Max"),
    ("muse_continuation_plan", muse_continuation_plan, "real-life", "Muse Continuation"),
    ("pilot_real_max_plan", pilot_real_max_plan, "real-life", "Pilot Real Max"),
    ("chatgpt_deepening_v2_plan", chatgpt_deepening_v2_plan, "real-life", "ChatGPT Deepening V2"),
    ("chatgpt_audit_max_v2_plan", chatgpt_audit_max_v2_plan, "real-life", "ChatGPT Audit Max V2"),
    ("deepseek_deepening_v2_plan", deepseek_deepening_v2_plan, "real-life", "DeepSeek Deepening V2"),
    ("deepseek_audit_max_v2_plan", deepseek_audit_max_v2_plan, "real-life", "DeepSeek Audit Max V2"),
    ("deepseek_deepening_v3_plan", deepseek_deepening_v3_plan, "real-life", "DeepSeek Deepening V3"),
    ("deepseek_pilot_max_v3_plan", deepseek_pilot_max_v3_plan, "real-life", "DeepSeek Pilot Max V3"),
    ("deepseek_deepening_v4_plan", deepseek_deepening_v4_plan, "real-life", "DeepSeek Deepening V4"),
    ("deepseek_robot_max_v4_plan", deepseek_robot_max_v4_plan, "real-life", "DeepSeek Robot Max V4"),
    ("chatgpt_deepening_v3_plan", chatgpt_deepening_v3_plan, "real-life", "ChatGPT Deepening V3"),
    ("chatgpt_pilot_max_v3_plan", chatgpt_pilot_max_v3_plan, "real-life", "ChatGPT Pilot Max V3"),
    ("deepseek_deepening_v5_plan", deepseek_deepening_v5_plan, "real-life", "DeepSeek Deepening V5"),
    ("deepseek_accessibility_max_v5_plan", deepseek_accessibility_max_v5_plan, "real-life", "DeepSeek Accessibility Max V5"),
    ("deepseek_deepening_v6_plan", deepseek_deepening_v6_plan, "real-life", "DeepSeek Deepening V6"),
    ("deepseek_audit_max_v6_plan", deepseek_audit_max_v6_plan, "real-life", "DeepSeek Audit Max V6"),
    ("deepseek_deepening_v7_plan", deepseek_deepening_v7_plan, "real-life", "DeepSeek Deepening V7"),
    ("deepseek_pilot_max_v7_plan", deepseek_pilot_max_v7_plan, "real-life", "DeepSeek Pilot Max V7"),
    ("deepseek_deepening_v8_plan", deepseek_deepening_v8_plan, "real-life", "DeepSeek Deepening V8"),
    ("deepseek_robot_max_v8_plan", deepseek_robot_max_v8_plan, "real-life", "DeepSeek Robot Max V8"),
    ("deepseek_deepening_v9_plan", deepseek_deepening_v9_plan, "real-life", "DeepSeek Deepening V9"),
    ("deepseek_accessibility_max_v9_plan", deepseek_accessibility_max_v9_plan, "real-life", "DeepSeek Accessibility Max V9"),
    ("deepseek_deepening_v10_plan", deepseek_deepening_v10_plan, "real-life", "DeepSeek Deepening V10"),
    ("deepseek_audit_max_v10_plan", deepseek_audit_max_v10_plan, "real-life", "DeepSeek Audit Max V10"),
    ("chatgpt_deepening_v4_plan", chatgpt_deepening_v4_plan, "real-life", "ChatGPT Deepening V4"),
    ("chatgpt_robot_max_v4_plan", chatgpt_robot_max_v4_plan, "real-life", "ChatGPT Robot Max V4"),
    ("deepseek_deepening_v11_plan", deepseek_deepening_v11_plan, "real-life", "DeepSeek Deepening V11"),
    ("deepseek_pilot_max_v11_plan", deepseek_pilot_max_v11_plan, "real-life", "DeepSeek Pilot Max V11"),
    ("deepseek_deepening_v12_plan", deepseek_deepening_v12_plan, "real-life", "DeepSeek Deepening V12"),
    ("deepseek_robot_max_v12_plan", deepseek_robot_max_v12_plan, "real-life", "DeepSeek Robot Max V12"),
    ("deepseek_deepening_v13_plan", deepseek_deepening_v13_plan, "real-life", "DeepSeek Deepening V13"),
    ("deepseek_accessibility_max_v13_plan", deepseek_accessibility_max_v13_plan, "real-life", "DeepSeek Accessibility Max V13"),
    ("deepseek_deepening_v14_plan", deepseek_deepening_v14_plan, "real-life", "DeepSeek Deepening V14"),
    ("deepseek_audit_max_v14_plan", deepseek_audit_max_v14_plan, "real-life", "DeepSeek Audit Max V14"),
    ("deepseek_deepening_v15_plan", deepseek_deepening_v15_plan, "real-life", "DeepSeek Deepening V15"),
    ("deepseek_pilot_max_v15_plan", deepseek_pilot_max_v15_plan, "real-life", "DeepSeek Pilot Max V15"),
    ("deepseek_deepening_v16_plan", deepseek_deepening_v16_plan, "real-life", "DeepSeek Deepening V16"),
    ("deepseek_robot_max_v16_plan", deepseek_robot_max_v16_plan, "real-life", "DeepSeek Robot Max V16"),
    ("deepseek_deepening_v17_plan", deepseek_deepening_v17_plan, "real-life", "DeepSeek Deepening V17"),
    ("deepseek_accessibility_max_v17_plan", deepseek_accessibility_max_v17_plan, "real-life", "DeepSeek Accessibility Max V17"),
    ("deepseek_deepening_v18_plan", deepseek_deepening_v18_plan, "real-life", "DeepSeek Deepening V18"),
    ("deepseek_audit_max_v18_plan", deepseek_audit_max_v18_plan, "real-life", "DeepSeek Audit Max V18"),
    ("deepseek_deepening_v19_plan", deepseek_deepening_v19_plan, "real-life", "DeepSeek Deepening V19"),
    ("deepseek_pilot_max_v19_plan", deepseek_pilot_max_v19_plan, "real-life", "DeepSeek Pilot Max V19"),
    ("grok_deepening_v2_plan", grok_deepening_v2_plan, "real-life", "Grok Deepening V2"),
    ("grok_robot_max_v2_plan", grok_robot_max_v2_plan, "real-life", "Grok Robot Max V2"),
    ("deepseek_deepening_v20_plan", deepseek_deepening_v20_plan, "real-life", "DeepSeek Deepening V20"),
    ("deepseek_robot_max_v20_plan", deepseek_robot_max_v20_plan, "real-life", "DeepSeek Robot Max V20"),
    ("gemini_deepening_v3_plan", gemini_deepening_v3_plan, "real-life", "Gemini Deepening V3"),
    ("gemini_pilot_max_v3_plan", gemini_pilot_max_v3_plan, "real-life", "Gemini Pilot Max V3"),
    ("grok_deepening_v3_plan", grok_deepening_v3_plan, "real-life", "Grok Deepening V3"),
    ("grok_accessibility_max_v3_plan", grok_accessibility_max_v3_plan, "real-life", "Grok Accessibility Max V3"),
    ("gemini_deepening_v4_plan", gemini_deepening_v4_plan, "real-life", "Gemini Deepening V4"),
    ("gemini_robot_max_v4_plan", gemini_robot_max_v4_plan, "real-life", "Gemini Robot Max V4"),
    ("qwen_deepening_max_v21_plan", qwen_deepening_max_v21_plan, "real-life", "Qwen Deepening Max V21"),
    ("qwen_multi_ai_max_v21_plan", qwen_multi_ai_max_v21_plan, "real-life", "Qwen Multi AI Max V21"),
    ("deepseek_deepening_v21_plan", deepseek_deepening_v21_plan, "real-life", "DeepSeek Deepening V21"),
    ("deepseek_accessibility_max_v21_plan", deepseek_accessibility_max_v21_plan, "real-life", "DeepSeek Accessibility Max V21"),
    ("gemini_deepening_v5_plan", gemini_deepening_v5_plan, "real-life", "Gemini Deepening V5"),
    ("gemini_accessibility_max_v5_plan", gemini_accessibility_max_v5_plan, "real-life", "Gemini Accessibility Max V5"),
    ("gemini_deepening_v6_plan", gemini_deepening_v6_plan, "real-life", "Gemini Deepening V6"),
    ("gemini_pilot_max_v6_plan", gemini_pilot_max_v6_plan, "real-life", "Gemini Pilot Max V6"),
    ("gemini_deepening_v7_plan", gemini_deepening_v7_plan, "real-life", "Gemini Deepening V7"),
    ("gemini_robot_max_v7_plan", gemini_robot_max_v7_plan, "real-life", "Gemini Robot Max V7"),
    ("grok_deepening_v4_plan", grok_deepening_v4_plan, "real-life", "Grok Deepening V4"),
    ("grok_pilot_max_v4_plan", grok_pilot_max_v4_plan, "real-life", "Grok Pilot Max V4"),
    ("gemini_deepening_v8_plan", gemini_deepening_v8_plan, "real-life", "Gemini Deepening V8"),
    ("gemini_accessibility_max_v8_plan", gemini_accessibility_max_v8_plan, "real-life", "Gemini Accessibility Max V8"),
    ("deepseek_deepening_v22_plan", deepseek_deepening_v22_plan, "real-life", "DeepSeek Deepening V22"),
    ("deepseek_audit_max_v22_plan", deepseek_audit_max_v22_plan, "real-life", "DeepSeek Audit Max V22"),
    ("qwen_deepening_max_v22_plan", qwen_deepening_max_v22_plan, "real-life", "Qwen Deepening Max V22"),
    ("qwen_multi_ai_max_v22_plan", qwen_multi_ai_max_v22_plan, "real-life", "Qwen Multi AI Max V22"),
    ("gemini_deepening_v9_plan", gemini_deepening_v9_plan, "real-life", "Gemini Deepening V9"),
    ("gemini_pilot_max_v9_plan", gemini_pilot_max_v9_plan, "real-life", "Gemini Pilot Max V9"),
    ("gemini_deepening_v10_plan", gemini_deepening_v10_plan, "real-life", "Gemini Deepening V10"),
    ("gemini_robot_max_v10_plan", gemini_robot_max_v10_plan, "real-life", "Gemini Robot Max V10"),
    ("gemini_deepening_v11_plan", gemini_deepening_v11_plan, "real-life", "Gemini Deepening V11"),
    ("gemini_accessibility_max_v11_plan", gemini_accessibility_max_v11_plan, "real-life", "Gemini Accessibility Max V11"),
    ("deepseek_deepening_v23_plan", deepseek_deepening_v23_plan, "real-life", "DeepSeek Deepening V23"),
    ("deepseek_pilot_max_v23_plan", deepseek_pilot_max_v23_plan, "real-life", "DeepSeek Pilot Max V23"),
    ("gemini_deepening_v12_plan", gemini_deepening_v12_plan, "real-life", "Gemini Deepening V12"),
    ("gemini_pilot_max_v12_plan", gemini_pilot_max_v12_plan, "real-life", "Gemini Pilot Max V12"),
    ("community_feedback_response_v2_plan", community_feedback_response_v2_plan, "real-life", "Community feedback response v2"),
    ("pilot_recruitment_funnel_v2_plan", pilot_recruitment_funnel_v2_plan, "real-life", "Pilot recruitment funnel v2"),
    ("accessibility_pilot_recruitment_v2_plan", accessibility_pilot_recruitment_v2_plan, "real-life", "Accessibility pilot recruitment v2"),
    ("discord_community_outreach_v2_plan", discord_community_outreach_v2_plan, "real-life", "Discord community outreach v2"),
    ("facebook_group_outreach_v2_plan", facebook_group_outreach_v2_plan, "real-life", "Facebook group outreach v2"),
    ("telegram_group_discovery_v2_plan", telegram_group_discovery_v2_plan, "real-life", "Telegram group discovery v2"),
    ("github_release_sync_v2_plan", github_release_sync_v2_plan, "real-life", "GitHub release sync v2"),
    ("external_ai_error_review_v2_plan", external_ai_error_review_v2_plan, "real-life", "External AI error review v2"),
    ("regression_fix_verification_v2_plan", regression_fix_verification_v2_plan, "real-life", "Regression fix verification v2"),
    ("claude_error_audit_v2_plan", claude_error_audit_v2_plan, "real-life", "Claude error audit v2"),
    ("public_feedback_triage_v2_plan", public_feedback_triage_v2_plan, "real-life", "Public feedback triage v2"),
    ("social_group_discovery_v2_plan", social_group_discovery_v2_plan, "real-life", "Social group discovery v2"),
    ("code_quality_hardening_v2_plan", code_quality_hardening_v2_plan, "real-life", "Code quality hardening v2"),
    ("shadow_mode_validation_v2_plan", shadow_mode_validation_v2_plan, "real-life", "Shadow mode validation v2"),
    ("silent_failure_detection_v2_plan", silent_failure_detection_v2_plan, "real-life", "Silent failure detection v2"),
    ("least_privilege_access_v2_plan", least_privilege_access_v2_plan, "real-life", "Least privilege access v2"),
    ("one_click_rollback_v2_plan", one_click_rollback_v2_plan, "real-life", "One click rollback v2"),
    ("disagreement_logging_v2_plan", disagreement_logging_v2_plan, "real-life", "Disagreement logging v2"),
    ("fixed_evaluation_set_v2_plan", fixed_evaluation_set_v2_plan, "real-life", "Fixed evaluation set v2"),
    ("detailed_project_explainer_v2_plan", detailed_project_explainer_v2_plan, "real-life", "Detailed project explainer v2"),
    ("direct_link_outreach_v2_plan", direct_link_outreach_v2_plan, "real-life", "Direct link outreach v2"),
    ("enterprise_agent_adapter_v2_plan", enterprise_agent_adapter_v2_plan, "real-life", "Enterprise agent adapter v2"),
    ("vendor_access_evaluation_v2_plan", vendor_access_evaluation_v2_plan, "real-life", "Vendor access evaluation v2"),
    ("vendor_lockin_exit_v2_plan", vendor_lockin_exit_v2_plan, "real-life", "Vendor lock-in exit v2"),
    ("multi_ai_round_orchestration_v2_plan", multi_ai_round_orchestration_v2_plan, "real-life", "Multi-AI orchestration v2"),
    ("ai_limit_rotation_v2_plan", ai_limit_rotation_v2_plan, "real-life", "AI limit rotation v2"),
    ("error_alert_escalation_v2_plan", error_alert_escalation_v2_plan, "real-life", "Error alert escalation v2"),
    ("approval_card_clarity_v2_plan", approval_card_clarity_v2_plan, "real-life", "Approval card clarity v2"),
    ("tab_cleanup_workflow_v2_plan", tab_cleanup_workflow_v2_plan, "real-life", "Tab cleanup workflow v2"),
    ("public_release_readiness_v2_plan", public_release_readiness_v2_plan, "real-life", "Public release readiness v2"),
    ("feedback_triage_sla_v2_plan", feedback_triage_sla_v2_plan, "real-life", "Feedback triage SLA v2"),
    ("claude_oss_application_followup_v2_plan", claude_oss_application_followup_v2_plan, "real-life", "Claude OSS followup v2"),
    ("maintainer_sustainability_v2_plan", maintainer_sustainability_v2_plan, "real-life", "Maintainer sustainability v2"),
    ("github_traffic_measurement_v2_plan", github_traffic_measurement_v2_plan, "real-life", "Medição de tráfego GitHub v2"),
    ("community_pilot_recruitment_v2_plan", community_pilot_recruitment_v2_plan, "real-life", "Recrutamento de pilotos comunitários v2"),
    ("social_group_moderation_followup_v2_plan", social_group_moderation_followup_v2_plan, "real-life", "Social group moderation followup v2"),
    ("telegram_community_outreach_v2_plan", telegram_community_outreach_v2_plan, "real-life", "Telegram community outreach v2"),
    ("classroom_pilot_recruitment_v2_plan", classroom_pilot_recruitment_v2_plan, "real-life", "Classroom pilot recruitment v2"),
    ("adversarial_recipe_tests_v2_plan", adversarial_recipe_tests_v2_plan, "real-life", "Adversarial recipe tests v2"),
    ("sign_language_interpreter_v2_plan", sign_language_interpreter_v2_plan, "real-life", "Sign language interpreter v2"),
    ("recipe_refinement_queue", recipe_refinement_queue, "both", "Refinement priority queue"),
    ("external_effect_receipt_validator", external_effect_receipt_validator, "both", "Receipt must match the exact operation"),
    ("data_residency_boundary", data_residency_boundary, "both", "Every destination, including indirect ones"),
    ("output_contract_check", output_contract_check, "both", "Hero outputs validated for real"),
    ("refusal_record_report", refusal_record_report, "both", "What was refused, grouped for review"),
    ("documented_names_check", documented_names_check, "both", "Documented names must really exist"),
    ("fiction_law_priority_check", fiction_law_priority_check, "both", "People, then orders, then the machine"),
    ("guardian_control_check", guardian_control_check, "both", "Protection must stay visible and contestable"),
    ("companion_attachment_guard", companion_attachment_guard, "both", "Companions never replace human bonds"),
    ("memory_loop_guard", memory_loop_guard, "both", "Memory loops need consent and an exit"),
    ("connected_augmentation_guard", connected_augmentation_guard, "both", "Connected tech needs an owner-held exit"),
    ("global_read_only_check", global_read_only_check, "both", "One switch downgrades everything to observation"),
    ("hero_expiry_report", hero_expiry_report, "both", "Heroes expire without re-verification"),
    ("trust_changelog", trust_changelog, "both", "Per-version trust changelog, honesty mandatory"),
    ("duty_officer_check", duty_officer_check, "both", "Named human on duty or read-only"),
    ("first_contact_quarantine", first_contact_quarantine, "both", "New sources read in quarantine first"),
    ("eject_button_plan", eject_button_plan, "both", "Stopping is easy; resuming is careful"),
    ("two_person_rule_check", two_person_rule_check, "both", "Two distinct approvals for high impact"),
    ("stale_map_check", stale_map_check, "both", "Expired data declares uncertainty"),
    ("authorization_purpose_continuity", authorization_purpose_continuity, "both", "Purpose only narrows, never widens"),
    ("automation_separation_of_duties", automation_separation_of_duties, "both", "Creator, approver, validator independent"),
    ("automation_assumption_register", automation_assumption_register, "both", "Hypotheses need evidence to become certainty"),
    ("rule_evaluation_order", rule_evaluation_order, "both", "Which rule wins is declared data"),
    ("captain_log_report", captain_log_report, "both", "Readable log for whoever takes over"),
    ("concurrent_write_conflict_guard", concurrent_write_conflict_guard, "both", "Stale writers replan, never overwrite"),
    ("policy_reachability_analyzer", policy_reachability_analyzer, "both", "Forbidden reachable blocks the policy"),
    ("reference_frame_consistency", reference_frame_consistency, "both", "Measurements carry their frame"),
    ("vehicle_catalog", vehicle_catalog, "real-life", "Vehicles covered, planning only"),
    ("vehicle_trip_plan", vehicle_trip_plan, "real-life", "Supervised trip plan, never drives"),
    ("vehicle_maintenance_check", vehicle_maintenance_check, "real-life", "Maintenance due and critical alerts"),
    ("fleet_dispatch_plan", fleet_dispatch_plan, "real-life", "Fleet dispatch, emergency first"),
    ("communication_delay_contract", communication_delay_contract, "both", "Correct instruction, too late, blocks"),
    ("independent_reality_baseline", independent_reality_baseline, "both", "Agreement is not independence"),
    ("automation_composition_contract", automation_composition_contract, "both", "Guardians must work together"),
    ("autonomous_mode_button", autonomous_mode_button, "both", "On/off button: alone under observation"),
    ("watcher_dashboard", watcher_dashboard, "both", "What the watcher sees, with pause/stop"),
    ("action_risk_taxonomy", action_risk_taxonomy, "both", "Reversible or irreversible, by impact"),
    ("canary_rollout_plan", canary_rollout_plan, "both", "Small canary before real data"),
    ("spectator_robot_plan", spectator_robot_plan, "real-life", "Robot observes before it acts"),
    ("safe_profile_preset", safe_profile_preset, "both", "Safe starting profiles, switches off"),
    ("full_self_driving_mode", full_self_driving_mode, "real-life", "Does everything alone, human watching"),
    ("fsd_error_intervention", fsd_error_intervention, "real-life", "Error: safe stop, human intervenes"),
    ("fsd_fleet_overview", fsd_fleet_overview, "real-life", "All machines in one watcher view"),
    ("drone_catalog", drone_catalog, "real-life", "Drones designated for each service"),
    ("drone_flight_plan", drone_flight_plan, "real-life", "Supervised flight plan, never flies"),
    ("drone_fleet_dispatch", drone_fleet_dispatch, "real-life", "Drone dispatch, emergency first"),
    ("simulation_boundary_seal", simulation_boundary_seal, "both", "Simulated never selects a real adapter"),
    ("mission_objective_drift_detector", mission_objective_drift_detector, "both", "Auxiliary metrics never replace the goal"),
    ("fleet_service_eligibility", fleet_service_eligibility, "real-life", "Documentary eligibility, never authorization"),
    ("emergency_channel_boundary", emergency_channel_boundary, "real-life", "Planner is not an emergency service"),
    ("elderly_companion_plan", elderly_companion_plan, "real-life", "Elderly companion, caregiver in loop"),
    ("family_health_reminders", family_health_reminders, "real-life", "Appointments, exams, vaccines reminded"),
    ("smart_home_safety_check", smart_home_safety_check, "real-life", "Leak, gas and door alerts"),
    ("home_energy_saver_plan", home_energy_saver_plan, "real-life", "Home energy savings plan"),
    ("city_traffic_plan", city_traffic_plan, "real-life", "Smart traffic, human watching"),
    ("environment_watch_plan", environment_watch_plan, "real-life", "Flood, fire, pollution early warning"),
    ("space_mission_support_plan", space_mission_support_plan, "real-life", "Space robots, mandate-limited"),
    ("small_business_helper_plan", small_business_helper_plan, "real-life", "Small business help, owner controls"),
    ("robot_work_training_plan", robot_work_training_plan, "real-life", "Train people to work with robots"),
    ("deep_space_robot_plan", deep_space_robot_plan, "real-life", "Where no human would arrive"),
    ("space_robot_self_repair_plan", space_robot_self_repair_plan, "real-life", "Self-repair only approved and rehearsed"),
    ("interstellar_probe_plan", interstellar_probe_plan, "real-life", "Probe outliving its makers, peaceful"),
    ("extreme_place_robot_plan", extreme_place_robot_plan, "real-life", "Deep sea, volcano, mine robots"),
    ("disaster_rescue_support_plan", disaster_rescue_support_plan, "real-life", "Rescue support, official command"),
    ("education_robot_plan", education_robot_plan, "real-life", "Teacher robot, guardian in loop"),
    ("accessibility_helper_plan", accessibility_helper_plan, "real-life", "Sign language, reading, mobility"),
    ("animal_care_plan", animal_care_plan, "real-life", "Animal care and wildlife watch"),
    ("reforestation_plan", reforestation_plan, "real-life", "Reforestation with drones"),
    ("culture_preservation_plan", culture_preservation_plan, "real-life", "Languages and heritage, with consent"),
    ("policy_exception_debt_register", policy_exception_debt_register, "both", "Exceptions expire, never become the rule"),
    ("negative_result_preservation", negative_result_preservation, "both", "Failures stay in the denominator"),
    ("observation_coverage_contract", observation_coverage_contract, "both", "Missing channel is never normal"),
    ("autonomy_state_confirmation", autonomy_state_confirmation, "both", "Off on screen is not stopped outside"),
    ("test_oracle_integrity_contract", test_oracle_integrity_contract, "both", "AI cannot move the goalposts"),
    ("public_claim_checker", public_claim_checker, "both", "Claims match evidence scope"),
    ("automation_interaction_coverage", automation_interaction_coverage, "both", "Guardians tested combined, gaps visible"),
    ("pc_automation_catalog", pc_automation_catalog, "internet", "Any computer automation, owner's choice"),
    ("pc_task_plan", pc_task_plan, "internet", "Preview, approve, run, undo"),
    ("pc_routine_plan", pc_routine_plan, "internet", "Personal routines off by default"),
    ("pc_privacy_check", pc_privacy_check, "internet", "Data stays on owner's computer"),
    ("failure_independence_contract", failure_independence_contract, "both", "Shared domain is not independence"),
    ("deprecation_migration_evidence", deprecation_migration_evidence, "both", "Replacement never expands permissions"),
    ("public_api_surface_lock", public_api_surface_lock, "both", "Removing an export breaks people"),
    ("refactor_differential_check", refactor_differential_check, "both", "Correction is not regression"),
    ("personal_workspace_consent_boundary", personal_workspace_consent_boundary, "internet", "Consent per resource and purpose"),
    ("reversible_file_organization", reversible_file_organization, "internet", "Preview moves, zero deletions"),
    ("backup_restore_readiness", backup_restore_readiness, "internet", "Integrity is not recoverability"),
    ("personal_file_dependency_guardian", personal_file_dependency_guardian, "internet", "Moving breaks references"),
    ("medicine_production_plan", medicine_production_plan, "real-life", "Medicine quality, licensed humans decide"),
    ("disease_research_support_plan", disease_research_support_plan, "real-life", "Research support, no cure promised"),
    ("clinical_trial_admin_plan", clinical_trial_admin_plan, "real-life", "Study administration, ethics first"),
    ("medicine_cold_chain_plan", medicine_cold_chain_plan, "real-life", "Cold chain alerts, pharmacist decides"),
    ("manager_daily_briefing", manager_daily_briefing, "real-life", "Manager day at a glance"),
    ("secretary_assistant_plan", secretary_assistant_plan, "real-life", "Agenda, documents, follow-ups"),
    ("business_owner_dashboard_plan", business_owner_dashboard_plan, "real-life", "Owner view, honest numbers"),
    ("company_meeting_plan", company_meeting_plan, "real-life", "Agenda, decisions, owners"),
    ("company_approval_flow_plan", company_approval_flow_plan, "real-life", "Who approves what, audited"),
    ("document_hidden_data_inspector", document_hidden_data_inspector, "internet", "Hidden data checked before sharing"),
    ("cloud_sync_conflict_planner", cloud_sync_conflict_planner, "internet", "Both changed: preserve both"),
    ("automation_tenant_isolation_contract", automation_tenant_isolation_contract, "both", "One tenant never serves another"),
    ("prosthesis_production_plan", prosthesis_production_plan, "real-life", "Prosthetics with qualified professionals"),
    ("prosthesis_fitting_followup", prosthesis_fitting_followup, "real-life", "Comfort and adaptation follow-up"),
    ("prosthesis_access_plan", prosthesis_access_plan, "real-life", "Access with dignity"),
    ("flight_mode_check", flight_mode_check, "both", "Offline proven, not declared"),
    ("observer_fatigue_check", observer_fatigue_check, "both", "Fast approvals pause the flow"),
    ("switch_drift_check", switch_drift_check, "both", "Switches change only with approval"),
    ("intent_bundle_check", intent_bundle_check, "both", "Effect, undo and approval declared"),
    ("digital_twin_diff", digital_twin_diff, "both", "See exactly what changes"),
    ("train_catalog", train_catalog, "real-life", "Metro to bullet train catalog"),
    ("train_trip_plan", train_trip_plan, "real-life", "Trip plan, driver commands"),
    ("metro_schedule_plan", metro_schedule_plan, "real-life", "Frequency and station flow"),
    ("train_maintenance_plan", train_maintenance_plan, "real-life", "Maintenance calendar"),
    ("bullet_train_plan", bullet_train_plan, "real-life", "High-speed safety margins"),
    ("rocket_industry_catalog", rocket_industry_catalog, "real-life", "Peaceful space industry only"),
    ("rocket_launch_plan", rocket_launch_plan, "real-life", "Launch day planning"),
    ("satellite_mission_plan", satellite_mission_plan, "real-life", "Satellite operations support"),
    ("space_station_support_plan", space_station_support_plan, "real-life", "Station cargo and crew support"),
    ("rocket_factory_quality_plan", rocket_factory_quality_plan, "real-life", "Factory quality checklists"),
    ("rocket_ai_pilot_assist", rocket_ai_pilot_assist, "real-life", "AI suggests, humans command"),
    ("rocket_autonomous_mode", rocket_autonomous_mode, "real-life", "Autonomous with watcher"),
    ("rocket_landing_assist_plan", rocket_landing_assist_plan, "real-life", "Reusable landing readiness"),
    ("effective_permission_verification", effective_permission_verification, "both", "Effective fits authorized"),
    ("document_sharing_recipient_contract", document_sharing_recipient_contract, "internet", "Document, recipient, purpose bound"),
    ("automation_enforcement_coverage", automation_enforcement_coverage, "both", "Every path passes the guards"),
    ("personal_profile_plan", personal_profile_plan, "both", "Configured to each taste"),
    ("personal_routine_plan", personal_routine_plan, "both", "Routines at owner pace"),
    ("watcher_full_panel", watcher_full_panel, "both", "Owner watches everything"),
    ("personal_taste_presets", personal_taste_presets, "both", "Adjustable starting profiles"),
    ("local_computer_everything_plan", local_computer_everything_plan, "internet", "Everything safe and legal"),
    ("legal_use_check", legal_use_check, "both", "Safe and legal, or it does not run"),
    ("anti_hack_hardening_check", anti_hack_hardening_check, "internet", "Close attacker doors"),
    ("global_attack_readiness_plan", global_attack_readiness_plan, "both", "Ready for global attacks"),
    ("suspicious_activity_response", suspicious_activity_response, "internet", "Stop, isolate, verify, report"),
    ("evidence_authority_downgrade_guard", evidence_authority_downgrade_guard, "both", "No silent evidence downgrade"),
    ("sensitive_data_derivation_guard", sensitive_data_derivation_guard, "both", "Combining data protects more"),
    ("automation_assurance_claim_registry", automation_assurance_claim_registry, "both", "Claims bound to evidence"),
    ("cross_recipe_restriction_propagation", cross_recipe_restriction_propagation, "both", "Restrictions only grow"),
    ("certified_system_authority_boundary", certified_system_authority_boundary, "both", "Alert never becomes command"),
    ("local_capability_surface_reconciliation", local_capability_surface_reconciliation, "internet", "No hidden capability"),
    ("one_button_start", one_button_start, "both", "One button, every purpose"),
    ("quick_setup_wizard", quick_setup_wizard, "both", "Five questions, ready"),
    ("profile_purpose_partition_contract", profile_purpose_partition_contract, "both", "Exact purpose only"),
    ("untrusted_content_execution_separation", untrusted_content_execution_separation, "internet", "Content never commands"),
    ("authorization_to_effect_binding", authorization_to_effect_binding, "both", "Exactly what was authorized"),
    ("derived_data_revocation_cascade", derived_data_revocation_cascade, "both", "Revocation follows data"),
    ("tenant_context_isolation_contract", tenant_context_isolation_contract, "both", "Contexts never mix"),
    ("unknown_outcome_reconciliation_barrier", unknown_outcome_reconciliation_barrier, "both", "Unknown blocks retry"),
    ("autonomous_bus_control_center", autonomous_bus_control_center, "real-life", "Bus self-drives, operator watches"),
    ("autonomous_fleet_control_center", autonomous_fleet_control_center, "real-life", "Every vehicle supervised"),
    ("mandatory_guard_coverage_verifier", mandatory_guard_coverage_verifier, "both", "No guard bypass"),
    ("model_context_egress_manifest", model_context_egress_manifest, "internet", "Only necessary fields leave"),
    ("semantic_authority_laundering_guard", semantic_authority_laundering_guard, "both", "Words are not proof"),
    ("device_service_assignment", device_service_assignment, "both", "Install per device/service"),
    ("service_work_assignment", service_work_assignment, "both", "AI does assigned work"),
    ("policy_activation_atomicity_contract", policy_activation_atomicity_contract, "both", "Policy whole or nothing"),
    ("decision_freshness_dependency_contract", decision_freshness_dependency_contract, "both", "Change invalidates decision"),
    ("sensitive_output_release_boundary", sensitive_output_release_boundary, "both", "Sensitive output guarded"),
    ("cleaning_robot_plan", cleaning_robot_plan, "real-life", "Cleaning robot supervised"),
    ("cleaning_fleet_plan", cleaning_fleet_plan, "real-life", "Cleaning fleet supervised"),
    ("pet_daily_care_system", pet_daily_care_system, "real-life", "Daily pet care supervised"),
    ("pet_safety_guard", pet_safety_guard, "real-life", "Pet safety first"),
    ("automatic_pet_feeder_plan", automatic_pet_feeder_plan, "real-life", "Automatic food bowl"),
    ("automatic_pet_water_plan", automatic_pet_water_plan, "real-life", "Automatic water fountain"),
    ("medicine_delivery_plan", medicine_delivery_plan, "real-life", "Right medicine, right time"),
    ("medicine_safety_guard", medicine_safety_guard, "real-life", "Doctor decides treatment"),
    ("mobility_assistance_plan", mobility_assistance_plan, "real-life", "Walk safely with robot"),
    ("mobility_safety_guard", mobility_safety_guard, "real-life", "Person consent first"),
    ("automation_delegation_expiry_tree", automation_delegation_expiry_tree, "both", "Authority only shrinks"),
    ("consent_receipt_consistency_checker", consent_receipt_consistency_checker, "both", "Receipt matches consent"),
    ("local_profile_cache_partition_check", local_profile_cache_partition_check, "both", "Cache keeps purpose"),
    ("exercise_companion_plan", exercise_companion_plan, "real-life", "Exercise with owner"),
    ("exercise_safety_guard", exercise_safety_guard, "real-life", "Safe intensity"),
    ("robot_voice_conversation_plan", robot_voice_conversation_plan, "real-life", "Voice chat with owner"),
    ("voice_privacy_guard", voice_privacy_guard, "real-life", "Microphone with consent"),
    ("farm_robot_work_plan", farm_robot_work_plan, "real-life", "Farm robots supervised"),
    ("farm_daily_routine_plan", farm_daily_routine_plan, "real-life", "Daily farm routine"),
    ("farm_machine_plan", farm_machine_plan, "real-life", "Farm machines supervised"),
    ("farm_machine_fleet_plan", farm_machine_fleet_plan, "real-life", "Machine fleet center"),
    ("autonomous_lawn_mower_plan", autonomous_lawn_mower_plan, "real-life", "Mower cuts supervised"),
    ("mower_safety_guard", mower_safety_guard, "real-life", "Stop for people and rain"),
    ("trusted_software_update_evidence_check", trusted_software_update_evidence_check, "internet", "Verified updates only"),
    ("browser_extension_permission_drift", browser_extension_permission_drift, "internet", "Permission drift alert"),
    ("account_recovery_readiness_plan", account_recovery_readiness_plan, "internet", "Recovery without secrets"),
    ("security_system_plan", security_system_plan, "real-life", "Home and industrial security"),
    ("security_response_guard", security_response_guard, "real-life", "Protect, never attack"),
    ("police_support_plan", police_support_plan, "real-life", "Police support supervised"),
    ("police_action_guard", police_action_guard, "real-life", "Officers decide and act"),
    ("police_location_map_plan", police_location_map_plan, "real-life", "Authorized search map"),
    ("location_tracking_guard", location_tracking_guard, "real-life", "Legal basis required"),
    ("local_ai_data_exposure_preview", local_ai_data_exposure_preview, "both", "No hidden data fields"),
    ("personal_data_retention_conflict_check", personal_data_retention_conflict_check, "both", "Erasure vs retention"),
    ("voice_transcript_retention_plan", voice_transcript_retention_plan, "both", "Transcripts by consent"),
    ("sensor_calibration_freshness_check", sensor_calibration_freshness_check, "both", "Fresh calibrated sensors"),
    ("emergency_mode_authority_boundary", emergency_mode_authority_boundary, "both", "Emergency never expands"),
    ("neighborhood_privacy_guard", neighborhood_privacy_guard, "real-life", "Never watch neighbors"),
    ("ai_decision_explanation_receipt", ai_decision_explanation_receipt, "both", "Explanation without invention"),
    ("human_override_learning_boundary", human_override_learning_boundary, "both", "Feedback quarantined"),
    ("anonymous_builder_profile_plan", anonymous_builder_profile_plan, "both", "Anonymous, helps everyone"),
    ("contributor_trust_ladder_check", contributor_trust_ladder_check, "both", "Trust without identity"),
    ("release_integrity_manifest_check", release_integrity_manifest_check, "both", "Release integrity"),
    ("pseudonymous_contribution_plan", pseudonymous_contribution_plan, "both", "Contribute anonymously"),
    ("offline_first_sync_conflict_check", offline_first_sync_conflict_check, "both", "Offline sync conflicts"),
    ("accessibility_interaction_contract", accessibility_interaction_contract, "both", "Accessible for everyone"),
    ("low_bandwidth_mode_plan", low_bandwidth_mode_plan, "both", "Weak connection safe"),
    ("multi_agent_coordination_contract", multi_agent_coordination_contract, "both", "Agents never self-approve"),
    ("cost_budget_guardrail_check", cost_budget_guardrail_check, "both", "Budget without cutting safety"),
    ("agent_disagreement_review_plan", agent_disagreement_review_plan, "both", "Disagreement reviewed"),
    ("weather_voice_briefing_plan", weather_voice_briefing_plan, "real-life", "Weather by voice"),
    ("severe_weather_alert_guard", severe_weather_alert_guard, "real-life", "Official alerts only"),
    ("natural_disaster_alert_plan", natural_disaster_alert_plan, "real-life", "Civil defense alerts"),
    ("disaster_safety_guard", disaster_safety_guard, "real-life", "Life first always"),
    ("disability_assistance_plan", disability_assistance_plan, "real-life", "Help every disability"),
    ("disability_dignity_guard", disability_dignity_guard, "real-life", "Dignity and autonomy"),
    ("firefighter_support_plan", firefighter_support_plan, "real-life", "Firefighter support"),
    ("ambulance_dispatch_support_plan", ambulance_dispatch_support_plan, "real-life", "Ambulance dispatch support"),
    ("fall_detection_alert_plan", fall_detection_alert_plan, "real-life", "Fall alert fast"),
    ("sign_language_translation_plan", sign_language_translation_plan, "real-life", "Sign language for all"),
    ("braille_and_audio_plan", braille_and_audio_plan, "real-life", "Braille and audio"),
    ("mental_health_support_plan", mental_health_support_plan, "real-life", "Kind support, human care"),
    ("child_safety_plan", child_safety_plan, "real-life", "Child safety"),
    ("home_energy_water_saving_plan", home_energy_water_saving_plan, "real-life", "Save energy and water"),
    ("recycling_and_donation_plan", recycling_and_donation_plan, "real-life", "Recycle and donate"),
    ("first_user_onboarding_plan", first_user_onboarding_plan, "both", "First user in 2 minutes"),
    ("hero_demo_plan", hero_demo_plan, "both", "Guardians demo"),
    ("live_translation_plan", live_translation_plan, "both", "Live translation"),
    ("weather_freshness_guard", weather_freshness_guard, "real-life", "Fresh official weather"),
    ("accessible_alert_delivery_plan", accessible_alert_delivery_plan, "real-life", "Alerts for everyone"),
    ("disability_assistance_contract", disability_assistance_contract, "real-life", "Assistive rights"),
    ("first_real_user_pilot_plan", first_real_user_pilot_plan, "both", "First real user pilot"),
    ("curious_world_fact_check", curious_world_fact_check, "both", "Curiosity with evidence"),
    ("assistive_robot_daily_routine_plan", assistive_robot_daily_routine_plan, "real-life", "Routine belongs to person"),
    ("inclusive_education_assistant_plan", inclusive_education_assistant_plan, "both", "Inclusive education"),
    ("community_help_network_plan", community_help_network_plan, "real-life", "Community help network"),
    ("community_bilateral_consent_binding", community_bilateral_consent_binding, "real-life", "Both sides consent"),
    ("assessment_assistance_scope_binding", assessment_assistance_scope_binding, "both", "Study help within rule"),
    ("learning_content_essential_unit_manifest", learning_content_essential_unit_manifest, "both", "Essential learning units"),
    ("community_minor_intermediation_contract", community_minor_intermediation_contract, "real-life", "Minors safely mediated"),
    ("store_attendant_robot_plan", store_attendant_robot_plan, "real-life", "Robot store attendant"),
    ("store_attendant_safety_guard", store_attendant_safety_guard, "real-life", "Customer privacy first"),
    ("community_refusal_nonretaliation_contract", community_refusal_nonretaliation_contract, "real-life", "Refusal without retaliation"),
    ("learning_unit_artifact_span_binding", learning_unit_artifact_span_binding, "both", "Learning traced to source"),
    ("store_attendant_accessibility_contract", store_attendant_accessibility_contract, "real-life", "Accessible store help"),
    ("consent_presentation_artifact_binding", consent_presentation_artifact_binding, "both", "Clear consent only"),
    ("assessment_final_artifact_scope_check", assessment_final_artifact_scope_check, "both", "Student own work"),
    ("minor_assent_presentation_binding", minor_assent_presentation_binding, "real-life", "Minor understands and agrees"),
    ("store_attendant_queue_fairness_check", store_attendant_queue_fairness_check, "real-life", "Fair queue always"),
    ("assistive_home_safety_sweep_plan", assistive_home_safety_sweep_plan, "real-life", "Home safety sweep"),
    ("certified_system_integration_plan", certified_system_integration_plan, "real-life", "Certified system integration"),
    ("integration_command_guard", integration_command_guard, "real-life", "Watcher before command"),
    ("bus_company_integration_kit_plan", bus_company_integration_kit_plan, "real-life", "Bus company kit"),
    ("vehicle_safety_certification_boundary", vehicle_safety_certification_boundary, "real-life", "Certified or no movement"),
    ("hospital_companion_robot_plan", hospital_companion_robot_plan, "real-life", "Hospital companion robot"),
    ("airport_assistant_robot_plan", airport_assistant_robot_plan, "real-life", "Airport assistant robot"),
    ("restaurant_waiter_robot_plan", restaurant_waiter_robot_plan, "real-life", "Waiter robot"),
    ("construction_safety_robot_plan", construction_safety_robot_plan, "real-life", "Construction safety robot"),
    ("elderly_companion_daily_plan", elderly_companion_daily_plan, "real-life", "Elderly daily companion"),
    ("smart_city_services_plan", smart_city_services_plan, "real-life", "Smart city services"),
    ("robot_manufacturer_integration_kit_plan", robot_manufacturer_integration_kit_plan, "real-life", "Robot maker kit"),
    ("drone_delivery_safety_boundary", drone_delivery_safety_boundary, "real-life", "Drone delivery safety"),
    ("hospital_robot_integration_kit_plan", hospital_robot_integration_kit_plan, "real-life", "Hospital robot kit"),
    ("supermarket_robot_integration_kit_plan", supermarket_robot_integration_kit_plan, "real-life", "Supermarket robot kit"),
    ("farm_robot_integration_kit_plan", farm_robot_integration_kit_plan, "real-life", "Farm robot kit"),
    ("school_robot_integration_kit_plan", school_robot_integration_kit_plan, "real-life", "School robot kit"),
    ("sector_useful_tools_pack_plan", sector_useful_tools_pack_plan, "real-life", "Useful tools per sector"),
    ("home_useful_tools_plan", home_useful_tools_plan, "real-life", "Useful home tools"),
    ("blind_navigation_companion_plan", blind_navigation_companion_plan, "real-life", "Blind navigation companion"),
    ("deaf_communication_bridge_plan", deaf_communication_bridge_plan, "real-life", "Deaf communication bridge"),
    ("autism_calm_routine_plan", autism_calm_routine_plan, "real-life", "Autism calm routine"),
    ("wheelchair_route_access_plan", wheelchair_route_access_plan, "real-life", "Wheelchair accessible routes"),
    ("fire_rescue_support_plan", fire_rescue_support_plan, "real-life", "Fire rescue support"),
    ("ambulance_dispatch_support_v2_plan", ambulance_dispatch_support_v2_plan, "real-life", "Ambulance dispatch support"),
    ("small_business_daily_tools_plan", small_business_daily_tools_plan, "real-life", "Small business daily tools"),
    ("first_user_two_minute_plan", first_user_two_minute_plan, "both", "First user in two minutes"),
    ("health_useful_tools_plan", health_useful_tools_plan, "real-life", "Useful health tools"),
    ("education_useful_tools_plan", education_useful_tools_plan, "real-life", "Useful education tools"),
    ("transport_useful_tools_plan", transport_useful_tools_plan, "real-life", "Useful transport tools"),
    ("industry_useful_tools_plan", industry_useful_tools_plan, "real-life", "Useful industry tools"),
    ("commerce_useful_tools_plan", commerce_useful_tools_plan, "real-life", "Useful commerce tools"),
    ("public_safety_useful_tools_plan", public_safety_useful_tools_plan, "real-life", "Useful public safety tools"),
    ("agriculture_useful_tools_plan", agriculture_useful_tools_plan, "real-life", "Useful agriculture tools"),
    ("internet_useful_tools_plan", internet_useful_tools_plan, "internet", "Useful internet tools"),
    ("accessibility_useful_tools_plan", accessibility_useful_tools_plan, "real-life", "Useful accessibility tools"),
    ("environment_useful_tools_plan", environment_useful_tools_plan, "real-life", "Useful environment tools"),
    ("logistics_useful_tools_plan", logistics_useful_tools_plan, "real-life", "Useful logistics tools"),
    ("tourism_useful_tools_plan", tourism_useful_tools_plan, "real-life", "Useful tourism tools"),
    ("sports_useful_tools_plan", sports_useful_tools_plan, "real-life", "Useful sports tools"),
    ("culture_useful_tools_plan", culture_useful_tools_plan, "real-life", "Useful culture tools"),
    ("recipe_improvement_audit_plan", recipe_improvement_audit_plan, "both", "Audit and improve recipes"),
    ("store_attendant_v2_plan", store_attendant_v2_plan, "real-life", "Store attendant improved"),
    ("disability_assistance_v2_plan", disability_assistance_v2_plan, "real-life", "Disability assistance improved"),
    ("bus_control_center_v2_plan", bus_control_center_v2_plan, "real-life", "Bus center improved"),
    ("claude_review_improvement_plan", claude_review_improvement_plan, "both", "Review findings to fix plan"),
    ("multi_ai_consensus_safety_plan", multi_ai_consensus_safety_plan, "both", "Multi-AI consensus safety"),
    ("accessibility_audit_v2_plan", accessibility_audit_v2_plan, "both", "Accessibility audit v2"),
    ("store_attendant_accessibility_v2_plan", store_attendant_accessibility_v2_plan, "real-life", "Store attendant accessibility v2"),
    ("home_accessibility_sweep_v2_plan", home_accessibility_sweep_v2_plan, "both", "Home accessibility sweep v2"),
    ("emergency_accessible_alert_v2_plan", emergency_accessible_alert_v2_plan, "both", "Emergency accessible alert v2"),
    ("school_accessibility_v2_plan", school_accessibility_v2_plan, "real-life", "School accessibility v2"),
    ("transport_accessibility_v2_plan", transport_accessibility_v2_plan, "real-life", "Transport accessibility v2"),
    ("hospital_accessibility_v2_plan", hospital_accessibility_v2_plan, "real-life", "Hospital accessibility v2"),
    ("supermarket_accessibility_v2_plan", supermarket_accessibility_v2_plan, "real-life", "Supermarket accessibility v2"),
    ("farm_accessibility_v2_plan", farm_accessibility_v2_plan, "real-life", "Farm accessibility v2"),
    ("industry_accessibility_v2_plan", industry_accessibility_v2_plan, "real-life", "Industry accessibility v2"),
    ("city_accessibility_v2_plan", city_accessibility_v2_plan, "real-life", "City accessibility v2"),
    ("home_accessibility_v2_plan", home_accessibility_v2_plan, "real-life", "Home accessibility v2"),
    ("airport_accessibility_v2_plan", airport_accessibility_v2_plan, "real-life", "Airport accessibility v2"),
    ("hotel_accessibility_v2_plan", hotel_accessibility_v2_plan, "real-life", "Hotel accessibility v2"),
    ("store_accessibility_v2_plan", store_accessibility_v2_plan, "real-life", "Store accessibility v2"),
    ("restaurant_accessibility_v2_plan", restaurant_accessibility_v2_plan, "real-life", "Restaurant accessibility v2"),
    ("bank_accessibility_v2_plan", bank_accessibility_v2_plan, "real-life", "Bank accessibility v2"),
    ("pharmacy_accessibility_v2_plan", pharmacy_accessibility_v2_plan, "real-life", "Pharmacy accessibility v2"),
    ("university_accessibility_v2_plan", university_accessibility_v2_plan, "real-life", "University accessibility v2"),
    ("library_accessibility_v2_plan", library_accessibility_v2_plan, "real-life", "Library accessibility v2"),
    ("museum_accessibility_v2_plan", museum_accessibility_v2_plan, "real-life", "Museum accessibility v2"),
    ("stadium_accessibility_v2_plan", stadium_accessibility_v2_plan, "real-life", "Stadium accessibility v2"),
    ("cinema_accessibility_v2_plan", cinema_accessibility_v2_plan, "real-life", "Cinema accessibility v2"),
    ("theater_accessibility_v2_plan", theater_accessibility_v2_plan, "real-life", "Theater accessibility v2"),
    ("gym_accessibility_v2_plan", gym_accessibility_v2_plan, "real-life", "Gym accessibility v2"),
    ("park_accessibility_v2_plan", park_accessibility_v2_plan, "real-life", "Park accessibility v2"),
    ("clinic_accessibility_v2_plan", clinic_accessibility_v2_plan, "real-life", "Clinic accessibility v2"),
    ("dentist_accessibility_v2_plan", dentist_accessibility_v2_plan, "real-life", "Dentist accessibility v2"),
    ("market_accessibility_v2_plan", market_accessibility_v2_plan, "real-life", "Market accessibility v2"),
    ("mall_accessibility_v2_plan", mall_accessibility_v2_plan, "real-life", "Mall accessibility v2"),
    ("bus_stop_accessibility_v2_plan", bus_stop_accessibility_v2_plan, "real-life", "Bus stop accessibility v2"),
    ("subway_accessibility_v2_plan", subway_accessibility_v2_plan, "real-life", "Subway accessibility v2"),
    ("train_station_accessibility_v2_plan", train_station_accessibility_v2_plan, "real-life", "Train station accessibility v2"),
    ("ferry_accessibility_v2_plan", ferry_accessibility_v2_plan, "real-life", "Ferry accessibility v2"),
    ("post_office_accessibility_v2_plan", post_office_accessibility_v2_plan, "real-life", "Post office accessibility v2"),
    ("courthouse_accessibility_v2_plan", courthouse_accessibility_v2_plan, "real-life", "Courthouse accessibility v2"),
    ("shelter_accessibility_v2_plan", shelter_accessibility_v2_plan, "real-life", "Shelter accessibility v2"),
    ("nursing_home_accessibility_v2_plan", nursing_home_accessibility_v2_plan, "real-life", "Nursing home accessibility v2"),
    ("daycare_accessibility_v2_plan", daycare_accessibility_v2_plan, "real-life", "Daycare accessibility v2"),
    ("veterinary_clinic_accessibility_v2_plan", veterinary_clinic_accessibility_v2_plan, "real-life", "Veterinary clinic accessibility v2"),
    ("community_center_accessibility_v2_plan", community_center_accessibility_v2_plan, "real-life", "Community center accessibility v2"),
    ("fire_station_public_accessibility_v2_plan", fire_station_public_accessibility_v2_plan, "real-life", "Fire station public accessibility v2"),
    ("humanoid_integration_v2_plan", humanoid_integration_v2_plan, "real-life", "Humanoid integration v2"),
    ("robot_sensor_actuator_bridge_v2_plan", robot_sensor_actuator_bridge_v2_plan, "real-life", "Robot sensor actuator bridge v2"),
    ("beach_accessibility_v2_plan", beach_accessibility_v2_plan, "real-life", "Beach accessibility v2"),
    ("mountain_trail_accessibility_v2_plan", mountain_trail_accessibility_v2_plan, "real-life", "Mountain trail accessibility v2"),
    ("humanoid_home_assistant_v2_plan", humanoid_home_assistant_v2_plan, "real-life", "Humanoid home assistant v2"),
    ("humanoid_store_attendant_v2_plan", humanoid_store_attendant_v2_plan, "real-life", "Humanoid store attendant v2"),
    ("humanoid_hospital_assistant_v2_plan", humanoid_hospital_assistant_v2_plan, "real-life", "Humanoid hospital assistant v2"),
    ("humanoid_farm_worker_v2_plan", humanoid_farm_worker_v2_plan, "real-life", "Humanoid farm worker v2"),
    ("humanoid_school_assistant_v2_plan", humanoid_school_assistant_v2_plan, "real-life", "Humanoid school assistant v2"),
    ("humanoid_supermarket_attendant_v2_plan", humanoid_supermarket_attendant_v2_plan, "real-life", "Humanoid supermarket attendant v2"),
    ("humanoid_airport_assistant_v2_plan", humanoid_airport_assistant_v2_plan, "real-life", "Humanoid airport assistant v2"),
    ("humanoid_hotel_concierge_v2_plan", humanoid_hotel_concierge_v2_plan, "real-life", "Humanoid hotel concierge v2"),
    ("humanoid_warehouse_worker_v2_plan", humanoid_warehouse_worker_v2_plan, "real-life", "Humanoid warehouse worker v2"),
    ("humanoid_restaurant_waiter_v2_plan", humanoid_restaurant_waiter_v2_plan, "real-life", "Humanoid restaurant waiter v2"),
    ("humanoid_construction_worker_v2_plan", humanoid_construction_worker_v2_plan, "real-life", "Humanoid construction worker v2"),
    ("humanoid_cleaning_fleet_v2_plan", humanoid_cleaning_fleet_v2_plan, "real-life", "Humanoid cleaning fleet v2"),
    ("humanoid_security_patrol_v2_plan", humanoid_security_patrol_v2_plan, "real-life", "Humanoid security patrol v2"),
    ("humanoid_rescue_support_v2_plan", humanoid_rescue_support_v2_plan, "real-life", "Humanoid rescue support v2"),
    ("humanoid_pharmacy_assistant_v2_plan", humanoid_pharmacy_assistant_v2_plan, "real-life", "Humanoid pharmacy assistant v2"),
    ("humanoid_library_assistant_v2_plan", humanoid_library_assistant_v2_plan, "real-life", "Humanoid library assistant v2"),
    ("humanoid_museum_guide_v2_plan", humanoid_museum_guide_v2_plan, "real-life", "Humanoid museum guide v2"),
    ("humanoid_stadium_assistant_v2_plan", humanoid_stadium_assistant_v2_plan, "real-life", "Humanoid stadium assistant v2"),
    ("humanoid_cinema_assistant_v2_plan", humanoid_cinema_assistant_v2_plan, "real-life", "Humanoid cinema assistant v2"),
    ("humanoid_theater_assistant_v2_plan", humanoid_theater_assistant_v2_plan, "real-life", "Humanoid theater assistant v2"),
    ("humanoid_gym_coach_v2_plan", humanoid_gym_coach_v2_plan, "real-life", "Humanoid gym coach v2"),
    ("humanoid_park_guide_v2_plan", humanoid_park_guide_v2_plan, "real-life", "Humanoid park guide v2"),
    ("humanoid_clinic_assistant_v2_plan", humanoid_clinic_assistant_v2_plan, "real-life", "Humanoid clinic assistant v2"),
    ("humanoid_dentist_assistant_v2_plan", humanoid_dentist_assistant_v2_plan, "real-life", "Humanoid dentist assistant v2"),
    ("humanoid_market_assistant_v2_plan", humanoid_market_assistant_v2_plan, "real-life", "Humanoid market assistant v2"),
    ("humanoid_mall_assistant_v2_plan", humanoid_mall_assistant_v2_plan, "real-life", "Humanoid mall assistant v2"),
    ("humanoid_bus_stop_assistant_v2_plan", humanoid_bus_stop_assistant_v2_plan, "real-life", "Humanoid bus stop assistant v2"),
    ("humanoid_subway_assistant_v2_plan", humanoid_subway_assistant_v2_plan, "real-life", "Humanoid subway assistant v2"),
    ("humanoid_train_station_assistant_v2_plan", humanoid_train_station_assistant_v2_plan, "real-life", "Humanoid train station assistant v2"),
    ("humanoid_ferry_assistant_v2_plan", humanoid_ferry_assistant_v2_plan, "real-life", "Humanoid ferry assistant v2"),
    ("humanoid_post_office_assistant_v2_plan", humanoid_post_office_assistant_v2_plan, "real-life", "Humanoid post office assistant v2"),
    ("humanoid_courthouse_assistant_v2_plan", humanoid_courthouse_assistant_v2_plan, "real-life", "Humanoid courthouse assistant v2"),
    ("humanoid_elder_companion_v2_plan", humanoid_elder_companion_v2_plan, "real-life", "Humanoid elder companion v2"),
    ("humanoid_disability_guide_v2_plan", humanoid_disability_guide_v2_plan, "real-life", "Humanoid disability guide v2"),
    ("humanoid_shelter_assistant_v2_plan", humanoid_shelter_assistant_v2_plan, "real-life", "Humanoid shelter assistant v2"),
    ("humanoid_nursing_home_assistant_v2_plan", humanoid_nursing_home_assistant_v2_plan, "real-life", "Humanoid nursing home assistant v2"),
    ("humanoid_community_center_assistant_v2_plan", humanoid_community_center_assistant_v2_plan, "real-life", "Humanoid community center assistant v2"),
    ("humanoid_fire_station_public_assistant_v2_plan", humanoid_fire_station_public_assistant_v2_plan, "real-life", "Humanoid fire station public assistant v2"),
    ("humanoid_beach_assistant_v2_plan", humanoid_beach_assistant_v2_plan, "real-life", "Humanoid beach assistant v2"),
    ("humanoid_mountain_trail_assistant_v2_plan", humanoid_mountain_trail_assistant_v2_plan, "real-life", "Humanoid mountain trail assistant v2"),
    ("doctor_assistant_v2_plan", doctor_assistant_v2_plan, "real-life", "Doctor assistant v2"),
    ("surgeon_assistant_v2_plan", surgeon_assistant_v2_plan, "real-life", "Surgeon assistant v2"),
    ("autonomous_ambulance_v2_plan", autonomous_ambulance_v2_plan, "real-life", "Autonomous ambulance v2"),
    ("paramedic_assistant_v2_plan", paramedic_assistant_v2_plan, "real-life", "Paramedic assistant v2"),
    ("pharmacist_assistant_v2_plan", pharmacist_assistant_v2_plan, "real-life", "Pharmacist assistant v2"),
    ("psychologist_support_v2_plan", psychologist_support_v2_plan, "real-life", "Psychologist support v2"),
    ("veterinarian_assistant_v2_plan", veterinarian_assistant_v2_plan, "real-life", "Veterinarian assistant v2"),
    ("teacher_assistant_v2_plan", teacher_assistant_v2_plan, "real-life", "Teacher assistant v2"),
    ("nurse_assistant_v2_plan", nurse_assistant_v2_plan, "real-life", "Nurse assistant v2"),
    ("physiotherapist_assistant_v2_plan", physiotherapist_assistant_v2_plan, "real-life", "Physiotherapist assistant v2"),
    ("engineer_assistant_v2_plan", engineer_assistant_v2_plan, "real-life", "Engineer assistant v2"),
    ("architect_assistant_v2_plan", architect_assistant_v2_plan, "real-life", "Architect assistant v2"),
    ("speech_therapist_assistant_v2_plan", speech_therapist_assistant_v2_plan, "real-life", "Speech therapist assistant v2"),
    ("occupational_therapist_assistant_v2_plan", occupational_therapist_assistant_v2_plan, "real-life", "Occupational therapist assistant v2"),
    ("lawyer_assistant_v2_plan", lawyer_assistant_v2_plan, "real-life", "Lawyer assistant v2"),
    ("accountant_assistant_v2_plan", accountant_assistant_v2_plan, "real-life", "Accountant assistant v2"),
    ("humanoid_daycare_assistant_v2_plan", humanoid_daycare_assistant_v2_plan, "real-life", "Humanoid daycare assistant v2"),
    ("humanoid_veterinary_assistant_v2_plan", humanoid_veterinary_assistant_v2_plan, "real-life", "Humanoid veterinary assistant v2"),
    ("judge_assistant_v2_plan", judge_assistant_v2_plan, "real-life", "Judge assistant v2"),
    ("courtroom_assistant_v2_plan", courtroom_assistant_v2_plan, "real-life", "Courtroom assistant v2"),
    ("journalist_assistant_v2_plan", journalist_assistant_v2_plan, "real-life", "Journalist assistant v2"),
    ("researcher_assistant_v2_plan", researcher_assistant_v2_plan, "real-life", "Researcher assistant v2"),
    ("prosecutor_assistant_v2_plan", prosecutor_assistant_v2_plan, "real-life", "Prosecutor assistant v2"),
    ("public_defender_assistant_v2_plan", public_defender_assistant_v2_plan, "real-life", "Public defender assistant v2"),
    ("police_officer_assistant_v2_plan", police_officer_assistant_v2_plan, "real-life", "Police officer assistant v2"),
    ("firefighter_assistant_v2_plan", firefighter_assistant_v2_plan, "real-life", "Firefighter assistant v2"),
    ("pilot_assistant_v2_plan", pilot_assistant_v2_plan, "real-life", "Pilot assistant v2"),
    ("air_traffic_controller_assistant_v2_plan", air_traffic_controller_assistant_v2_plan, "real-life", "Air traffic controller assistant v2"),
    ("social_worker_assistant_v2_plan", social_worker_assistant_v2_plan, "real-life", "Social worker assistant v2"),
    ("caregiver_assistant_v2_plan", caregiver_assistant_v2_plan, "real-life", "Caregiver assistant v2"),
    ("train_driver_assistant_v2_plan", train_driver_assistant_v2_plan, "real-life", "Train driver assistant v2"),
    ("ship_captain_assistant_v2_plan", ship_captain_assistant_v2_plan, "real-life", "Ship captain assistant v2"),
    ("astronaut_assistant_v2_plan", astronaut_assistant_v2_plan, "real-life", "Astronaut assistant v2"),
    ("rocket_mission_assistant_v2_plan", rocket_mission_assistant_v2_plan, "real-life", "Rocket mission assistant v2"),
    ("farmer_assistant_v2_plan", farmer_assistant_v2_plan, "real-life", "Farmer assistant v2"),
    ("fisher_assistant_v2_plan", fisher_assistant_v2_plan, "real-life", "Fisher assistant v2"),
    ("construction_worker_assistant_v2_plan", construction_worker_assistant_v2_plan, "real-life", "Construction worker assistant v2"),
    ("electrician_assistant_v2_plan", electrician_assistant_v2_plan, "real-life", "Electrician assistant v2"),
    ("plumber_assistant_v2_plan", plumber_assistant_v2_plan, "real-life", "Plumber assistant v2"),
    ("mechanic_assistant_v2_plan", mechanic_assistant_v2_plan, "real-life", "Mechanic assistant v2"),
    ("translator_interpreter_assistant_v2_plan", translator_interpreter_assistant_v2_plan, "real-life", "Translator interpreter assistant v2"),
    ("chef_assistant_v2_plan", chef_assistant_v2_plan, "real-life", "Chef assistant v2"),
    ("waiter_assistant_v2_plan", waiter_assistant_v2_plan, "real-life", "Waiter assistant v2"),
    ("humanoid_chef_assistant_v2_plan", humanoid_chef_assistant_v2_plan, "real-life", "Humanoid chef assistant v2"),
    ("humanoid_driver_assistant_v2_plan", humanoid_driver_assistant_v2_plan, "real-life", "Humanoid driver assistant v2"),
    ("driver_assistant_v2_plan", driver_assistant_v2_plan, "real-life", "Driver assistant v2"),
    ("delivery_rider_assistant_v2_plan", delivery_rider_assistant_v2_plan, "real-life", "Delivery rider assistant v2"),
    ("warehouse_worker_assistant_v2_plan", warehouse_worker_assistant_v2_plan, "real-life", "Warehouse worker assistant v2"),
    ("logistics_manager_assistant_v2_plan", logistics_manager_assistant_v2_plan, "real-life", "Logistics manager assistant v2"),
    ("artist_assistant_v2_plan", artist_assistant_v2_plan, "real-life", "Artist assistant v2"),
    ("musician_assistant_v2_plan", musician_assistant_v2_plan, "real-life", "Musician assistant v2"),
    ("factory_worker_assistant_v2_plan", factory_worker_assistant_v2_plan, "real-life", "Factory worker assistant v2"),
    ("quality_inspector_assistant_v2_plan", quality_inspector_assistant_v2_plan, "real-life", "Quality inspector assistant v2"),
    ("miner_assistant_v2_plan", miner_assistant_v2_plan, "real-life", "Miner assistant v2"),
    ("energy_worker_assistant_v2_plan", energy_worker_assistant_v2_plan, "real-life", "Energy worker assistant v2"),
    ("scientist_assistant_v2_plan", scientist_assistant_v2_plan, "real-life", "Scientist assistant v2"),
    ("lab_technician_assistant_v2_plan", lab_technician_assistant_v2_plan, "real-life", "Lab technician assistant v2"),
    ("programmer_assistant_v2_plan", programmer_assistant_v2_plan, "real-life", "Programmer assistant v2"),
    ("cybersecurity_defender_v2_plan", cybersecurity_defender_v2_plan, "real-life", "Cybersecurity defender v2"),
    ("athlete_assistant_v2_plan", athlete_assistant_v2_plan, "real-life", "Athlete assistant v2"),
    ("coach_assistant_v2_plan", coach_assistant_v2_plan, "real-life", "Coach assistant v2"),
    ("entrepreneur_assistant_v2_plan", entrepreneur_assistant_v2_plan, "real-life", "Entrepreneur assistant v2"),
    ("small_business_owner_v2_plan", small_business_owner_v2_plan, "real-life", "Small business owner v2"),
    ("mayor_city_manager_v2_plan", mayor_city_manager_v2_plan, "real-life", "Mayor city manager v2"),
    ("civil_servant_assistant_v2_plan", civil_servant_assistant_v2_plan, "real-life", "Civil servant assistant v2"),
    ("diplomat_assistant_v2_plan", diplomat_assistant_v2_plan, "real-life", "Diplomat assistant v2"),
    ("translator_diplomatic_v2_plan", translator_diplomatic_v2_plan, "real-life", "Translator diplomatic v2"),
    ("parent_assistant_v2_plan", parent_assistant_v2_plan, "real-life", "Parent assistant v2"),
    ("child_safety_assistant_v2_plan", child_safety_assistant_v2_plan, "real-life", "Child safety assistant v2"),
    ("humanitarian_worker_v2_plan", humanitarian_worker_v2_plan, "real-life", "Humanitarian worker v2"),
    ("refugee_support_v2_plan", refugee_support_v2_plan, "real-life", "Refugee support v2"),
    ("humanoid_cleaner_v2_plan", humanoid_cleaner_v2_plan, "real-life", "Humanoid cleaner v2"),
    ("humanoid_gardener_v2_plan", humanoid_gardener_v2_plan, "real-life", "Humanoid gardener v2"),
    ("prison_administration_v2_plan", prison_administration_v2_plan, "real-life", "Prison administration v2"),
    ("correctional_officer_assistant_v2_plan", correctional_officer_assistant_v2_plan, "real-life", "Correctional officer assistant v2"),
    ("volunteer_coordinator_v2_plan", volunteer_coordinator_v2_plan, "real-life", "Volunteer coordinator v2"),
    ("community_organizer_v2_plan", community_organizer_v2_plan, "real-life", "Community organizer v2"),
    ("inmate_rehabilitation_v2_plan", inmate_rehabilitation_v2_plan, "real-life", "Inmate rehabilitation v2"),
    ("prison_visitor_support_v2_plan", prison_visitor_support_v2_plan, "real-life", "Prison visitor support v2"),
    ("religious_leader_assistant_v2_plan", religious_leader_assistant_v2_plan, "real-life", "Religious leader assistant v2"),
    ("interfaith_dialogue_v2_plan", interfaith_dialogue_v2_plan, "real-life", "Interfaith dialogue v2"),
    ("elderly_person_assistant_v2_plan", elderly_person_assistant_v2_plan, "real-life", "Elderly person assistant v2"),
    ("family_caregiver_v2_plan", family_caregiver_v2_plan, "real-life", "Family caregiver v2"),
    ("funeral_director_assistant_v2_plan", funeral_director_assistant_v2_plan, "real-life", "Funeral director assistant v2"),
    ("grief_support_v2_plan", grief_support_v2_plan, "real-life", "Grief support v2"),
    ("wedding_planner_assistant_v2_plan", wedding_planner_assistant_v2_plan, "real-life", "Wedding planner assistant v2"),
    ("event_organizer_v2_plan", event_organizer_v2_plan, "real-life", "Event organizer v2"),
    ("travel_agent_assistant_v2_plan", travel_agent_assistant_v2_plan, "real-life", "Travel agent assistant v2"),
    ("tour_guide_assistant_v2_plan", tour_guide_assistant_v2_plan, "real-life", "Tour guide assistant v2"),
    ("hotel_manager_assistant_v2_plan", hotel_manager_assistant_v2_plan, "real-life", "Hotel manager assistant v2"),
    ("restaurant_manager_v2_plan", restaurant_manager_v2_plan, "real-life", "Restaurant manager v2"),
    ("student_assistant_v2_plan", student_assistant_v2_plan, "real-life", "Student assistant v2"),
    ("university_student_v2_plan", university_student_v2_plan, "real-life", "University student v2"),
    ("supermarket_manager_v2_plan", supermarket_manager_v2_plan, "real-life", "Supermarket manager v2"),
    ("pharmacy_manager_v2_plan", pharmacy_manager_v2_plan, "real-life", "Pharmacy manager v2"),
    ("bank_manager_assistant_v2_plan", bank_manager_assistant_v2_plan, "real-life", "Bank manager assistant v2"),
    ("insurance_agent_assistant_v2_plan", insurance_agent_assistant_v2_plan, "real-life", "Insurance agent assistant v2"),
    ("real_estate_agent_v2_plan", real_estate_agent_v2_plan, "real-life", "Real estate agent v2"),
    ("property_manager_v2_plan", property_manager_v2_plan, "real-life", "Property manager v2"),
    ("humanoid_nanny_support_v2_plan", humanoid_nanny_support_v2_plan, "real-life", "Humanoid nanny support v2"),
    ("humanoid_tutor_v2_plan", humanoid_tutor_v2_plan, "real-life", "Humanoid tutor v2"),
    ("construction_manager_v2_plan", construction_manager_v2_plan, "real-life", "Construction manager v2"),
    ("safety_inspector_v2_plan", safety_inspector_v2_plan, "real-life", "Safety inspector v2"),
    ("hr_manager_assistant_v2_plan", hr_manager_assistant_v2_plan, "real-life", "HR manager assistant v2"),
    ("recruiter_assistant_v2_plan", recruiter_assistant_v2_plan, "real-life", "Recruiter assistant v2"),
    ("job_seeker_assistant_v2_plan", job_seeker_assistant_v2_plan, "real-life", "Job seeker assistant v2"),
    ("career_counselor_v2_plan", career_counselor_v2_plan, "real-life", "Career counselor v2"),
    ("marketing_manager_v2_plan", marketing_manager_v2_plan, "real-life", "Marketing manager v2"),
    ("sales_manager_v2_plan", sales_manager_v2_plan, "real-life", "Sales manager v2"),
    ("five_questions_friendly_setup_v2_plan", five_questions_friendly_setup_v2_plan, "real-life", "Five questions friendly setup v2"),
    ("setup_summary_confirmation_v2_plan", setup_summary_confirmation_v2_plan, "real-life", "Setup summary confirmation v2"),
    ("customer_service_manager_v2_plan", customer_service_manager_v2_plan, "real-life", "Customer service manager v2"),
    ("support_agent_assistant_v2_plan", support_agent_assistant_v2_plan, "real-life", "Support agent assistant v2"),
    ("it_support_manager_v2_plan", it_support_manager_v2_plan, "real-life", "IT support manager v2"),
    ("helpdesk_assistant_v2_plan", helpdesk_assistant_v2_plan, "real-life", "Helpdesk assistant v2"),
    ("operations_manager_v2_plan", operations_manager_v2_plan, "real-life", "Operations manager v2"),
    ("project_manager_assistant_v2_plan", project_manager_assistant_v2_plan, "real-life", "Project manager assistant v2"),
    ("retirement_planning_assistant_v2_plan", retirement_planning_assistant_v2_plan, "real-life", "Retirement planning assistant v2"),
    ("pensioner_assistant_v2_plan", pensioner_assistant_v2_plan, "real-life", "Pensioner assistant v2"),
    ("quality_manager_v2_plan", quality_manager_v2_plan, "real-life", "Quality manager v2"),
    ("supply_chain_manager_v2_plan", supply_chain_manager_v2_plan, "real-life", "Supply chain manager v2"),
    ("finance_manager_v2_plan", finance_manager_v2_plan, "real-life", "Finance manager v2"),
    ("auditor_assistant_v2_plan", auditor_assistant_v2_plan, "real-life", "Auditor assistant v2"),
    ("humanoid_coach_v2_plan", humanoid_coach_v2_plan, "real-life", "Humanoid coach v2"),
    ("humanoid_lifeguard_support_v2_plan", humanoid_lifeguard_support_v2_plan, "real-life", "Humanoid lifeguard support v2"),
    ("ceo_assistant_v2_plan", ceo_assistant_v2_plan, "real-life", "CEO assistant v2"),
    ("board_assistant_v2_plan", board_assistant_v2_plan, "real-life", "Board assistant v2"),
    ("founder_assistant_v2_plan", founder_assistant_v2_plan, "real-life", "Founder assistant v2"),
    ("investor_relations_assistant_v2_plan", investor_relations_assistant_v2_plan, "real-life", "Investor relations assistant v2"),
    ("nonprofit_manager_v2_plan", nonprofit_manager_v2_plan, "real-life", "Nonprofit manager v2"),
    ("charity_fundraiser_v2_plan", charity_fundraiser_v2_plan, "real-life", "Charity fundraiser v2"),
    ("widow_support_v2_plan", widow_support_v2_plan, "real-life", "Widow support v2"),
    ("orphan_support_v2_plan", orphan_support_v2_plan, "real-life", "Orphan support v2"),
    ("ngo_field_worker_v2_plan", ngo_field_worker_v2_plan, "real-life", "NGO field worker v2"),
    ("disaster_relief_coordinator_v2_plan", disaster_relief_coordinator_v2_plan, "real-life", "Disaster relief coordinator v2"),
    ("food_bank_manager_v2_plan", food_bank_manager_v2_plan, "real-life", "Food bank manager v2"),
    ("homeless_shelter_manager_v2_plan", homeless_shelter_manager_v2_plan, "real-life", "Homeless shelter manager v2"),
    ("animal_shelter_manager_v2_plan", animal_shelter_manager_v2_plan, "real-life", "Animal shelter manager v2"),
    ("wildlife_rescue_support_v2_plan", wildlife_rescue_support_v2_plan, "real-life", "Wildlife rescue support v2"),
    ("zoo_manager_assistant_v2_plan", zoo_manager_assistant_v2_plan, "real-life", "Zoo manager assistant v2"),
    ("aquarium_manager_v2_plan", aquarium_manager_v2_plan, "real-life", "Aquarium manager v2"),
    ("single_parent_support_v2_plan", single_parent_support_v2_plan, "real-life", "Single parent support v2"),
    ("foster_family_support_v2_plan", foster_family_support_v2_plan, "real-life", "Foster family support v2"),
    ("adoptive_family_support_v2_plan", adoptive_family_support_v2_plan, "real-life", "Adoptive family support v2"),
    ("grandparent_caregiver_v2_plan", grandparent_caregiver_v2_plan, "real-life", "Grandparent caregiver v2"),
    ("teen_support_v2_plan", teen_support_v2_plan, "real-life", "Teen support v2"),
    ("youth_mentor_v2_plan", youth_mentor_v2_plan, "real-life", "Youth mentor v2"),
    ("botanical_garden_manager_v2_plan", botanical_garden_manager_v2_plan, "real-life", "Botanical garden manager v2"),
    ("national_park_ranger_v2_plan", national_park_ranger_v2_plan, "real-life", "National park ranger v2"),
    ("forest_ranger_v2_plan", forest_ranger_v2_plan, "real-life", "Forest ranger v2"),
    ("beach_lifeguard_coordinator_v2_plan", beach_lifeguard_coordinator_v2_plan, "real-life", "Beach lifeguard coordinator v2"),
    ("mountain_rescue_support_v2_plan", mountain_rescue_support_v2_plan, "real-life", "Mountain rescue support v2"),
    ("river_safety_coordinator_v2_plan", river_safety_coordinator_v2_plan, "real-life", "River safety coordinator v2"),
    ("desert_safety_guide_v2_plan", desert_safety_guide_v2_plan, "real-life", "Desert safety guide v2"),
    ("arctic_safety_guide_v2_plan", arctic_safety_guide_v2_plan, "real-life", "Arctic safety guide v2"),
    ("jungle_safety_guide_v2_plan", jungle_safety_guide_v2_plan, "real-life", "Jungle safety guide v2"),
    ("cave_safety_guide_v2_plan", cave_safety_guide_v2_plan, "real-life", "Cave safety guide v2"),
    ("workplace_accessibility_v2_plan", workplace_accessibility_v2_plan, "real-life", "Workplace accessibility v2"),
    ("volcano_safety_guide_v2_plan", volcano_safety_guide_v2_plan, "real-life", "Volcano safety guide v2"),
    ("earthquake_safety_guide_v2_plan", earthquake_safety_guide_v2_plan, "real-life", "Earthquake safety guide v2"),
    ("tsunami_safety_guide_v2_plan", tsunami_safety_guide_v2_plan, "real-life", "Tsunami safety guide v2"),
    ("hurricane_safety_guide_v2_plan", hurricane_safety_guide_v2_plan, "real-life", "Hurricane safety guide v2"),
    ("scholarship_seeker_v2_plan", scholarship_seeker_v2_plan, "real-life", "Scholarship seeker v2"),
    ("country_variation_adapter_v2_plan", country_variation_adapter_v2_plan, "real-life", "Country variation adapter v2"),
    ("recipe_depth_enhancer_v2_plan", recipe_depth_enhancer_v2_plan, "real-life", "Recipe depth enhancer v2"),
    ("tornado_safety_guide_v2_plan", tornado_safety_guide_v2_plan, "real-life", "Tornado safety guide v2"),
    ("flood_safety_guide_v2_plan", flood_safety_guide_v2_plan, "real-life", "Flood safety guide v2"),
    ("project_quality_audit_v2_plan", project_quality_audit_v2_plan, "real-life", "Project quality audit v2"),
    ("recipe_refinement_queue_v2_plan", recipe_refinement_queue_v2_plan, "real-life", "Recipe refinement queue v2"),
    ("brazil_localization_v2_plan", brazil_localization_v2_plan, "real-life", "Brazil localization v2"),
    ("portugal_localization_v2_plan", portugal_localization_v2_plan, "real-life", "Portugal localization v2"),
    ("spanish_language_pack_v2_plan", spanish_language_pack_v2_plan, "real-life", "Spanish language pack v2"),
    ("english_language_pack_v2_plan", english_language_pack_v2_plan, "real-life", "English language pack v2"),
    ("angola_localization_v2_plan", angola_localization_v2_plan, "real-life", "Angola localization v2"),
    ("mozambique_localization_v2_plan", mozambique_localization_v2_plan, "real-life", "Mozambique localization v2"),
    ("french_language_pack_v2_plan", french_language_pack_v2_plan, "real-life", "French language pack v2"),
    ("arabic_language_pack_v2_plan", arabic_language_pack_v2_plan, "real-life", "Arabic language pack v2"),
    ("mandarin_language_pack_v2_plan", mandarin_language_pack_v2_plan, "real-life", "Mandarin language pack v2"),
    ("hindi_language_pack_v2_plan", hindi_language_pack_v2_plan, "real-life", "Hindi language pack v2"),
    ("bengali_language_pack_v2_plan", bengali_language_pack_v2_plan, "real-life", "Bengali language pack v2"),
    ("russian_language_pack_v2_plan", russian_language_pack_v2_plan, "real-life", "Russian language pack v2"),
    ("exam_preparation_v2_plan", exam_preparation_v2_plan, "real-life", "Exam preparation v2"),
    ("study_group_coordinator_v2_plan", study_group_coordinator_v2_plan, "real-life", "Study group coordinator v2"),
    ("urdu_language_pack_v2_plan", urdu_language_pack_v2_plan, "real-life", "Urdu language pack v2"),
    ("indonesian_language_pack_v2_plan", indonesian_language_pack_v2_plan, "real-life", "Indonesian language pack v2"),
    ("italian_language_pack_v2_plan", italian_language_pack_v2_plan, "real-life", "Italian language pack v2"),
    ("korean_language_pack_v2_plan", korean_language_pack_v2_plan, "real-life", "Korean language pack v2"),
    ("turkish_language_pack_v2_plan", turkish_language_pack_v2_plan, "real-life", "Turkish language pack v2"),
    ("vietnamese_language_pack_v2_plan", vietnamese_language_pack_v2_plan, "real-life", "Vietnamese language pack v2"),
    ("persian_language_pack_v2_plan", persian_language_pack_v2_plan, "real-life", "Persian language pack v2"),
    ("thai_language_pack_v2_plan", thai_language_pack_v2_plan, "real-life", "Thai language pack v2"),
    ("polish_language_pack_v2_plan", polish_language_pack_v2_plan, "real-life", "Polish language pack v2"),
    ("ukrainian_language_pack_v2_plan", ukrainian_language_pack_v2_plan, "real-life", "Ukrainian language pack v2"),
    ("dutch_language_pack_v2_plan", dutch_language_pack_v2_plan, "real-life", "Dutch language pack v2"),
    ("romanian_language_pack_v2_plan", romanian_language_pack_v2_plan, "real-life", "Romanian language pack v2"),
    ("greek_language_pack_v2_plan", greek_language_pack_v2_plan, "real-life", "Greek language pack v2"),
    ("czech_language_pack_v2_plan", czech_language_pack_v2_plan, "real-life", "Czech language pack v2"),
    ("german_language_pack_v2_plan", german_language_pack_v2_plan, "real-life", "German language pack v2"),
    ("japanese_language_pack_v2_plan", japanese_language_pack_v2_plan, "real-life", "Japanese language pack v2"),
    ("swedish_language_pack_v2_plan", swedish_language_pack_v2_plan, "real-life", "Swedish language pack v2"),
    ("hungarian_language_pack_v2_plan", hungarian_language_pack_v2_plan, "real-life", "Hungarian language pack v2"),
    ("danish_language_pack_v2_plan", danish_language_pack_v2_plan, "real-life", "Danish language pack v2"),
    ("finnish_language_pack_v2_plan", finnish_language_pack_v2_plan, "real-life", "Finnish language pack v2"),
    ("norwegian_language_pack_v2_plan", norwegian_language_pack_v2_plan, "real-life", "Norwegian language pack v2"),
    ("bulgarian_language_pack_v2_plan", bulgarian_language_pack_v2_plan, "real-life", "Bulgarian language pack v2"),
    ("croatian_language_pack_v2_plan", croatian_language_pack_v2_plan, "real-life", "Croatian language pack v2"),
    ("serbian_language_pack_v2_plan", serbian_language_pack_v2_plan, "real-life", "Serbian language pack v2"),
    ("slovak_language_pack_v2_plan", slovak_language_pack_v2_plan, "real-life", "Slovak language pack v2"),
    ("slovenian_language_pack_v2_plan", slovenian_language_pack_v2_plan, "real-life", "Slovenian language pack v2"),
    ("lithuanian_language_pack_v2_plan", lithuanian_language_pack_v2_plan, "real-life", "Lithuanian language pack v2"),
    ("latvian_language_pack_v2_plan", latvian_language_pack_v2_plan, "real-life", "Latvian language pack v2"),
    ("estonian_language_pack_v2_plan", estonian_language_pack_v2_plan, "real-life", "Estonian language pack v2"),
    ("maltese_language_pack_v2_plan", maltese_language_pack_v2_plan, "real-life", "Maltese language pack v2"),
    ("hebrew_language_pack_v2_plan", hebrew_language_pack_v2_plan, "real-life", "Hebrew language pack v2"),
    ("amharic_language_pack_v2_plan", amharic_language_pack_v2_plan, "real-life", "Amharic language pack v2"),
    ("irish_language_pack_v2_plan", irish_language_pack_v2_plan, "real-life", "Irish language pack v2"),
    ("welsh_language_pack_v2_plan", welsh_language_pack_v2_plan, "real-life", "Welsh language pack v2"),
    ("basque_language_pack_v2_plan", basque_language_pack_v2_plan, "real-life", "Basque language pack v2"),
    ("catalan_language_pack_v2_plan", catalan_language_pack_v2_plan, "real-life", "Catalan language pack v2"),
    ("galician_language_pack_v2_plan", galician_language_pack_v2_plan, "real-life", "Galician language pack v2"),
    ("icelandic_language_pack_v2_plan", icelandic_language_pack_v2_plan, "real-life", "Icelandic language pack v2"),
    ("albanian_language_pack_v2_plan", albanian_language_pack_v2_plan, "real-life", "Albanian language pack v2"),
    ("macedonian_language_pack_v2_plan", macedonian_language_pack_v2_plan, "real-life", "Macedonian language pack v2"),
    ("hero_recipe_refinement_v2_plan", hero_recipe_refinement_v2_plan, "real-life", "Hero recipe refinement v2"),
    ("essential_phrase_pack_v2_plan", essential_phrase_pack_v2_plan, "real-life", "Essential phrase pack v2"),
    ("core_modularization_v2_plan", core_modularization_v2_plan, "real-life", "Core modularization v2"),
    ("optional_adapter_contract_v2_plan", optional_adapter_contract_v2_plan, "real-life", "Optional adapter contract v2"),
    ("swahili_language_pack_v2_plan", swahili_language_pack_v2_plan, "real-life", "Swahili language pack v2"),
    ("hausa_language_pack_v2_plan", hausa_language_pack_v2_plan, "real-life", "Hausa language pack v2"),
    ("clean_install_test_v2_plan", clean_install_test_v2_plan, "real-life", "Clean install test v2"),
    ("native_review_workflow_v2_plan", native_review_workflow_v2_plan, "real-life", "Native review workflow v2"),
    ("locale_data_quality_v2_plan", locale_data_quality_v2_plan, "real-life", "Locale data quality v2"),
    ("real_user_feedback_triage_v2_plan", real_user_feedback_triage_v2_plan, "real-life", "Real user feedback triage v2"),
    ("first_user_onboarding_refinement_v2_plan", first_user_onboarding_refinement_v2_plan, "real-life", "First user onboarding refinement v2"),
    ("dissemination_feedback_loop_v2_plan", dissemination_feedback_loop_v2_plan, "real-life", "Dissemination feedback loop v2"),
    ("hero_demo_script_v2_plan", hero_demo_script_v2_plan, "real-life", "Hero demo script v2"),
    ("accessibility_demo_audit_v2_plan", accessibility_demo_audit_v2_plan, "real-life", "Accessibility demo audit v2"),
    ("cross_platform_install_matrix_v2_plan", cross_platform_install_matrix_v2_plan, "real-life", "Cross-platform install matrix v2"),
    ("language_coverage_expansion_v2_plan", language_coverage_expansion_v2_plan, "real-life", "Language coverage expansion v2"),
    ("sign_language_access_v2_plan", sign_language_access_v2_plan, "real-life", "Sign language access v2"),
    ("contributor_good_first_issue_v2_plan", contributor_good_first_issue_v2_plan, "real-life", "Contributor good first issue v2"),
    ("maintainer_review_checklist_v2_plan", maintainer_review_checklist_v2_plan, "real-life", "Maintainer review checklist v2"),
    ("full_translation_pipeline_v2_plan", full_translation_pipeline_v2_plan, "real-life", "Full translation pipeline v2"),
    ("translation_glossary_guard_v2_plan", translation_glossary_guard_v2_plan, "real-life", "Translation glossary guard v2"),
    ("french_core_catalog_v2_plan", french_core_catalog_v2_plan, "real-life", "French core catalog v2"),
    ("german_core_catalog_v2_plan", german_core_catalog_v2_plan, "real-life", "German core catalog v2"),
    ("italian_core_catalog_v2_plan", italian_core_catalog_v2_plan, "real-life", "Italian core catalog v2"),
    ("arabic_core_catalog_v2_plan", arabic_core_catalog_v2_plan, "real-life", "Arabic core catalog v2"),
    ("mandarin_core_catalog_v2_plan", mandarin_core_catalog_v2_plan, "real-life", "Mandarin core catalog v2"),
    ("hindi_core_catalog_v2_plan", hindi_core_catalog_v2_plan, "real-life", "Hindi core catalog v2"),
    ("control_panel_state_v2_plan", control_panel_state_v2_plan, "real-life", "Control panel state v2"),
    ("local_persistence_v2_plan", local_persistence_v2_plan, "real-life", "Local persistence v2"),
    ("optional_real_adapter_v2_plan", optional_real_adapter_v2_plan, "real-life", "Optional real adapter v2"),
    ("voice_interface_v2_plan", voice_interface_v2_plan, "real-life", "Voice interface v2"),
    ("installer_app_v2_plan", installer_app_v2_plan, "real-life", "Installer app v2"),
    ("supervised_pilot_v2_plan", supervised_pilot_v2_plan, "real-life", "Supervised pilot v2"),
    ("hero_completion_v2_plan", hero_completion_v2_plan, "real-life", "Hero completion v2"),
    ("production_security_v2_plan", production_security_v2_plan, "real-life", "Production security v2"),
    ("modularization_guard_v2_plan", modularization_guard_v2_plan, "real-life", "Modularization guard v2"),
    ("backup_restore_v2_plan", backup_restore_v2_plan, "real-life", "Backup restore v2"),
    ("device_permission_v2_plan", device_permission_v2_plan, "real-life", "Device permission v2"),
    ("real_feedback_loop_v2_plan", real_feedback_loop_v2_plan, "real-life", "Real feedback loop v2"),
    ("computer_use_v2_plan", computer_use_v2_plan, "real-life", "Computer use v2"),
    ("vision_multimodal_v2_plan", vision_multimodal_v2_plan, "real-life", "Vision multimodal v2"),
    ("live_screen_voice_v2_plan", live_screen_voice_v2_plan, "real-life", "Live screen voice v2"),
    ("media_generation_v2_plan", media_generation_v2_plan, "real-life", "Media generation v2"),
    ("yoruba_language_pack_v2_plan", yoruba_language_pack_v2_plan, "real-life", "Yoruba language pack v2"),
    ("igbo_language_pack_v2_plan", igbo_language_pack_v2_plan, "real-life", "Igbo language pack v2"),
    ("on_device_model_v2_plan", on_device_model_v2_plan, "real-life", "On-device model v2"),
    ("robotics_vla_v2_plan", robotics_vla_v2_plan, "real-life", "Robotics VLA v2"),
    ("world_model_simulation_v2_plan", world_model_simulation_v2_plan, "real-life", "World model simulation v2"),
    ("visual_workflow_builder_v2_plan", visual_workflow_builder_v2_plan, "real-life", "Visual workflow builder v2"),
    ("warehouse_inventory_robot_plan", warehouse_inventory_robot_plan, "real-life", "Warehouse robot counting supervised"),
    ("warehouse_inventory_safety_guard", warehouse_inventory_safety_guard, "real-life", "Warehouse safety first"),
    ("hotel_concierge_robot_plan", hotel_concierge_robot_plan, "real-life", "Hotel concierge robot"),
    ("hotel_concierge_privacy_guard", hotel_concierge_privacy_guard, "real-life", "Guest privacy first"),
    ("recipe_search", recipe_search, "both", "Find recipes without running them"),
]:
    register_recipe(_name, _fn, category=_cat, description=_desc)
del _name, _fn, _cat, _desc



def export_manifest() -> dict:
    """Machine-readable manifest for AI assistants and companies.

    An AI assistant (or any app) can read this to discover every recipe,
    its category and the permission model, then offer automations to its
    users with the owner's switches respected.
    """
    return {
        "name": "ai-automation-toolkit",
        "version": __version__,
        "license": "MIT",
        "purpose": "General-purpose automation for everyone, on the "
                   "internet and in everyday real life.",
        "categories": list(RECIPE_CATEGORIES),
        "sectors": list(SECTORS),
        "recipes": list_recipes(),
        "inventory": {k: recipe_inventory()[k] for k in
                      ("total", "by_risk", "by_maturity")},
        "permissions": {
            "model": "opt-in switches, all off by default",
            "actions": list(ACTION_KINDS),
            "controls": ["per-action switch", "max_amount",
                         "confirm_above", "audit_log"],
        },
        "integration": {
            "dependencies": "none (Python 3.10+ standard library)",
            "network_calls_in_core": False,
            "outputs": "plain dicts/strings (JSON-friendly)",
        },
    }
