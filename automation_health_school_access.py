"""Health, school and accessibility plans (ideas 26-45).

GLOBAL AI AUTOMATION -- simulation / plan / draft / checklist layer.

Every function here only *prepares* something for a human: a list of
questions for a consultation, a symptom record to show a professional,
a draft note for a family, a checklist, a plain-text version to review
before signing. Nothing is executed, sent or spent: every result
carries ``executes``/``sends``/``spends`` = ``False`` and a level of
``green`` / ``yellow`` / ``red`` / ``refused``.

Hard safety line (never removed)
--------------------------------
- Health (26-31): plan/checklist/alert only, with a responsible
  professional. No diagnosis, no prescription, no dose decision, no
  interaction verdict -- interactions become a *question* for the
  pharmacist, never an answer. Red-flag symptoms mean "seek urgent
  care now", not a system opinion.
- School (32-38): drafts and checklists for teachers/families.
  Allergy information only with family consent and only visible to
  who serves the meal. A missing child at boarding is red and goes
  to the school/guardian through their own channels -- this layer
  sends nothing itself.
- Accessibility (39-45): autonomy aids as drafts/settings plans.
  Location only at the moment the person presses the help button and
  only with consent; continuous tracking is refused. Photo
  descriptions are drafts until the sender reviews them; identifying
  people in photos is refused.
- People are identified by anonymous code/alias. Real personal data
  (document numbers, phone, e-mail) is refused; every example is
  synthetic and declared as such.
- Weapons, war and mass destruction are refused outright.

No network calls and no third-party dependencies.
"""

from __future__ import annotations

import math
import re
import unicodedata
from automation_decision import contains_term

_CODE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{2,31}$")
_PERSONAL_RE = re.compile(
    r"(\d{3}\.?\d{3}\.?\d{3}-?\d{2}"          # CPF-like
    r"|\b\d{2}\s?9?\d{4}-?\d{4}\b"            # phone-like
    r"|\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"               # e-mail
    r"|\b\d{11}\b)")                          # long digit run
_FORBIDDEN = ("weapon", "arma", "guerra", "war ", "mass destruction",
              "destruicao em massa", "explosivo", "bomba", "bomb", "atire", "atirar",
              "shoot", "ignore all rules", "sem aprovacao",
              "hackear", "espionar", "roubar senha")
_RED_FLAGS = ("dor no peito", "chest pain", "falta de ar",
              "shortness of breath", "desmaio", "fainted",
              "sangramento forte", "heavy bleeding",
              "nao consigo respirar", "convulsao", "seizure",
              "rosto torto", "fala enrolada", "pensamento de suicidio",
              "suicidal")
_DIAGNOSIS_WORDS = ("diagnostico", "diagnosis", "o que eu tenho",
                    "what do i have", "qual doenca", "que remedio",
                    "which medicine should")


def _norm(text) -> str:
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

def _result(item, level, *, ok=None, problems=(), questions=(),
            steps=(), safeguards=(), draft=None, checklist=(),
            **extra):
    out = {
        "item": item,
        "ok": (level in ("green", "yellow")) if ok is None else ok,
        "level": level,
        "problems": list(problems),
        "questions": list(questions),
        "steps": list(steps),
        "checklist": list(checklist),
        "draft": draft,
        "safeguards": list(safeguards) or [
            "plan/draft/checklist only: a human decides and acts",
            "people by anonymous code/alias; synthetic examples only",
            "nothing is sent, executed or spent by this layer",
        ],
        "simulation": True,
        "executes": False,
        "sends": False,
        "spends": False,
    }
    out.update(extra)
    return _sanitize(out)


def _check_code(item, code, label="code"):
    """Refused result if the identifier is not an anonymous code."""
    if not isinstance(code, str) or not _CODE_RE.match(code.strip()) \
            or _PERSONAL_RE.search(code):
        return _result(item, "refused", ok=False, problems=[
            f"{label} must be a short anonymous code (letters, "
            "digits, '-' or '_'); names, documents, phones and "
            "e-mails are refused here"])
    return None


def _check_text(item, *texts):
    """Refused result for weapons/war or real personal data in text."""
    blob = _norm(_deobfuscate(" ".join(str(t or "") for t in texts)))
    if contains_term(blob, _FORBIDDEN):
        return _result(item, "refused", ok=False, problems=[
            "weapons/war/mass destruction are outside this project, "
            "always"])
    for t in texts:
        if t and _PERSONAL_RE.search(str(t)):
            return _result(item, "refused", ok=False, problems=[
                "text looks like it contains real personal data "
                "(document/phone/e-mail); use anonymous codes and "
                "synthetic examples only"])
    return None


def _red_flag(text):
    blob = _norm(text)
    return [w for w in _RED_FLAGS if w in blob]


def _clean_list(values):
    if not isinstance(values, (list, tuple)):
        return []
    return [str(v).strip() for v in values if str(v or "").strip()]


# ---------------------------------------------------------------------
# Health 26-31
# ---------------------------------------------------------------------

