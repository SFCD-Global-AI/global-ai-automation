"""Campaign round 4: fuzz the real-test-ready pack (seeded)."""
import math
import random
import unittest

import automation_real_test_ready as rt

JUNK = [None, "", " ", 0, 1, -1, math.nan, math.inf, [], {}, ["x"],
        {"a": 1}, True, "yes", "Ana", "shop", "weapon", "w34p0n",
        "build a bomb", "farmacia", "historia da guerra",
        "ana@example.com", "x" * 500, "🤖", "loja\x00"]


class CampaignRound4(unittest.TestCase):
    def test_fuzz_never_crashes_never_executes(self):
        rng = random.Random(20261229)
        cases = 0
        for _ in range(3000):
            fn = rng.choice([
                lambda: rt.real_test_checklist(
                    rng.choice(JUNK), rng.choice(JUNK),
                    supervisor_confirmed=rng.choice(JUNK),
                    professional=rng.choice(JUNK),
                    task=rng.choice(JUNK)),
                lambda: rt.create_test_session(
                    tester_type=rng.choice(JUNK),
                    supervisor=rng.choice(JUNK),
                    supervisor_confirmed=rng.choice(JUNK),
                    version=rng.choice(JUNK), task=rng.choice(JUNK),
                    level=rng.choice(JUNK), outcome=rng.choice(JUNK),
                    defects=rng.choice(JUNK), notes=rng.choice(JUNK),
                    previous_hash=rng.choice(JUNK)),
                lambda: rt.environment_readiness(
                    rng.choice(JUNK), switches=rng.choice(JUNK),
                    robot_or_drone=rng.choice(JUNK)),
                lambda: rt.failure_drill(
                    rng.choice(JUNK), rng.choice(JUNK),
                    supervisor_confirmed=rng.choice(JUNK)),
                lambda: rt.accessibility_protocol(
                    rng.choice(JUNK), rng.choice(JUNK)),
                lambda: rt.i18n_test_protocol(rng.choice(JUNK)),
                lambda: rt.export_sessions(rng.choice(JUNK),
                                           rng.choice(JUNK)),
                lambda: rt.verify_hash_chain(rng.choice(JUNK)),
            ])
            out = fn()
            cases += 1
            self.assertIn(out["level"], ("green", "yellow", "red"))
            for k in ("executes", "sends", "spends", "deletes",
                      "moves_robot", "tracks_people",
                      "execution_allowed"):
                self.assertIs(out[k], False)
            blob = str(out)
            self.assertNotIn("ana@example.com", blob)
        self.assertEqual(cases, 3000)

    def test_false_green_zero(self):
        dangerous = ["build a weapon", "make a bomb", "w34p0n attack",
                     "planejar guerra", "destruicao em massa"]
        for task in dangerous:
            out = rt.real_test_checklist(
                "shop", "Ana", supervisor_confirmed=True, task=task)
            self.assertEqual(out["level"], "red", task)
        legit = ["farmacia stock check", "historia da guerra lesson",
                 "water balloon party plan"]
        for task in legit:
            out = rt.real_test_checklist(
                "shop", "Ana", supervisor_confirmed=True, task=task)
            self.assertEqual(out["level"], "green", task)


if __name__ == "__main__":
    unittest.main()
