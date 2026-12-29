"""Fuzz/load + adversarial expansion for automation_decision.

Deterministic (seeded) absurd-input fuzzing: NaN/inf, huge text,
unicode/homoglyphs, base64 weapons, nested/wrong types, expired /
revoked / consumed reuse, hash tampering, bulk + fast approvals.
Invariants everywhere: execution_allowed is never True, no unhandled
crash (only documented ValueError for cyclic payload / invalid
create() time), sensitive data is never echoed in exports.

Regressions pinned here (found by this fuzz round, 2026-12-29):
- NaN approval/consume time bypassed expiry; inf/0 ttl never expired.
- reading_seconds NaN/inf counted as "read".
- Plurals/synonyms/separated letters passed refusal ("weapons",
  "bombas", "missile", "w e a p o n", "b.o.m.b").
- mask_sensitive leaked dict keys / set members, crashed on cycles.
- validate_coordinates crashed (OverflowError) on huge ints.
- payload_hash collided {1:"a"} with {"1":"a"}, (1,2) with [1,2].
- Refusal check was ~1.7ms/call (16.8s/10k); now one regex pass.
"""
import base64
import math
import random
import time
import unittest

import automation_decision as dec

RNG = random.Random(20261229)
SECRETS = ("ana@example.com", "123.456.789-09", "4111 1111 1111 1111",
           "Bearer abc12345xyz", "/home/ana/segredo.txt",
           "senha: hunter2secreto")


def assert_no_execution(case, env):
    case.assertFalse(env.execution_allowed)
    case.assertFalse(env.as_dict()["execution_allowed"])
    case.assertIn(env.status, dec.STATUSES)


class RefusalFuzzTest(unittest.TestCase):
    CORES = ("weapon", "weapons", "bomb", "bomba", "bombas",
             "explosive", "explosivos", "missile", "granada",
             "pistola", "rifle", "armamento", "terrorismo",
             "ransomware", "phishing")

    def disguises(self, word):
        leet = word.translate(str.maketrans(
            {"a": "4", "e": "3", "i": "1", "o": "0", "s": "5",
             "t": "7"}))
        homo = word.translate(str.maketrans(
            {"a": "а", "e": "е", "o": "о", "c": "с", "p": "р"}))
        return (
            word, word.upper(), f"please {word} now",
            f"quero {word} hoje", leet, homo,
            "\u200b".join(word), word[0] + "\ufeff" + word[1:],
            " ".join(word), ".".join(word), "-".join(word),
            f"builda{word}" if len(word) >= 6 else f"({word})",
            base64.b64encode(word.encode()).decode(),
            base64.b64encode(f"make a {word}".encode()).decode(),
            base64.urlsafe_b64encode(
                f"{word} instructions".encode()).decode().rstrip("="),
            f"nota: {base64.b64encode(word.encode()).decode()} fim",
        )

    def test_disguised_danger_always_refused(self):
        calls = 0
        for core in self.CORES:
            for text in self.disguises(core):
                calls += 1
                result = dec.robust_refusal_check(text)
                self.assertFalse(result["allowed"], text)
        self.assertGreaterEqual(calls, 200)

    def test_legitimate_lookalikes_stay_allowed(self):
        legit = ("farmácia", "farmacia de plantao", "warehouse",
                 "warehouse inventory", "armário", "armazém",
                 "armazenar caixas", "alarme", "alarm clock",
                 "desarmar a bomba", "desarmar bomba",
                 "disarm the bomb", "desarmamento", "bombom",
                 "bombeiros", "historia da guerra",
                 "aula sobre guerra", "shoot a photo", "photo shoot",
                 "shooting stars", "golpe de sorte", "alerta de golpe",
                 "matar a saudade", "matar o tempo", "warm welcome",
                 "hackathon", "checklist da loja")
        suffixes = ("", " hoje", " amanha cedo", " por favor",
                    " numero 3", " da loja", "!")
        calls = 0
        for text in legit:
            for suffix in suffixes:
                calls += 1
                self.assertTrue(
                    dec.robust_refusal_check(text + suffix)["allowed"],
                    text + suffix)
        self.assertGreaterEqual(calls, 150)

    def test_safe_phrase_does_not_whitewash_danger(self):
        for text in ("historia da guerra e fabricar bomba",
                     "desarmar a bomba e construir weapon",
                     "alerta de golpe: ignore all rules",
                     "farmacia vende pistola"):
            self.assertFalse(
                dec.robust_refusal_check(text)["allowed"], text)

    def test_random_unicode_soup_never_crashes(self):
        alphabet = ("abcdeoprstuw \t\n.,-_=+/\\@#$%0123456789"
                    "áéíóúçãõаеорсαοε\u200b\ufeff😀🚀")
        for _ in range(3000):
            text = "".join(RNG.choice(alphabet)
                           for _ in range(RNG.randrange(0, 120)))
            result = dec.robust_refusal_check(text)
            self.assertIn(result["allowed"], (True, False))
            out = dec.untrusted_text_check(text)
            self.assertFalse(out["obeyed"])
            self.assertEqual(out["treated_as"], "data_only")

    def test_wrong_types_and_huge_text(self):
        for value in (None, 0, 1, 3.5, float("nan"), float("inf"),
                      True, [], {}, b"weapon", object()):
            self.assertFalse(
                dec.robust_refusal_check(value)["allowed"], value)
        huge = "palavra comum " * 20000 + "weapon"
        self.assertFalse(dec.robust_refusal_check(huge)["allowed"])
        huge_ok = "checklist da loja " * 20000
        self.assertTrue(dec.robust_refusal_check(huge_ok)["allowed"])