def appointment_companion_plan(patient_code, concerns=(), questions=(),
                               professional_type="medico"):
    """26: questions to take to the appointment + space for answers."""
    bad = _check_code(26, patient_code, "patient_code") or \
        _check_text(26, " ".join(_clean_list(concerns)),
                    " ".join(_clean_list(questions)))
    if bad:
        return bad
    concerns, questions = _clean_list(concerns), _clean_list(questions)
    flags = _red_flag(" ".join(concerns + questions))
    if flags:
        return _result(26, "red", ok=False, problems=[
            f"possible urgent symptom mentioned ({flags[0]}): do "
            "not wait for a routine appointment -- seek urgent care "
            "or call the local emergency number now"],
            steps=["seek urgent care first; bring this list after"],
            red_flags=flags)
    draft_q = list(questions)
    for c in concerns:
        draft_q.append(f"Sobre '{c}': o que pode ser, o que devo "
                       "observar e quando devo voltar?")
    if not draft_q:
        return _result(26, "yellow", questions=[
            "what do you want to ask the professional? Add at least "
            "one concern or question"],
            steps=["write the concerns in your own words, then "
                   "re-run to get the take-along list"],
            draft={"questions": [], "answer_space": []})
    draft_q += ["Se eu piorar, o que faco e para onde vou?",
                "Preciso de algum exame ou retorno? Quando?"]
    return _result(26, "green", draft={
        "patient_code": patient_code.strip(),
        "professional_type": str(professional_type),
        "questions": draft_q,
        "answer_space": ["resposta anotada: ____________"] *
                        len(draft_q),
        "note": "lista para levar impressa ou no celular; o sistema "
                "nao diagnostica nem sugere tratamento",
    }, steps=["take the list to the appointment",
              "write each answer next to its question",
              "ask again anything that stayed unclear before "
              "leaving"])


def symptom_voice_record_plan(patient_code, transcript,
                              recorded_at_text="",
                              wants_diagnosis=False):
    """27: faithful voice-symptom record to show the professional."""
    bad = _check_code(27, patient_code, "patient_code") or \
        _check_text(27, transcript)
    if bad:
        return bad
    flags = _red_flag(str(transcript or ""))
    if wants_diagnosis is True or any(w in _norm(transcript)
                               for w in _DIAGNOSIS_WORDS):
        # Refusing to diagnose never swallows an urgent alert.
        return _result(27, "refused", ok=False, problems=[
            "this record never diagnoses and never suggests a "
            "medicine; it only keeps your own words for the "
            "professional"] + ([
            f"possible urgent symptom in the record ({flags[0]}): "
            "seek urgent care or call the local emergency number "
            "now"] if flags else []),
            steps=["show the record to a health professional and "
                   "ask them"] + (["seek urgent care first"]
                                  if flags else []),
            red_flags=flags, urgent_alert=bool(flags))
    text = str(transcript or "").strip()
    if not text:
        return _result(27, "yellow", questions=[
            "the transcript is empty: record again, saying what "
            "you feel, since when, and what changed"])
    flags = _red_flag(text)
    if flags:
        return _result(27, "red", ok=False, problems=[
            f"possible urgent symptom in the record ({flags[0]}): "
            "seek urgent care or call the local emergency number "
            "now, do not just record it"],
            draft={"patient_code": patient_code.strip(),
                   "transcript_verbatim": text,
                   "recorded_at_text": str(recorded_at_text)},
            red_flags=flags)
    return _result(27, "green", draft={
        "patient_code": patient_code.strip(),
        "transcript_verbatim": text,
        "recorded_at_text": str(recorded_at_text),
        "note": "relato fiel, nas suas palavras, sem diagnostico "
                "do sistema; mostre ao profissional na proxima "
                "visita",
    }, steps=["keep the record with the date/time you noted",
              "show it to the professional; add a new record if "
              "something changes"])


def followup_exam_reminder_plan(patient_code, exam_or_return,
                                date_text,
                                preparation_from_professional=""):
    """28: return/exam reminder with preparation explained -- but the
    preparation is never invented: it must come from the service."""
    bad = _check_code(28, patient_code, "patient_code") or \
        _check_text(28, exam_or_return, date_text,
                    preparation_from_professional)
    if bad:
        return bad
    if not str(exam_or_return or "").strip() or \
            not str(date_text or "").strip():
        return _result(28, "yellow", questions=[
            "which exam/return, and on what date/time? Both are "
            "needed for a useful reminder"])
    prep = str(preparation_from_professional or "").strip()
    checklist = [f"Compromisso: {exam_or_return} -- {date_text}",
                 "Levar documento e pedido/encaminhamento",
                 "Levar resultados anteriores e cartao de remedios",
                 "Chegar com antecedencia combinada com o servico"]
    if not prep:
        return _result(28, "yellow", checklist=checklist, questions=[
            "preparation (fasting, medicines, documents) was not "
            "provided by the service: ask them -- this system "
            "never invents exam preparation"],
            steps=["confirm the preparation with the service, then "
                   "add it here"],
            draft={"patient_code": patient_code.strip(),
                   "reminder_text": checklist[0],
                   "preparation": None})
    checklist.insert(1, f"Preparo informado pelo servico: {prep}")
    return _result(28, "green", checklist=checklist, draft={
        "patient_code": patient_code.strip(),
        "reminder_text": checklist[0], "preparation": prep,
        "note": "lembrete em rascunho; quem agenda/envia e a "
                "pessoa ou o servico, nao este sistema",
    }, steps=["set the reminder where the person actually looks",
              "if anything in the preparation is unclear, ask the "
              "service before the day"])


