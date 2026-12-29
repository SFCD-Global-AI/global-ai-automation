# Voice counter pilot / Piloto de voz no balcão

Supervised voice conversation at a counter/store, shadow only
(`automation_voice_counter.py`, contributed by Meta AI on 2026-12-29 and
hardened to project conventions).

- Transcript + ASR metadata in, suggested spoken text out. No recording,
  no voiceprint, no identification, no people tracking.
- Named attendant + named supervisor required; professional topics
  (medical/legal) hand off to a named professional.
- Green = store information the human supplied (hours, location, queue,
  price/availability facts). The assistant never invents price, stock or
  hours: missing fact = clarify/handoff.
- Yellow (payment, refund, discount, reserve, personal data, unknown)
  needs explicit `True` confirmations and ends in human handoff; it never
  spends, sends, deletes or moves a robot.
- Person/child near a robot, child alone, dangerous request, broken
  audit chain or invalid session = stop/refuse.
- Evidence pack: counters + SHA-256 audit chain, no raw audio, no raw
  transcript, false-green counted.

Honest limit: this is the validation/turn layer. Microphone, speech
recognition and voice are the manufacturer's, with consent of the people
talking and a named supervisor present.
