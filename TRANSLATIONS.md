# GLOBAL AI AUTOMATION — translations — coverage and how to help

Current state (verified in code by `translation_coverage_report()`):
- **275 languages translated**, each with **10 essential phrases** and the
  **core UI catalog of 26 strings complete (100%)**.
- **7,095 languages registered** toward the **7,170 languages in use**
  counted by Ethnologue (29th edition, 2026): 275 translated, **6,665
  registered and pending native translation** (never invented), and
  **155 sign languages** registered as interpreter-required (signs are
  never invented). Every language marked living in the public ISO 639-3 table is
  registered by code and name (7,016 individual + 62 macrolanguages
  + 17 extra); Ethnologue counts 7,170 slightly differently, so the
  remaining numerical gap (75) is reported, never filled with
  invented entries. Pending languages get translated with native
  speakers, most-spoken first.
- Fallback is never counted as translated.
- **Native-speaker review is still required** for every language before
  safety-critical use. Machine-assisted text is marked as such.
- Full documents (README/INSTALL/TRY_IT/demo) exist in English,
  Portuguese and Spanish; other languages are the next priority.
- Local sign language must come from qualified people and interpreters;
  the project never invents signs. Consent first; silence is not
  consent; refusal is never punished.

## Glossary (keep these meanings in every language)
- **Green / yellow / red** — runs alone / verify-repair-rollback /
  safe-stop and call the responsible human.
- **Autonomous by exception** — boundaries configured once; a human is
  called only for red exceptions.
- **Responsible human** — the named person on call for exceptions.
- **Safe stop** — stop in a safe state, never punish stopping.
- **Audit** — a tamper-evident record of plan, approval and outcome.
- **Rollback** — planned undo steps, in reverse order, approval for
  high-risk steps.
- **Recipe** — one small automation that plans/drafts/checks/alerts.

## Help translate
1. Pick your language and correct the essential phrases first.
2. Then the 26 core UI strings, then README/INSTALL/TRY_IT.
3. Check right-to-left layout, voice, captions, keyboard and screen
   reader where relevant.
4. Open a pull request or issue with what you changed and why.