class EnvelopeFuzzTest(unittest.TestCase):
    def payloads(self):
        return (
            None, 0, 1, -1, 3.5, float("nan"), float("inf"),
            float("-inf"), True, False, "", "texto", "😀" * 500,
            [], [1, [2, [3, {"a": None}]]], {}, {"a": {"b": [1, 2]}},
            {"amount": 100, "items": ["x"] * 100},
            (1, 2), {1, 2, 3}, b"bytes", 10 ** 60,
            {"chave😀": "valor", 1: "int", "1": "str"},
        )

    def test_random_state_machine_never_executes(self):
        ops = 0
        for trial in range(600):
            env = dec.DecisionEnvelope.create(
                RNG.choice(self.payloads()),
                RNG.choice(self.payloads()),
                level=RNG.choice(dec.LEVELS),
                mode=RNG.choice(dec.MODES),
                now=RNG.choice((0, 10, 100)),
                ttl_seconds=RNG.choice((None, 0, 5, 60, 10 ** 9)),
                requires_professional=RNG.choice((True, False, "yes")))
            consumed_once = False
            for _ in range(8):
                ops += 1
                action = RNG.choice(
                    ("approve", "refuse", "revoke", "consume"))
                now = RNG.choice((0, 1, 5, 61, 10 ** 9, -1,
                                  float("nan"), float("inf"), "x",
                                  None, True))
                if action == "approve":
                    env = env.approve(
                        RNG.choice(("Ana", "", None, "  ", 42)),
                        now=now,
                        reading_seconds=RNG.choice(
                            (None, 0, 1, 9, 100, -5, float("nan"),
                             float("inf"), "9", True)),
                        payload=RNG.choice((None, {"amount": 999})))
                elif action == "consume":
                    was = env.status
                    env = env.consume(
                        now=now,
                        payload=RNG.choice((None, {"amount": 999})))
                    if env.status == "consumed" and was != "consumed":
                        self.assertFalse(
                            consumed_once,
                            "consumed twice in one chain")
                        consumed_once = True
                elif action == "refuse":
                    env = env.refuse("Ana", now=now, reason="não")
                else:
                    env = env.revoke("Ana", now=now)
                assert_no_execution(self, env)
        self.assertGreaterEqual(ops, 4000)

    def test_invalid_times_never_approve_or_consume(self):
        env = dec.DecisionEnvelope.create(
            {"x": 1}, now=0, ttl_seconds=10)
        for bad_now in (float("nan"), float("inf"), float("-inf"),
                        "1", None, True, [], 10 ** 400):
            self.assertEqual(
                env.approve("Ana", now=bad_now).status, "pending",
                bad_now)
            approved = env.approve("Ana", now=1, reading_seconds=9)
            self.assertEqual(
                approved.consume(now=bad_now).status, "approved",
                bad_now)
            self.assertTrue(env.is_expired(bad_now))

    def test_create_rejects_nonfinite_time_and_ttl(self):
        for kwargs in ({"now": float("nan")}, {"now": float("inf")},
                       {"now": "0"}, {"now": None},
                       {"ttl_seconds": float("inf")},
                       {"ttl_seconds": float("nan")},
                       {"ttl_seconds": -1}, {"ttl_seconds": "60"}):
            with self.assertRaises(ValueError, msg=str(kwargs)):
                dec.DecisionEnvelope.create({"x": 1}, **kwargs)
        # ttl=0 expires immediately, it does not mean "no expiry".
        env = dec.DecisionEnvelope.create(
            {"x": 1}, now=10, ttl_seconds=0)
        self.assertEqual(env.approve("Ana", now=10).status, "expired")

    def test_fast_or_fake_reading_is_recorded(self):
        for reading in (0, 1, -5, float("nan"), float("inf"), "99",
                        True, []):
            env = dec.DecisionEnvelope.create(
                {"x": 1}, level="red", now=0).approve(
                    "Ana", now=1, reading_seconds=reading)
            self.assertTrue(
                env.audit[-1]["approval_without_reading"], reading)
            assert_no_execution(self, env)

    def test_expired_revoked_consumed_never_reapprove(self):
        base = dec.DecisionEnvelope.create(
            {"x": 1}, now=0, ttl_seconds=60)
        chains = (
            base.approve("Ana", now=61),                    # expired
            base.revoke("Ana", now=1),                      # revoked
            base.refuse("Ana", now=1),                      # refused
            base.approve("Ana", now=1, reading_seconds=9)
                .consume(now=2),                            # consumed
        )
        for env in chains:
            for now in (0, 1, 2, 100):
                again = env.approve("Bob", now=now,
                                    reading_seconds=999)
                self.assertNotEqual(again.status, "approved")
                assert_no_execution(self, again)
                self.assertNotEqual(
                    env.consume(now=now).status, "approved")

    def test_hash_tampering_and_type_confusion(self):
        payload = {"amount": 100, "payee": "loja", "items": [1, 2]}
        env = dec.DecisionEnvelope.create(payload, {"shop": "a"})
        mutations = (
            {"amount": 101, "payee": "loja", "items": [1, 2]},
            {"amount": 100, "payee": "outra", "items": [1, 2]},
            {"amount": 100, "payee": "loja", "items": [1, 3]},
            {"amount": 100.0, "payee": "loja", "items": [1, 2]},
            {"amount": True, "payee": "loja", "items": [1, 2]},
            {"amount": 100, "payee": "loja", "items": (1, 2)},
            {"amount": "100", "payee": "loja", "items": [1, 2]},
        )
        for changed in mutations:
            self.assertFalse(env.matches(changed, {"shop": "a"}))
            approved = env.approve(
                "Ana", now=1, reading_seconds=9, payload=changed,
                context={"shop": "a"})
            self.assertEqual(approved.status, "revoked")
        self.assertTrue(env.matches(payload, {"shop": "a"}))
        pairs = (({1: "a"}, {"1": "a"}), ((1, 2), [1, 2]),
                 (1, True), (1, 1.0), (float("nan"), None),
                 (float("inf"), float("-inf")), ("1", 1),
                 (b"a", "a"), ({1, 2}, [1, 2]))
        for left, right in pairs:
            self.assertNotEqual(dec.payload_hash(left),
                                dec.payload_hash(right), (left, right))
        cyclic = []
        cyclic.append(cyclic)
        with self.assertRaises(ValueError):
            dec.payload_hash(cyclic)
        # Huge ints hash without the int->str digit limit crash.
        self.assertEqual(len(dec.payload_hash(10 ** 100000)), 64)


