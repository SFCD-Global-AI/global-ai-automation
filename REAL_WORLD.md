# Real-world situations

`automation_real_world.real_world_situation_plan(situation, context)`
prepares a safe plan for 28 situations: earthquake, wildfire, heatwave,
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