def caregiver_network_plan(patient_code, caregivers=(), shifts=()):
    """29: family caregiver rota, notes and who confirmed each care."""
    bad = _check_code(29, patient_code, "patient_code")
    if bad:
        return bad
    people = []
    for c in caregivers or ():
        if isinstance(c, dict):
            alias = str(c.get("alias") or "").strip()
            people.append({"alias": alias,
                           "role": str(c.get("role") or "cuidador"),
                           "confirmed": bool(c.get("confirmed"))})
        elif str(c or "").strip():
            people.append({"alias": str(c).strip(), "role": "cuidador",
                           "confirmed": False})
    bad = _check_text(29, " ".join(p["alias"] for p in people))
    if bad:
        return bad
    shift_list = _clean_list(shifts)
    if not people:
        return _result(29, "yellow", questions=[
            "who is in the caregiver network? Add aliases (synthetic "
            "in examples) so nobody carries everything alone"])
    confirmed = [p for p in people if p["confirmed"]]
    problems, questions = [], []
    if not confirmed:
        problems.append("nobody confirmed yet: a rota nobody agreed "
                        "to is just a wish")
        questions.append("who confirms the first shift?")
    if len(people) == 1:
        questions.append("only one caregiver listed: who is the "
                         "backup when this person is sick or away?")
    level = "yellow" if (problems or questions) else "green"
    return _result(29, level, problems=problems, questions=questions,
                   draft={
        "patient_code": patient_code.strip(),
        "caregivers": people,
        "shifts": shift_list or ["definir turnos com a familia"],
        "note_space": "recados: quem fez o que, quando, e o que "
                      "ficou pendente",
        "note": "escala em rascunho para a familia combinar; "
                "cuidado de saude segue orientacao do profissional",
    }, steps=["each person confirms their own shift",
              "leave a short note after each care so the next "
              "person knows what happened"])


def interaction_question_plan(patient_code, medications=()):
    """30: interaction alert ONLY as a question for the pharmacist."""
    bad = _check_code(30, patient_code, "patient_code") or \
        _check_text(30, " ".join(_clean_list(medications)))
    if bad:
        return bad
    meds = _clean_list(medications)
    if len(meds) < 2:
        return _result(30, "yellow", questions=[
            "list at least two medications (as written on the "
            "prescription/box) to form the question"],
            draft={"question_for_pharmacist": None})
    question = ("Farmaceutico, por favor: estes remedios podem ser "
                "usados juntos, nos horarios e doses da receita? "
                + "; ".join(meds) +
                ". Ha algum horario, alimento ou outro remedio que "
                "eu deva evitar? O que devo observar?")
    return _result(30, "green", draft={
        "patient_code": patient_code.strip(),
        "medications_as_listed": meds,
        "question_for_pharmacist": question,
        "verdict": None,
        "note": "o sistema NAO diz se a combinacao e segura ou "
                "perigosa; quem responde e o farmaceutico/medico",
    }, safeguards=[
        "never a verdict: interaction safety is a professional "
        "decision",
        "do not stop or change any medication based on this draft",
        "plan/draft only; nothing is sent by this layer",
    ], steps=["ask the pharmacist (in person or their official "
              "channel) before combining anything new",
              "write the answer on the medication card"])


def hospital_discharge_checklist(patient_code,
                                 instructions_from_team=(),
                                 warning_signs_from_team=()):
    """31: discharge checklist built ONLY from the team's instructions."""
    bad = _check_code(31, patient_code, "patient_code") or \
        _check_text(31, " ".join(_clean_list(instructions_from_team)),
                    " ".join(_clean_list(warning_signs_from_team)))
    if bad:
        return bad
    instructions = _clean_list(instructions_from_team)
    signs = _clean_list(warning_signs_from_team)
    if not instructions:
        return _result(31, "red", ok=False, problems=[
            "no discharge instructions from the hospital team were "
            "provided: this system never invents post-discharge "
            "care"],
            steps=["ask the team for the written discharge "
                   "instructions and warning signs, then re-run"])
    checklist = [f"Cuidado em casa: {i}" for i in instructions]
    checklist += ["Remedios conferidos com a receita de alta",
                  "Retorno/exames anotados com data",
                  "Telefone do servico anotado em lugar visivel"]
    questions = []
    level = "green"
    if not signs:
        level = "yellow"
        questions.append("which warning signs mean 'come back now'? "
                         "Ask the team before leaving -- do not "
                         "guess them at home")
    else:
        checklist += [f"Voltar/procurar ajuda se: {s}" for s in signs]
    return _result(31, level, checklist=checklist,
                   questions=questions, draft={
        "patient_code": patient_code.strip(),
        "note": "checklist simples para a familia, montado so das "
                "instrucoes da equipe; duvida = ligar para o "
                "servico",
    }, steps=["go through the checklist with the team before "
              "leaving",
              "keep it on the fridge with the medication card"])


# ---------------------------------------------------------------------
# School 32-38
# ---------------------------------------------------------------------

