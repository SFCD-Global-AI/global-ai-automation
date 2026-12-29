# GLOBAL AI AUTOMATION — native-speaker translation review

## Honest current status

**0 of 275 languages native-reviewed.** The project has 10 essential
phrases in 275 languages, and every one of them is still
`native_review_pending` until a real native speaker reviews it.
Machine-assisted text is marked as such, fallback text is never
counted as translated, and this project never invents a translation
or a sign. The registry in `automation_translation_review.py`
(`translation_review_catalog()`, `review_coverage_report()`) reports
exactly this: reviewed / pending / percent, with no rounding up.

## Why native review matters

A wrong word in a greeting is embarrassing. A wrong word in a safety
phrase can hurt someone. That is why the safety phrases are reviewed
first, always:

1. `stop` — Stop
2. `safe_stop` — I stopped safely
3. `need_help` — I need help
4. `responsible_called` — I called the responsible person

Then the remaining essential phrases: `hello`, `thank_you`,
`please_wait`, `yes`, `no`, `accessibility_help`. A language only
counts as reviewed when **all 10** phrases were checked, safety
phrases included. Partial reviews are welcome and recorded as
progress, but the language stays pending until the list is complete.

## Who can review

- A **named native speaker** of the language. "TBD", anonymous and
  placeholder names do not count.
- Machine translation alone is **not** a native review. A claim like
  "machine translated, no native" stays pending, however good the
  tool is. Tools may help a native reviewer; they cannot replace one.
- E-mail addresses, CPF-like numbers and phone-like numbers in a
  reviewer's name are masked before being shown anywhere.

## Sign languages: interpreter rule

Sign languages are never text-reviewed here and signs are never
invented. Their status is `interpreter_required`: real support means
qualified local interpreters and review by the Deaf community of that
country/region. If you are a qualified interpreter or a Deaf reviewer
willing to help, that help is wanted — through people, not invented
signs.

## How to submit a review

1. Pick your language from the queue (`review_queue()`; priority
   languages can be requested first) or from `TRANSLATIONS.md`.
2. Read each essential phrase in your language, safety phrases first.
   Ask: would a person here say exactly this, in this situation,
   including formal/informal register and right-to-left layout where
   relevant?
3. Note every correction with the phrase key, the current text, your
   corrected text and a one-line reason.
4. Open a pull request or issue with: language code, your name (as
   you want it credited), confirmation that you are a native speaker,
   the list of phrase keys you checked, and the review date.
5. A maintainer records it with `record_native_review(...)`. The
   record only turns `native_reviewed` when the reviewer is named,
   native-speaker confirmation is explicit, all 10 phrase keys
   (including the 4 safety phrases) were checked, and the date is
   valid and not in the future. Anything missing stays
   `native_review_pending` — honestly, without blame.

## What reviewers are never asked to do

- Never invent a phrase you are unsure of — mark it unchecked instead.
- Never review a sign language as text, and never invent signs.
- Never share personal documents to "prove" nativeness; a name and an
  explicit confirmation are the record. Personal identifiers that do
  appear are masked.

Thank you — one carefully reviewed language is worth more than 275
unreviewed claims.
