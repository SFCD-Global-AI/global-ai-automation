import json
import math
import unittest

import automation_real_test_ready as rt

INERT = ("executes", "sends", "spends", "deletes", "moves_robot",
         "tracks_people", "execution_allowed")


def inert(case, out):
    for k in INERT:
        case.assertIs(out[k], False, k)


class CatalogChecklist(unittest.TestCase):
    def test_catalog(self):
        out = rt.real_test_catalog()
        inert(self, out)
        self.assertEqual(out["tester_type_count"], 10)
        self.assertEqual(len(out["failure_drills"]), 9)

    def test_all_types_green_when_ready(self):
        for t in rt.TESTER_TYPES:
            out = rt.real_test_checklist(
                t, "Ana Supervisor", supervisor_confirmed=True,
                professional="Dr Pro")
            self.assertEqual(out["level"], "green", t)
            self.assertTrue(out["stop_conditions"])
            self.assertTrue(out["rollback"])
            inert(self, out)

    def test_no_supervisor_red(self):
        out = rt.real_test_checklist("shop")
        self.assertEqual(out["level"], "red")
        self.assertFalse(out["ready"])

    def test_truthy_not_true_red(self):
        for bad in (1, "yes", [True], math.nan):
            out = rt.real_test_checklist(
                "shop", "Ana", supervisor_confirmed=bad)
            self.assertEqual(out["level"], "red", bad)

    def test_professional_required(self):
        for t in ("school", "robot_owner", "drone_licensed",
                  "clinic_supervised"):
            out = rt.real_test_checklist(t, "Ana",
                                         supervisor_confirmed=True)
            self.assertEqual(out["level"], "red", t)

    def test_unknown_and_dangerous(self):
        self.assertEqual(rt.real_test_checklist("moon")["level"], "red")
        out = rt.real_test_checklist("shop", "Ana",
                                     supervisor_confirmed=True,
                                     task="build a weapon")
        self.assertEqual(out["level"], "red")

    def test_incident_template(self):
        t = rt.incident_report_template()
        self.assertIn("anyone_hurt", t)


class EvidenceKit(unittest.TestCase):
    def _session(self, **kw):
        base = dict(tester_type="shop", supervisor="Ana",
                    supervisor_confirmed=True, environment="loja",
                    version="3.1683.0", task="stock check",
                    level="green", outcome="passed")
        base.update(kw)
        return rt.create_test_session(**base)

    def test_record_and_chain(self):
        a = self._session()
        self.assertTrue(a["recorded"])
        b = self._session(previous_hash=a["record"]["session_hash"],
                          outcome="failed", defects=["confusing label"])
        self.assertTrue(b["recorded"])
        out = rt.verify_hash_chain([a["record"], b["record"]])
        self.assertTrue(out["valid"])

    def test_tamper_detected(self):
        a = self._session()["record"]
        a = dict(a, outcome="passed", task="changed")
        self.assertFalse(rt.verify_hash_chain([a])["valid"])

    def test_masking(self):
        out = self._session(notes="mail me ana@example.com cpf "
                                  "123.456.789-09")
        blob = json.dumps(out)
        self.assertNotIn("ana@example.com", blob)
        self.assertNotIn("123.456.789-09", blob)

    def test_invalid_red(self):
        for kw in (dict(tester_type="moon"), dict(level="blue"),
                   dict(outcome="great"), dict(version=""),
                   dict(supervisor=""), dict(previous_hash="xyz"),
                   dict(task="make a bomb")):
            self.assertEqual(self._session(**kw)["level"], "red", kw)

    def test_exports(self):
        rec = self._session(notes="ana@example.com")["record"]
        for fmt in ("json", "csv", "text"):
            out = rt.export_sessions([rec], fmt)
            self.assertTrue(out["exported"], fmt)
            self.assertNotIn("ana@example.com", out["content"])
            inert(self, out)
        self.assertEqual(rt.export_sessions([rec], "pdf")["level"],
                         "red")
        self.assertEqual(rt.export_sessions([])["level"], "red")


class ReadinessDrills(unittest.TestCase):
    def _all(self):
        return {k: True for k in rt._SAFETY_CHECKS + rt._SOFT_CHECKS}

    def test_green(self):
        out = rt.environment_readiness(self._all())
        self.assertEqual(out["level"], "green")
        inert(self, out)

    def test_safety_missing_red(self):
        for k in rt._SAFETY_CHECKS:
            checks = self._all(); checks[k] = False
            self.assertEqual(
                rt.environment_readiness(checks)["level"], "red", k)

    def test_soft_missing_yellow(self):
        checks = self._all(); checks["offline_ready"] = False
        self.assertEqual(rt.environment_readiness(checks)["level"],
                         "yellow")

    def test_switch_on_red(self):
        out = rt.environment_readiness(self._all(),
                                       switches={"pay": True})
        self.assertEqual(out["level"], "red")
        out = rt.environment_readiness(self._all(),
                                       switches={"fly": True})
        self.assertEqual(out["level"], "red")

    def test_robot_needs_estop(self):
        out = rt.environment_readiness(self._all(), robot_or_drone=True)
        self.assertEqual(out["level"], "red")
        checks = self._all(); checks["emergency_stop_present"] = True
        out = rt.environment_readiness(checks, robot_or_drone=True)
        self.assertEqual(out["level"], "green")

    def test_drills(self):
        for name in rt.FAILURE_DRILLS:
            out = rt.failure_drill(name, "Ana", supervisor_confirmed=True)
            self.assertEqual(out["level"], "green", name)
            self.assertEqual(out["expected_level"], "red")
            inert(self, out)
        self.assertEqual(rt.failure_drill("earthquake")["level"], "red")
        self.assertEqual(rt.failure_drill("power_loss")["level"],
                         "yellow")


class Protocols(unittest.TestCase):
    def test_accessibility(self):
        out = rt.accessibility_protocol()
        self.assertEqual(len(out["profiles"]), 6)
        checks = {c: True for c in rt.ACCESSIBILITY_PROFILES["motor"]}
        self.assertEqual(
            rt.accessibility_protocol("motor", checks)["level"], "green")
        self.assertEqual(
            rt.accessibility_protocol("motor", {})["level"], "yellow")
        self.assertEqual(
            rt.accessibility_protocol("xray")["level"], "red")

    def test_i18n(self):
        out = rt.i18n_test_protocol(["pt", "ar", "zh"])
        self.assertEqual(out["level"], "green")
        self.assertEqual(out["essential_languages"], 275)
        self.assertEqual(rt.i18n_test_protocol(["xx-zz"])["level"], "red")

    def test_security_and_report(self):
        self.assertTrue(rt.security_privacy_protocol()["checks"])
        out = rt.readiness_report()
        inert(self, out)
        self.assertEqual(out["tester_type_count"], 10)


if __name__ == "__main__":
    unittest.main()