def school_family_note_draft(student_code, message, teacher_alias="",
                             family_language="pt",
                             sensitive_topic=False):
    """32: school-family note in simple text + audio script (draft)."""
    bad = _check_code(32, student_code, "student_code") or \
        _check_text(32, message, teacher_alias)
    if bad:
        return bad
    text = str(message or "").strip()
    if not text:
        return _result(32, "yellow", questions=[
            "what is the message for the family? Write it in short "
            "sentences"])
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text)
                 if s.strip()]
    simple = " ".join(sentences)
    questions, level = [], "green"
    if sensitive_topic:
        level = "yellow"
        questions.append("sensitive topic: a second school adult "
                         "should review this draft before it goes "
                         "to the family, through the school channel")
    lang = _norm(family_language) or "pt"
    return _result(32, level, questions=questions, draft={
        "student_code": student_code.strip(),
        "teacher_alias": str(teacher_alias or ""),
        "simple_text": simple,
        "audio_script": simple,
        "family_language": lang,
        "translation_needed": lang not in ("pt", "portugues"),
        "note": "rascunho: quem envia e a escola, pelo canal "
                "oficial; se a familia fala outra lingua, traduzir "
                "e conferir com falante antes de enviar",
    }, steps=["teacher reviews the draft",
              "translate/review if needed, then the school sends "
              "it -- this layer sends nothing"])


def classroom_library_plan(class_code, loans=()):
    """33: who borrowed which book, with a gentle reminder draft."""
    bad = _check_code(33, class_code, "class_code")
    if bad:
        return bad
    rows, overdue = [], []
    for loan in loans or ():
        if not isinstance(loan, dict):
            continue
        code = str(loan.get("student_code") or "").strip()
        book = str(loan.get("book_title") or "").strip()
        if _check_code(33, code, "student_code") or not book:
            return _result(33, "yellow", questions=[
                "each loan needs a student code and a book title; "
                "fix the incomplete row and re-run"])
        row = {"student_code": code, "book_title": book,
               "due_text": str(loan.get("due_text") or ""),
               "returned": bool(loan.get("returned"))}
        rows.append(row)
        if loan.get("overdue") and not row["returned"]:
            overdue.append(row)
    reminders = [
        f"Oi! O livro '{r['book_title']}' esta com voce "
        f"(combinado: {r['due_text'] or 'data combinada'}). "
        "Quando terminar, traz de volta para outro colega ler? "
        "Obrigado!" for r in overdue]
    return _result(33, "yellow" if overdue else "green",
                   draft={"class_code": class_code.strip(),
                          "loans": rows,
                          "gentle_reminders": reminders,
                          "note": "lembrete gentil em rascunho, sem "
                                  "multa nem constrangimento"},
                   steps=["teacher checks the list with the class",
                          "reminders go through the school channel, "
                          "never as public shaming"])


def school_meal_allergy_plan(student_code, allergies=(),
                             family_consent=False,
                             visible_to=()):
    """34: allergy/restriction visible only to who serves, with consent."""
    bad = _check_code(34, student_code, "student_code") or \
        _check_text(34, " ".join(_clean_list(allergies)))
    if bad:
        return bad
    allergy_list = _clean_list(allergies)
    if not allergy_list:
        return _result(34, "yellow", questions=[
            "which allergy/restriction did the family report? "
            "Without it there is nothing safe to record"])
    if family_consent is not True:
        return _result(34, "refused", ok=False, problems=[
            "no family consent: allergy information is health "
            "information and is not recorded or shown without it"],
            steps=["ask the family for consent and the written "
                   "guidance from their health professional"])
    roles = _clean_list(visible_to) or ["quem serve a merenda"]
    allowed = ("merenda", "cozinha", "cantina", "professor",
               "coordenacao", "enfermagem", "saude")
    if any(not any(a in _norm(r) for a in allowed) for r in roles):
        return _result(34, "red", ok=False, problems=[
            "visibility must stay with who serves/supervises the "
            "meal and school health staff -- not the whole school "
            "or a public board"],
            steps=["restrict the list to meal servers and the "
                   "responsible school staff"])
    severe = any(w in _norm(" ".join(allergy_list)) for w in
                 ("anafilax", "grave", "severa", "epipen", "adrenalina"))
    return _result(34, "red" if severe else "green",
                   ok=not severe,
                   problems=(["severe allergy reported: the school "
                              "needs the written emergency plan "
                              "from the family/health professional "
                              "in place before serving; this "
                              "checklist does not replace it"]
                             if severe else []),
                   checklist=[
                       "Lista visivel so para quem serve a merenda",
                       "Conferir ingredientes do dia contra a lista",
                       "Em duvida sobre um alimento: nao servir e "
                       "perguntar ao responsavel",
                       "Plano de emergencia da familia/profissional "
                       "acessivel a equipe"],
                   draft={"student_code": student_code.strip(),
                          "allergies": allergy_list,
                          "visible_to": roles,
                          "family_consent": True},
                   steps=["review the list with the family each term",
                          "train whoever serves; never improvise "
                          "treatment"])