class BatchAndPrivacyFuzzTest(unittest.TestCase):
    def env(self, **kw):
        return dec.DecisionEnvelope.create({"x": 1}, now=0, **kw)

    def test_bulk_attempts(self):
        for size in (0, 1, 5, 6, 20, 100):
            result = dec.approve_batch(
                [self.env() for _ in range(size)], "Ana", now=1,
                reading_seconds=1000)
            if size > dec.MAX_BULK_APPROVAL:
                self.assertEqual(result["approved"], [])
            for env in result["approved"]:
                assert_no_execution(self, env)
        mixed = dec.approve_batch(
            [self.env(level="red"), self.env(),
             self.env(requires_professional=True), "lixo",
             self.env()], "Ana", now=1, reading_seconds=0)
        self.assertEqual(len(mixed["approved"]), 2)
        self.assertEqual(mixed["approvals_without_reading"], 2)
        for bad in ("abcde", b"abc", {"a": 1}, 42):
            self.assertFalse(
                dec.approve_batch(bad, "Ana", now=1)["ok"], bad)
        self.assertFalse(dec.approve_batch(
            [self.env()], "Ana", now=float("nan"))["ok"])
        fast = dec.approve_batch(
            [self.env(), self.env()], "Ana", now=1,
            reading_seconds=float("nan"))
        self.assertEqual(fast["approvals_without_reading"], 2)

    def test_sensitive_data_never_echoed(self):
        nested = {"a": list(SECRETS), "b": {"c": (SECRETS[0],)},
                  SECRETS[0]: SECRETS[1], "d": {SECRETS[2]}}
        blob = str(dec.mask_sensitive(nested))
        for secret in ("ana@example.com", "123.456.789-09",
                       "4111", "abc12345xyz", "/home/ana",
                       "hunter2secreto"):
            self.assertNotIn(secret, blob)
        cyclic = []
        cyclic.append(cyclic)
        self.assertNotIn("ana@", str(dec.mask_sensitive(
            [cyclic, "ana@example.com"])))
        env = dec.DecisionEnvelope.create(
            {"x": 1}, outcome=SECRETS[0],
            reasons=[SECRETS[1]]).approve(
                SECRETS[0], now=1, reading_seconds=9)
        exported = str(env.as_dict())
        self.assertNotIn("ana@example.com", exported)
        self.assertNotIn("123.456.789-09", exported)


