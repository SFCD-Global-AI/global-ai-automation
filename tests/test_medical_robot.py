"""Tests for the supervised medication-delivery robot layer.

All people, registrations and patients here are fictional; patients are
identified by code only. Everything is simulation: nothing is dispensed
or administered.
"""

import math
import unittest

from automation_medical_robot import (
    MedicalRobotController, PatientProfile, PreparedDose, Prescription,
    RobotTelemetry, medical_robot_report,
)

NOW = 1_800_000_000.0          # fixed epoch for deterministic tests
DOSE_AT = NOW + 3600           # scheduled dose one hour from NOW
DAY = 86400.0


def make_rx(**over):
    base = dict(
        prescription_id="rx-1", patient_code="PAT-042",
        medication="Examplemycin", dose_amount=500.0, dose_unit="mg",
        route="oral", scheduled_times=(DOSE_AT, DOSE_AT + 8 * 3600),
        window_minutes=30.0, valid_from=NOW - DAY, valid_until=NOW + 7 * DAY,
        prescriber_name="Dr. Fictional Example",
        prescriber_registration="CRM-XX 000000",
        signature_ref="signed-doc-123", ingredients=("examplemycin",),
    )
    base.update(over)
    return Prescription(**base)


def make_dose(**over):
    base = dict(medication="Examplemycin", dose_amount=500.0,
                dose_unit="mg", route="oral", expiry=NOW + 90 * DAY,
                lot_code="LOT-1")
    base.update(over)
    return PreparedDose(**base)


def telemetry(**over):
    base = dict(battery_pct=90.0, obstacle=False, telemetry_at=DOSE_AT)
    base.update(over)
    return RobotTelemetry(**base)


def make_controller(mode="hospital", role="nurse", supervisor="Nurse Ana"):
    c = MedicalRobotController(mode, supervisor, role)
    assert c.register_patient(
        PatientProfile("PAT-042", allergies=("penicillin",)))["ok"]
    assert c.register_prescription(make_rx(), now=NOW)["ok"]
    return c


def deliver(c, **over):
    args = dict(prescription_id="rx-1", scheduled_at=DOSE_AT,
                patient_code_presented="PAT-042", prepared=make_dose(),
                telemetry=telemetry(), confirmed_by="Nurse Ana",
                now=DOSE_AT)
    args.update(over)
    return c.deliver(**args)


class PrescriptionEntryTests(unittest.TestCase):
    def test_signed_prescription_accepted(self):
        c = MedicalRobotController("hospital", "Nurse Ana", "nurse")
        self.assertTrue(c.register_prescription(make_rx(), now=NOW)["ok"])

    def test_unsigned_refused(self):
        c = MedicalRobotController("hospital", "Nurse Ana", "nurse")
        r = c.register_prescription(make_rx(signature_ref=""), now=NOW)
        self.assertFalse(r["ok"])

    def test_unidentified_prescriber_refused(self):
        c = MedicalRobotController("hospital", "Nurse Ana", "nurse")
        self.assertFalse(c.register_prescription(
            make_rx(prescriber_name=""), now=NOW)["ok"])
        self.assertFalse(c.register_prescription(
            make_rx(prescriber_registration=""), now=NOW)["ok"])

    def test_patient_personal_data_refused_code_only(self):
        c = MedicalRobotController("hospital", "Nurse Ana", "nurse")
        r = c.register_prescription(
            make_rx(patient_code="John Real Patient"), now=NOW)
        self.assertFalse(r["ok"])
        self.assertFalse(c.register_patient(
            PatientProfile("John Real Patient"))["ok"])

    def test_injectable_route_professional_only(self):
        c = MedicalRobotController("hospital", "Nurse Ana", "nurse")
        for route in ("intravenous", "intramuscular", "subcutaneous"):
            self.assertFalse(c.register_prescription(
                make_rx(route=route), now=NOW)["ok"], route)

    def test_bad_dose_refused(self):
        c = MedicalRobotController("hospital", "Nurse Ana", "nurse")
        for dose in (0, -5, math.nan, math.inf, "500"):
            self.assertFalse(c.register_prescription(
                make_rx(dose_amount=dose), now=NOW)["ok"], dose)

    def test_robot_never_prescribes_or_adjusts(self):
        c = make_controller()
        self.assertFalse(c.prescribe("anything")["ok"])
        self.assertFalse(c.adjust_dose("rx-1", 1000)["ok"])

    def test_only_prescriber_revokes_and_revoked_blocks(self):
        c = make_controller()
        self.assertFalse(c.revoke_prescription("rx-1", "Nurse Ana")["ok"])
        self.assertTrue(c.revoke_prescription(
            "rx-1", "Dr. Fictional Example", now=NOW)["ok"])
        self.assertFalse(deliver(c)["delivered"])