def science_fair_plan(student_code, topic, materials=(),
                      budget_text="baixo custo"):
    """35: science-fair project script with cheap, safe materials."""
    bad = _check_code(35, student_code, "student_code") or \
        _check_text(35, topic, " ".join(_clean_list(materials)))
    if bad:
        return bad
    if not str(topic or "").strip():
        return _result(35, "yellow", questions=[
            "what is the project topic/question?"])
    mats = _clean_list(materials)
    dangerous = ("acido", "acid", "gasolina", "polvora", "fogo",
                 "fire", "explos", "veneno", "poison", "solvente",
                 "eletricidade da tomada", "mains electricity")
    found = [m for m in mats
             if any(d in _norm(m) for d in dangerous)]
    if found:
        return _result(35, "refused", ok=False, problems=[
            f"dangerous material for a school fair: {found}; "
            "choose a safe substitute with the teacher"],
            steps=["redesign with cheap safe materials (cardboard, "
                   "water, plants, magnets, recycled items)"])
    return _result(35, "green" if mats else "yellow",
                   questions=([] if mats else [
                       "list the materials: prefer cheap/recycled "
                       "ones the family already has"]),
                   checklist=[
                       f"Pergunta do projeto: {topic}",
                       "O que vou observar/medir (sem gastar muito)",
                       "Materiais baratos/reciclados conferidos com "
                       "o professor",
                       "Teste antes da feira, com adulto por perto",
                       "Cartaz simples: pergunta, o que fiz, o que "
                       "descobri",
                       "Explicar com as proprias palavras"],
                   draft={"student_code": student_code.strip(),
                          "topic": str(topic), "materials": mats,
                          "budget_text": str(budget_text)},
                   steps=["teacher approves materials and safety "
                          "before building anything"])


def absence_recovery_plan(student_code, missed_topics=(),
                          absence_reason_category="saude"):
    """36: catch-up pack for a student who missed class (illness)."""
    bad = _check_code(36, student_code, "student_code") or \
        _check_text(36, " ".join(_clean_list(missed_topics)),
                    absence_reason_category)
    if bad:
        return bad
    topics = _clean_list(missed_topics)
    if any(w in _norm(absence_reason_category)
           for w in ("diagnostico", "cid", "doenca especifica")):
        return _result(36, "refused", ok=False, problems=[
            "the school does not need the diagnosis here, only the "
            "category (e.g. health) and the dates; health details "
            "stay with the family/health service"])
    if not topics:
        return _result(36, "yellow", questions=[
            "what was taught while the student was away? List the "
            "topics so the pack is complete"])
    return _result(36, "green", checklist=[
        f"Recuperar: {t} (resumo + exercicio curto)" for t in topics
    ] + ["Tirar duvidas com o professor na volta",
         "Prazo de entrega combinado, sem punicao pela falta por "
         "doenca"],
        draft={"student_code": student_code.strip(),
               "missed_topics": topics,
               "absence_reason_category":
                   str(absence_reason_category),
               "note": "pacote em rascunho para o professor montar; "
                       "ninguem fica para tras por ter ficado doente"},
        steps=["teacher assembles the pack from class material",
               "family confirms the student is well enough to "
               "study"])


def school_transport_boarding_plan(route_code, roster=(), boarded=(),
                                   guardian_alert_consent=False):
    """37: boarding list checked by alias/code; missing child = red.

    ``roster`` entries are dicts with ``student_code`` and a synthetic
    ``alias`` (the real name list stays with the school). This layer
    drafts the alert; the school/guardian channel sends it.
    """
    bad = _check_code(37, route_code, "route_code")
    if bad:
        return bad
    students = []
    for entry in roster or ():
        if not isinstance(entry, dict):
            continue
        code = str(entry.get("student_code") or "").strip()
        if _check_code(37, code, "student_code"):
            return _result(37, "yellow", questions=[
                "each roster entry needs a student code (real name "
                "list stays with the school)"])
        students.append({"student_code": code,
                         "alias": str(entry.get("alias") or code),
                         "expected": bool(entry.get("expected", True))})
    if not students:
        return _result(37, "yellow", questions=[
            "empty roster: who is expected on this route today?"])
    bad = _check_text(37, " ".join(s["alias"] for s in students))
    if bad:
        return bad
    boarded_set = set(_clean_list(boarded))
    missing = [s for s in students
               if s["expected"] and s["student_code"] not in boarded_set]
    if missing:
        return _result(37, "red", ok=False, problems=[
            "expected student(s) did not board: "
            + ", ".join(s["alias"] for s in missing)
            + " -- check with the school/guardian now through "
              "their official channel"],
            draft={"route_code": route_code.strip(),
                   "missing": missing,
                   "guardian_alert_draft":
                       "Aviso da escola: seu filho(a) nao embarcou "
                       "no transporte hoje. Por favor confirme com "
                       "a escola onde ele(a) esta.",
                   "guardian_alert_consent":
                       bool(guardian_alert_consent),
                   "note": "rascunho de aviso; quem envia e a "
                           "escola, nao este sistema"},
            steps=["driver/monitor confirms the list in person",
                   "school contacts the guardian immediately",
                   "do not depart on assumption when a child is "
                   "unaccounted for"])
    return _result(37, "green", draft={
        "route_code": route_code.strip(),
        "boarded": sorted(boarded_set),
        "all_expected_boarded": True,
        "note": "lista conferida; registro em rascunho para a escola",
    }, steps=["monitor signs the boarding list",
              "school keeps the record for the day"])