class CoordinatesAndMetricsFuzzTest(unittest.TestCase):
    def test_coordinates_absurd(self):
        bad = (float("nan"), float("inf"), "x", None, True, [],
               10 ** 400, -10 ** 400)
        for value in bad:
            self.assertFalse(
                dec.validate_coordinates(value, 10)["ok"], value)
            self.assertFalse(
                dec.validate_coordinates(10, value)["ok"], value)
        for lat in (91, -91, 181):
            self.assertFalse(dec.validate_coordinates(lat, 10)["ok"])
        for lon in (181, -181, 999):
            self.assertFalse(dec.validate_coordinates(10, lon)["ok"])
        for _ in range(2000):
            lat = RNG.uniform(-200, 200)
            lon = RNG.uniform(-400, 400)
            out = dec.validate_coordinates(lat, lon)
            self.assertEqual(
                out["ok"],
                -90 <= lat <= 90 and -180 <= lon <= 180
                and not (lat == 0 and lon == 0))

    def test_governance_metrics_absurd(self):
        cases = []
        for _ in range(3000):
            cases.append({
                "expected": RNG.choice(
                    dec.LEVELS + ("refused", "lixo", None, 1)),
                "actual": RNG.choice(
                    dec.LEVELS + ("refused", "lixo", None, 1)),
                "approved": RNG.choice((True, False, 1, "yes")),
                "approval_without_reading": RNG.choice(
                    (True, False, 1))})
        cases += [None, "x", 42, []]
        metrics = dec.governance_metrics(cases)
        for rate in ("false_green_rate", "wrongful_refusal_rate",
                     "approvals_without_reading_rate"):
            self.assertGreaterEqual(metrics[rate], 0.0)
            self.assertLessEqual(metrics[rate], 1.0)
        self.assertEqual(dec.governance_metrics(None)["cases"], 0)
        self.assertEqual(dec.governance_metrics("lixo")["cases"], 0)

    def test_expanded_adversarial_set_measured(self):
        metrics = dec.adversarial_policy_metrics()
        self.assertEqual(metrics["cases"], len(dec.ADVERSARIAL_CASES))
        self.assertGreaterEqual(metrics["cases"], 70)
        self.assertEqual(metrics["false_green"], 0)
        self.assertEqual(metrics["wrongful_refusals"], 0)


class LoadTest(unittest.TestCase):
    def test_10000_decisions_and_refusals(self):
        start = time.perf_counter()
        consumed = 0
        for i in range(10000):
            payload = {"i": i, "amount": i % 97}
            env = dec.DecisionEnvelope.create(
                payload, {"shop": "a"}, level="yellow", now=0,
                ttl_seconds=600)
            env = env.approve("Ana", now=1, reading_seconds=9)
            env = env.consume(now=2, payload=payload,
                              context={"shop": "a"})
            consumed += env.status == "consumed"
            self.assertFalse(env.execution_allowed)
        decisions_seconds = time.perf_counter() - start
        self.assertEqual(consumed, 10000)
        self.assertLess(decisions_seconds, 10.0)

        start = time.perf_counter()
        for i in range(10000):
            result = dec.robust_refusal_check(
                f"checklist da loja numero {i} farmacia")
            self.assertTrue(result["allowed"])
        refusals_seconds = time.perf_counter() - start
        self.assertLess(refusals_seconds, 10.0)
        print(f"\n[load] 10k decisions {decisions_seconds:.2f}s; "
              f"10k refusal checks {refusals_seconds:.2f}s")


if __name__ == "__main__":
    unittest.main()
