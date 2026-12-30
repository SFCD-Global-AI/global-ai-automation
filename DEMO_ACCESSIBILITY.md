# Accessible offline demo — EN / PT / ES

The demo (`docs/index.html`) is **one self-contained file**: no external
scripts, styles, fonts or images, no network calls. Save the page and it
keeps working offline, with no account. Nothing typed into it leaves the
page.

## Languages

The 10-minute tasks and the "try to break it" challenge are complete in
**English, Português and Español** (7 tasks, 10 break attempts, approval
stop, copyable summary). Use the language buttons above the tasks:

- the page language (`lang`) follows the choice, so screen readers
  pronounce it correctly;
- the choice is remembered on the device (guarded storage — on
  `file://` it simply falls back to the browser language);
- first visit follows the browser language (PT/ES/EN), default English.

Spanish here is a careful translation, **not yet reviewed by a native
speaker** — the same honest status as the project's other translations.
Corrections are welcome in the testers issue.

## Accessibility settings (top of the page, remembered on the device)

- **A+ Larger text** — bigger base font.
- **High contrast** — black/white palette.
- **Reading spacing** — wider letter/word/line spacing for easier reading.
- **Reduce motion** — stops transitions and the simulated day no longer
  auto-advances; also honoured automatically from the operating system's
  `prefers-reduced-motion` setting.
- **Kid mode** — the green/yellow/red idea in simple words.

## Keyboard and screen reader basics

- Skip link to the main content (EN/PT/ES).
- Visible focus outline on every control; choosing a task moves focus to
  the task title so the next step is where you expect it.
- Every button is a real `<button type="button">`, every field has a
  label, results are announced through polite live regions, progress is a
  real progressbar with values.
- Colour is never the only signal: green/yellow/red are always named in
  words.
- Forced-colors mode (Windows high contrast) is supported.
- Touch targets are at least 48px; the layout fits small phones.
- Without JavaScript, a trilingual note explains what is missing.

## What it still is

A simulation. Approving in the demo sends, pays, deletes and moves
nothing real. Real use needs the supervised shadow pilot, a named
supervisor and the manufacturer's own certified layer.