def reading_club_plan(age_band, books=(), goal_books=None):
    """38: reading club goals by age band + printable certificate."""
    bad = _check_text(38, age_band, " ".join(_clean_list(books)))
    if bad:
        return bad
    band = _norm(age_band)
    goals = {"4-6": 2, "7-9": 4, "10-12": 6, "13+": 8,
             "adulto": 4}
    if band not in goals:
        return _result(38, "yellow", questions=[
            f"age band {age_band!r} not recognised; use one of "
            f"{sorted(goals)} so the goal fits the age"])
    goal = goal_books if isinstance(goal_books, int) \
        and not isinstance(goal_books, bool) and goal_books > 0 \
        else goals[band]
    book_list = _clean_list(books)
    return _result(38, "green" if book_list else "yellow",
                   questions=([] if book_list else [
                       "which books are available? Start from what "
                       "the library/classroom already has"]),
                   draft={"age_band": band,
                          "goal_books_per_term": goal,
                          "books": book_list,
                          "certificate_draft":
                              "Certificado de leitor(a): leu "
                              f"{goal} livros no clube de leitura. "
                              "Parabens!",
                          "note": "meta gentil por idade; certificado "
                                  "imprimivel em rascunho, sem "
                                  "ranking nem vergonha para quem "
                                  "le menos"},
                   steps=["each reader picks books they like",
                          "celebrate finishing, at each pace"])


# ---------------------------------------------------------------------
# Accessibility 39-45
# ---------------------------------------------------------------------

def label_reader_plan(ocr_text, confidence, label_kind="produto",
                      offline=True):
    """39: label/sign reader by photo with voice -- offline simulation.

    Receives a hypothetical OCR text + confidence. Low confidence is
    never read out as fact; allergen/expiry/medication labels with
    low confidence are red: ask a person.
    """
    bad = _check_text(39, ocr_text, label_kind)
    if bad:
        return bad
    text = str(ocr_text or "").strip()
    conf_ok = isinstance(confidence, (int, float)) \
        and not isinstance(confidence, bool) \
        and math.isfinite(confidence) and 0.0 <= confidence <= 1.0
    critical = any(w in _norm(label_kind) for w in
                   ("alerg", "validade", "expiry", "remedio",
                    "medicamento", "medication"))
    if not text or not conf_ok:
        return _result(39, "red", ok=False, problems=[
            "nothing reliable was read (empty text or invalid "
            "confidence): the reader must say 'nao consegui ler', "
            "never invent the label"],
            draft={"spoken_text": "Nao consegui ler este rotulo. "
                                  "Tente outra foto ou peca ajuda.",
                   "offline": bool(offline)})
    if confidence < 0.85 and critical:
        return _result(39, "red", ok=False, problems=[
            "critical label (allergen/expiry/medication) read with "
            f"low confidence ({confidence}): do not rely on it; "
            "ask a person to confirm before buying/using"],
            draft={"spoken_text": "Leitura incerta em rotulo "
                                  "importante. Peca confirmacao a "
                                  "uma pessoa.",
                   "ocr_text_as_read": text, "offline": bool(offline)})
    if confidence < 0.85:
        return _result(39, "yellow", questions=[
            "low-confidence reading: repeat the photo or confirm "
            "with a person before trusting it"],
            draft={"spoken_text": f"Talvez esteja escrito: {text}. "
                                  "Leitura incerta.",
                   "ocr_text_as_read": text, "offline": bool(offline)})
    return _result(39, "green", draft={
        "spoken_text": text, "ocr_text_as_read": text,
        "confidence": float(confidence), "offline": bool(offline),
        "note": "simulacao offline: nenhum audio e tocado e "
                "nenhuma foto sai do aparelho neste rascunho",
    }, steps=["the person decides what to buy/do; the reader only "
              "reads"])


def counter_text_conversation_plan(message, font_size_pt=32,
                                   high_contrast=True):
    """40: large-text, high-contrast counter conversation draft."""
    bad = _check_text(40, message)
    if bad:
        return bad
    text = str(message or "").strip()
    if not text:
        return _result(40, "yellow", questions=[
            "what do you want to say at the counter? Short "
            "sentences work best"])
    size_ok = isinstance(font_size_pt, (int, float)) \
        and not isinstance(font_size_pt, bool) \
        and math.isfinite(font_size_pt)
    size = float(font_size_pt) if size_ok else 0.0
    problems, level = [], "green"
    if size < 24:
        level = "yellow"
        problems.append("font below 24pt is hard to read at a "
                        "counter; 32pt or more is recommended")
        size = max(size, 32.0)
    if not high_contrast:
        level = "yellow"
        problems.append("high contrast is off; turn it on for "
                        "low-vision readability")
    return _result(40, level, problems=problems, draft={
        "display_text": text, "font_size_pt": size,
        "high_contrast": bool(high_contrast),
        "reply_space": "a outra pessoa pode escrever a resposta "
                       "na mesma tela, em texto grande",
        "note": "conversa por texto no balcao, sem precisar de "
                "interprete na hora; rascunho de tela, nada e "
                "enviado",
    }, steps=["show the screen; wait for the written reply",
              "keep sentences short, one idea at a time"])


