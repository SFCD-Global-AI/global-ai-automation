# Dog training school depth (plan/simulation)

Grand queue increment 430, v3.2119.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `dog_training_school_depth_work` and `dog_training_school_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_dog_training_school_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real dog training school system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle dogs, punish animals or diagnose behaviour.

CLI: `automation-toolkit dog-training-school-depth`. Example: `examples/dog_training_school_depth_demo.py`.

Scenarios:
- Dog training school Intake Labels (dog_training_school_depth_work)
- Dog training school Wayfinding Labels (dog_training_school_depth_work)
- Dog training school Queue Labels (dog_training_school_depth_work)
- Dog training school Stock Labels (dog_training_school_depth_work)
- Dog training school Accessibility Labels (dog_training_school_depth_work)
- Dog training school Activity Labels (dog_training_school_depth_work)
- Dog training school Maintenance Labels (dog_training_school_depth_admin)
- Dog training school Lost Property Labels (dog_training_school_depth_admin)
- Dog training school Incident Labels (dog_training_school_depth_admin)
- Dog training school Event Labels (dog_training_school_depth_admin)
- Dog training school Volunteer Labels (dog_training_school_depth_admin)
- Dog training school Handover Labels (dog_training_school_depth_admin)
