# Teaching + library robots — plan and simulation only

Added in v3.1728.0 (increment 39, owner queue item 5,
2026-12-31). Next in the queue: delivery + logistics robots.

Module: `automation_teaching_library_robots.py` ·
CLI: `automation-toolkit teaching-library-robots` ·
Example: `examples/teaching_library_robots_demo.py`

## Plain-language picture

Two systems, kept strictly apart: **teaching support**
(classroom assistant, homework help club with guided practice,
language practice circle, science-lab prep with sealed
materials only) and **library support** (shelving on mapped
shelves, reading-room fetch/carry, book-return sorting with
damage flags, storytime props while the librarian leads).
The named teacher or librarian is always in charge; robots
only plan, carry, shelve, read checklists aloud and log counts.

**It never commands a real robot.** Nothing connects, moves,
buys, pays, sends or deletes. It never teaches or supervises
children alone, never grades or disciplines, never records or
tracks a child or reader, never does homework for a student,
never censors/removes/discards books and never handles rare
archives — those are red, professional-only tasks for the
named teacher / librarian / designated safeguarding lead.
A distressed child, safeguarding concern, medical/allergy
event or fire alarm stops the plan and goes straight to the
responsible adult. No personal data about children is
collected by a plan. Real motion belongs to each
manufacturer's certified safety layer under school/library
policy and local law. No real teaching/library robot has run
this project yet; planning and simulation, experimental.