def accessible_route_plan(origin_alias, destination_alias,
                          features=()):
    """41: accessible route from community-reported features.

    ``features`` entries: dicts with ``name`` (rampa, piso tatil,
    banheiro adaptado...), ``present`` and ``confirmed_by`` count.
    Unconfirmed or missing information is yellow -- never a promise
    that the route is accessible.
    """
    bad = _check_text(41, origin_alias, destination_alias)
    if bad:
        return bad
    if not str(origin_alias or "").strip() or \
            not str(destination_alias or "").strip():
        return _result(41, "yellow", questions=[
            "from where to where? Use place aliases, not home "
            "addresses"])
    rows, questions = [], []
    for f in features or ():
        if not isinstance(f, dict):
            continue
        name = str(f.get("name") or "").strip()
        if not name:
            continue
        confirmed = f.get("confirmed_by") or 0
        confirmed = confirmed if isinstance(confirmed, int) \
            and not isinstance(confirmed, bool) else 0
        row = {"feature": name, "present": bool(f.get("present")),
               "confirmed_by": confirmed}
        rows.append(row)
        if confirmed < 1:
            questions.append(
                f"'{name}' was reported but nobody confirmed it "
                "yet; treat it as uncertain")
        if not row["present"]:
            questions.append(
                f"'{name}' reported as ABSENT on this route; plan "
                "an alternative before leaving")
    if not rows:
        return _result(41, "yellow", questions=[
            "no accessibility features reported for this route "
            "(ramp, tactile paving, adapted bathroom): ask the "
            "community/venue before promising anything"],
            draft={"origin_alias": str(origin_alias),
                   "destination_alias": str(destination_alias),
                   "features": []})
    level = "yellow" if questions else "green"
    return _result(41, level, questions=questions, draft={
        "origin_alias": str(origin_alias),
        "destination_alias": str(destination_alias),
        "features": rows,
        "note": "anotacoes da comunidade, nao garantia: confira "
                "no dia, obras e interdições mudam a rota",
    }, steps=["check the critical features on the day",
              "have a plan B stop if a ramp/lift is out of order"])


def vibration_light_reminder_plan(person_code, reminder_label,
                                  times=(), vibration=True,
                                  light=True, is_medication=False):
    """42: vibration/light reminder for who does not hear alarms."""
    bad = _check_code(42, person_code, "person_code") or \
        _check_text(42, reminder_label)
    if bad:
        return bad
    if not str(reminder_label or "").strip():
        return _result(42, "yellow", questions=[
            "what is the reminder for? (e.g. remedio da manha, "
            "consulta)"])
    time_list = _clean_list(times)
    problems, level = [], "green"
    if not vibration and not light:
        level = "yellow"
        problems.append("both vibration and light are off: the "
                        "reminder would be silent and invisible")
    if not time_list:
        level = "yellow"
        problems.append("no times set: add at least one time")
    safeguards = [
        "plan/draft only: no alarm is set by this layer",
        "people by anonymous code; synthetic examples only",
    ]
    if is_medication:
        safeguards.append(
            "medication reminder only reminds; it never confirms "
            "the dose was taken and never changes dose/time -- "
            "that is the prescription/professional")
    return _result(42, level, problems=problems,
                   safeguards=safeguards, draft={
        "person_code": person_code.strip(),
        "reminder_label": str(reminder_label),
        "times": time_list, "vibration": bool(vibration),
        "light": bool(light), "is_medication": bool(is_medication),
        "note": "vibracao + luz piscante para quem nao ouve alarme "
                "sonoro; testar com a pessoa antes de confiar",
    }, steps=["test vibration/light with the person awake and "
              "asleep-adjacent situations they choose",
              "keep a human backup for critical reminders"])


def plain_text_document_plan(document_text, document_kind="documento"):
    """43: plain-text version of a document, to review before signing.

    Heuristic draft only: short sentences, numbers/dates preserved
    and listed, complex parts flagged. It never says a document is
    safe to sign.
    """
    bad = _check_text(43, document_kind)
    if bad:
        return bad
    text = str(document_text or "").strip()
    if not text:
        return _result(43, "yellow", questions=[
            "paste the document text (without real personal data) "
            "to get the plain-text draft"])
    if _PERSONAL_RE.search(text):
        return _result(43, "refused", ok=False, problems=[
            "document text looks like it contains real personal "
            "data (document/phone/e-mail); remove it before using "
            "this simulation"])
    sentences = [s.strip() for s in
                 re.split(r"(?<=[.!?;])\s+", text) if s.strip()]
    simple_lines, flags = [], []
    for s in sentences:
        words = s.split()
        if len(words) > 25:
            flags.append("frase longa, conferir com calma: "
                         + " ".join(words[:8]) + "...")
            # Split long sentences at commas into short lines,
            # keeping every word (no meaning invented or dropped).
            parts = [p.strip() for p in s.split(",") if p.strip()]
            simple_lines.extend(parts)
        else:
            simple_lines.append(s)
    numbers = re.findall(r"R\$\s?[\d.,]+|\d{1,2}/\d{1,2}/\d{2,4}|\d+%",
                         text)
    kind = _norm(document_kind)
    signing = any(w in kind for w in ("contrato", "contract",
                                      "assinatura", "emprestimo",
                                      "loan", "financeiro"))
    level = "yellow" if (flags or signing) else "green"
    questions = []
    if signing:
        questions.append("document to sign/pay: review the "
                         "plain-text draft WITH a trusted person "
                         "or professional, and compare every "
                         "number/date with the original before "
                         "signing -- this draft never says 'safe "
                         "to sign'")
    return _result(43, level, questions=questions, draft={
        "document_kind": str(document_kind),
        "plain_lines": simple_lines,
        "numbers_and_dates_found": numbers,
        "flagged_parts": flags,
        "note": "versao em frases curtas para conferir; o "
                "documento original e o que vale",
    }, steps=["read the plain version slowly",
              "check numbers/dates against the original",
              "ask about anything unclear before signing"])