class DeliveryCheckTests(unittest.TestCase):
    def test_happy_path_simulated_and_audited(self):
        c = make_controller()
        r = deliver(c, idempotency_key="k-1")
        self.assertTrue(r["ok"] and r["delivered"] and r["simulated"])
        self.assertTrue(c.audit.verify())
        events = [e["event"] for e in c.audit.entries]
        self.assertIn("dose_delivered_simulated", events)
        entry = [e for e in c.audit.entries
                 if e["event"] == "dose_delivered_simulated"][0]
        self.assertEqual(entry["details"]["prescribed_by"],
                         "Dr. Fictional Example")
        self.assertEqual(entry["details"]["confirmed_by"], "Nurse Ana")

    def test_supervisor_must_confirm_each_delivery(self):
        c = make_controller()
        self.assertEqual(deliver(c, confirmed_by="")["level"], "yellow")
        self.assertFalse(deliver(c, confirmed_by="Stranger")["delivered"])
        self.assertTrue(deliver(c)["delivered"])

    def test_wrong_patient_red(self):
        c = make_controller()
        r = deliver(c, patient_code_presented="PAT-999")
        self.assertEqual(r["level"], "red")
        self.assertFalse(r["delivered"])

    def test_any_dose_deviation_red(self):
        for over in (dict(dose_amount=250.0), dict(dose_amount=1000.0),
                     dict(dose_unit="g"), dict(medication="Otherdrug"),
                     dict(route="topical"), dict(dose_amount=math.nan)):
            c = make_controller()
            r = deliver(c, prepared=make_dose(**over))
            self.assertEqual(r["level"], "red", over)
            self.assertFalse(r["delivered"], over)

    def test_known_allergy_red(self):
        c = MedicalRobotController("hospital", "Nurse Ana", "nurse")
        c.register_patient(PatientProfile("PAT-042",
                                          allergies=("Examplemycin",)))
        c.register_prescription(make_rx(), now=NOW)
        self.assertEqual(deliver(c)["level"], "red")

    def test_expired_medication_red(self):
        c = make_controller()
        r = deliver(c, prepared=make_dose(expiry=NOW - DAY))
        self.assertEqual(r["level"], "red")
        r = deliver(c, prepared=make_dose(expiry=0))
        self.assertEqual(r["level"], "red")

    def test_expired_prescription_red(self):
        c = MedicalRobotController("hospital", "Nurse Ana", "nurse")
        c.register_patient(PatientProfile("PAT-042"))
        c.register_prescription(
            make_rx(valid_from=NOW - 10 * DAY, valid_until=NOW - DAY),
            now=NOW)
        self.assertEqual(deliver(c)["level"], "red")

    def test_too_early_yellow_waits(self):
        c = make_controller()
        early = DOSE_AT - 2 * 3600
        r = deliver(c, now=early, telemetry=telemetry(telemetry_at=early))
        self.assertEqual(r["level"], "yellow")
        self.assertFalse(r["delivered"])

    def test_late_is_missed_escalated_never_retried_or_doubled(self):
        c = make_controller()
        late = DOSE_AT + 2 * 3600
        r = deliver(c, now=late, telemetry=telemetry(telemetry_at=late))
        self.assertEqual(r["level"], "red")
        self.assertFalse(r["delivered"])
        # Same slot can never be delivered later.
        self.assertFalse(deliver(c)["delivered"])
        # Next scheduled dose is still the prescribed single dose.
        nxt = DOSE_AT + 8 * 3600
        r2 = deliver(c, scheduled_at=nxt, now=nxt,
                     telemetry=telemetry(telemetry_at=nxt))
        self.assertTrue(r2["delivered"])

    def test_duplicate_dose_and_idempotency_blocked(self):
        c = make_controller()
        self.assertTrue(deliver(c, idempotency_key="k-1")["delivered"])
        self.assertFalse(deliver(c, idempotency_key="k-1")["delivered"])
        self.assertFalse(deliver(c, idempotency_key="k-2")["delivered"])

    def test_patient_refusal_recorded_escalated_never_forced(self):
        c = make_controller()
        r = deliver(c, patient_accepts=False)
        self.assertFalse(r["delivered"])
        events = [e["event"] for e in c.audit.entries]
        self.assertIn("patient_refused_escalated", events)
        # Refused slot is closed; robot does not try again.
        self.assertFalse(deliver(c)["delivered"])

    def test_telemetry_battery_obstacle_fail_closed(self):
        cases = (dict(battery_pct=10.0), dict(battery_pct=math.nan),
                 dict(obstacle=True),
                 dict(telemetry_at=DOSE_AT - 3600),
                 dict(telemetry_at=math.nan))
        for over in cases:
            c = make_controller()
            r = deliver(c, telemetry=telemetry(**over))
            self.assertEqual(r["level"], "red", over)
            self.assertFalse(r["delivered"], over)

    def test_estop_latches_only_supervisor_resumes(self):
        c = make_controller()
        c.emergency_stop("visitor", now=NOW)
        self.assertFalse(deliver(c)["delivered"])
        self.assertFalse(c.resume("visitor", now=NOW)["ok"])
        self.assertTrue(c.resume("Nurse Ana", now=NOW)["ok"])
        self.assertTrue(deliver(c)["delivered"])

    def test_unscheduled_dose_time_red(self):
        c = make_controller()
        r = deliver(c, scheduled_at=DOSE_AT + 12345, now=DOSE_AT + 12345,
                    telemetry=telemetry(telemetry_at=DOSE_AT + 12345))
        self.assertEqual(r["level"], "red")


