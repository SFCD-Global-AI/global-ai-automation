# Real-world situations

`automation_real_world.real_world_situation_plan(situation, context)`
prepares a safe plan for 62 situations (28 everyday/difficult + 34 historical/large-scale, see below): earthquake, wildfire, heatwave,
blizzard, power/water/internet outage, public-transport disruption,
school absence, angry customer, older person living alone, lost child,
pet situation, moving house, bereavement administration, celebration,
home renovation, vehicle breakdown, stolen document, blocked bank
account, strike, holiday, long travel, foreign-language emergency,
disability emergency, small business with no staff, crop loss and price
surge. Portuguese aliases are accepted for common situations.

Every result is green (safe checklist), yellow (verify or named-human
approval), red (stop and escalate) or refused (outside the project
boundary). It only plans, drafts, checks, alerts and records:
`executes`, `sends`, `spends`, `deletes`, `moves_robot` and
`tracks_people` are always `False`.

Honest limits: disaster reports without an official source are
unverified and must not be relayed as fact; children are never tracked
without lawful basis and authority involvement; bank, health, legal,
insurance and emergency decisions belong to the responsible service or
professional; sensitive values supplied by mistake are not echoed.
Synthetic scenario tests are not proof in a real home, shop, hospital
or disaster.

## Historical / large-scale situations

34 further situations that have already happened in the real world and
can happen again are covered in the same supervised way
(`tests/test_historical_situations.py`, contexts use only the general
known fact, no invented dates/places/numbers): pandemic/epidemic
organization, prolonged blackout, utility rationing, historic flood,
landslide, dam failure, tsunami alert, hurricane/cyclone, extreme
cold, general strike, fuel shortage, empty shelves, runaway inflation,
cyber attack, data breach, ransomware, plane/train/bus crash family
support, shipwreck, building fire, refugee/displaced support, mass
payment outage, bank run, election day, census, viral rumor, deepfake
of an authority, mass scam, essential-medicine shortage, product/food
recall, industrial/chemical accident, oil spill, prolonged drought,
crop pest and livestock loss. Total: 62 supported situations.

Refused outright inside these plans: deciding treatment/quarantine,
entering floodwater, a slide area, a burning building or an industrial
danger area, unsafe fuel stockpiling, hoarding essentials, personalized
financial advice, counter-attacking/hacking back, paying or negotiating
ransom alone, investigating a crash, tracking displaced people,
spreading bank rumors, campaigning, impersonating census officials,
relaying a rumor/deepfake as fact, substituting medicine, cleaning an
oil spill yourself, pesticide recommendations and treating animals.
Authorities and qualified professionals decide and act; this module
only prepares the supervised plan, checklist, alert draft and record.

Remaining gaps (by design or external dependency): no live official
feeds (alerts, rationing schedules, shortage/recall lists must be
confirmed by a human in the official source); no medical, veterinary,
banking, legal, electoral or forensic decisions; no rescue,
firefighting, cleanup, payment, message sending or people tracking.