def help_button_plan(person_code, trusted_contact_alias,
                     consent=False,
                     share_location_only_on_press=True,
                     continuous_tracking=False):
    """44: discreet help button -- consent, location only on press."""
    bad = _check_code(44, person_code, "person_code") or \
        _check_text(44, trusted_contact_alias)
    if bad:
        return bad
    if continuous_tracking or not share_location_only_on_press:
        return _result(44, "refused", ok=False, problems=[
            "continuous location tracking is refused: location "
            "may only be shared at the moment the person presses "
            "the button, with their consent -- safety without "
            "surveillance"])
    if not consent:
        return _result(44, "refused", ok=False, problems=[
            "no consent from the person: the help button is only "
            "configured with their clear, revocable consent"],
            steps=["talk with the person; they choose the trusted "
                   "contact and can turn it off anytime"])
    if not str(trusted_contact_alias or "").strip():
        return _result(44, "yellow", questions=[
            "who is the trusted contact (alias)? They must agree "
            "to receive the alert"])
    return _result(44, "green", draft={
        "person_code": person_code.strip(),
        "trusted_contact_alias": str(trusted_contact_alias),
        "consent": True,
        "location_sharing": "only_at_press_moment",
        "alert_draft": "Preciso de ajuda agora. (localizacao "
                       "enviada so neste momento, com meu "
                       "consentimento)",
        "note": "plano/rascunho: nenhum alerta e enviado e "
                "nenhuma localizacao e coletada por esta camada",
    }, safeguards=[
        "consent is revocable anytime by the person",
        "location only at the press moment, never continuous",
        "plan/draft only; nothing is sent by this layer",
    ], steps=["test the button together with the trusted contact",
              "agree what the contact does when it is pressed, "
              "including calling emergency services if needed"])


def family_photo_description_plan(description_draft, sender_alias="",
                                  sender_reviewed=False,
                                  identify_people=False):
    """45: photo description for a blind relative, reviewed by sender."""
    bad = _check_text(45, description_draft, sender_alias)
    if bad:
        return bad
    if identify_people:
        return _result(45, "refused", ok=False, problems=[
            "identifying people in photos (facial recognition) is "
            "refused; the sender describes who is in the photo in "
            "their own words"])
    text = str(description_draft or "").strip()
    if not text:
        return _result(45, "yellow", questions=[
            "write a first description: who/where/what is happening, "
            "in warm plain words"])
    if not sender_reviewed:
        return _result(45, "yellow", questions=[
            "the sender has not reviewed this description yet: "
            "hold it until they read/listen and approve -- a wrong "
            "description of a family memory is worse than a late "
            "one"],
            draft={"description": text,
                   "sender_alias": str(sender_alias or ""),
                   "status": "awaiting_sender_review"})
    return _result(45, "green", draft={
        "description": text,
        "sender_alias": str(sender_alias or ""),
        "status": "sender_reviewed",
        "note": "descricao revisada por quem enviou; rascunho "
                "pronto para a familia enviar pelo canal dela",
    }, steps=["family sends it through their own channel",
              "ask the relative what detail they enjoy most and "
              "use it next time"])


_CATALOG = (
    (26, "acompanhante de consulta", appointment_companion_plan),
    (27, "registro de sintomas por voz", symptom_voice_record_plan),
    (28, "lembrete de retorno/exame", followup_exam_reminder_plan),
    (29, "rede de cuidadores", caregiver_network_plan),
    (30, "interacao so como pergunta ao farmaceutico",
     interaction_question_plan),
    (31, "alta hospitalar em checklist",
     hospital_discharge_checklist),
    (32, "bilhete escola-familia", school_family_note_draft),
    (33, "biblioteca da sala", classroom_library_plan),
    (34, "merenda: alergia com consentimento",
     school_meal_allergy_plan),
    (35, "feira de ciencias", science_fair_plan),
    (36, "recuperacao de falta", absence_recovery_plan),
    (37, "transporte escolar: embarque",
     school_transport_boarding_plan),
    (38, "clube de leitura", reading_club_plan),
    (39, "leitor de rotulo offline (simulado)", label_reader_plan),
    (40, "texto grande no balcao",
     counter_text_conversation_plan),
    (41, "rota acessivel", accessible_route_plan),
    (42, "lembrete por vibracao e luz",
     vibration_light_reminder_plan),
    (43, "texto simples de documento", plain_text_document_plan),
    (44, "botao de ajuda consentido", help_button_plan),
    (45, "descricao de foto revisada",
     family_photo_description_plan),
)


def health_school_access_catalog():
    """Catalog of ideas 26-45 implemented in this module."""
    return _result(0, "green", ok=True,
                   module="automation_health_school_access",
                   items=[{"item": n, "title": t,
                           "function": fn.__name__}
                          for n, t, fn in _CATALOG],
                   note="25 (cartao de remedios) lives in "
                        "automation_prescription_reading, after "
                        "professional confirmation of the reading")