class ModeTests(unittest.TestCase):
    def test_home_caregiver_confirms(self):
        c = make_controller(mode="home", role="caregiver",
                            supervisor="Caregiver Maria")
        self.assertFalse(deliver(c, confirmed_by="Nurse Ana")["delivered"])
        self.assertTrue(deliver(
            c, confirmed_by="Caregiver Maria")["delivered"])

    def test_hospital_requires_clinical_role(self):
        with self.assertRaises(ValueError):
            MedicalRobotController("hospital", "Someone", "caregiver")

    def test_high_alert_hospital_needs_second_confirmer(self):
        c = MedicalRobotController("hospital", "Nurse Ana", "nurse")
        c.register_patient(PatientProfile("PAT-042"))
        c.register_prescription(make_rx(high_alert=True), now=NOW)
        self.assertFalse(deliver(c)["delivered"])
        self.assertFalse(deliver(
            c, second_confirmed_by="Nurse Ana")["delivered"])
        self.assertTrue(deliver(
            c, second_confirmed_by="Dr. Fictional Example")["delivered"])

    def test_high_alert_home_refused_professional_visit(self):
        c = MedicalRobotController("home", "Caregiver Maria", "caregiver")
        c.register_patient(PatientProfile("PAT-042"))
        c.register_prescription(make_rx(high_alert=True), now=NOW)
        r = deliver(c, confirmed_by="Caregiver Maria")
        self.assertEqual(r["level"], "red")
        self.assertFalse(r["delivered"])


class EmergencyAndReportTests(unittest.TestCase):
    def test_patient_unwell_alerts_with_emergency_number(self):
        c = make_controller()
        r = c.patient_unwell_alert("PAT-042", "feeling dizzy", now=NOW)
        self.assertTrue(r["alert"])
        self.assertEqual(r["emergency_number"], "192")
        self.assertIn("does not diagnose or treat", r["action"])

    def test_audit_chain_detects_tampering(self):
        c = make_controller()
        deliver(c)
        self.assertTrue(c.audit.verify())
        c.audit.entries[0]["details"]["medication"] = "Tampered"
        self.assertFalse(c.audit.verify())

    def test_delivery_plan(self):
        c = make_controller()
        plan = c.delivery_plan("rx-1")
        self.assertTrue(plan["ok"] and plan["simulated"])
        self.assertEqual(plan["doses_planned"], 2)

    def test_report_is_honest(self):
        report = medical_robot_report()
        self.assertFalse(report["real_robot_ran_it"])
        self.assertFalse(report["commands_medical_device"])
        self.assertFalse(report["robot_prescribes_or_adjusts"])
        self.assertIn("weapons, war, mass destruction", report["never"])


if __name__ == "__main__":
    unittest.main()
