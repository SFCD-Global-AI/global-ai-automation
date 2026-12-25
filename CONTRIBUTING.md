# Contributing

Thank you for helping people automate everyday life, safely.

## Ways to help

- **New automation recipe**: this is a general-purpose toolkit for
  everyone — add a small, original helper for anything that needs
  automating, on the internet or in everyday real life (home, study,
  work, small business, routines). Register it with `register_recipe`
  (category `internet`, `real-life` or `both`) and ship a test.
- **Translations**: reminder/action-item phrases in your language.
- **Tests and bug reports**: especially edge cases.
- **Docs**: clearer examples, in English or your language.

## Ground rules

1. **Human in control.** Code must not spend money, send messages, delete
   files, or run arbitrary commands without explicit human approval.
2. **No secrets, no scraping abuse.** Respect site terms and rate limits;
   never commit credentials or personal data.
3. **Zero required dependencies** in the core; optional extras must be
   clearly separated.
4. **Original work.** Adapt ideas, never copy code or text from elsewhere.
5. **Tests included.** Every behavior change ships with a test.

## Workflow

1. Open or pick an issue and say what you plan to do.
2. Fork, branch, implement, run `python -m unittest discover -s tests -v`.
3. Open a pull request describing the real-life problem it solves.

Small, focused pull requests are merged fastest. Be kind — see
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
