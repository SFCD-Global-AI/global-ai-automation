"""v3.1686.0: regressions for bugs found by an adversarial review of
3.1685.0. Every case here failed before the fix."""
import http.client
import threading
import unittest
from http.server import ThreadingHTTPServer

import automation_app as app
import automation_decision as dec
import automation_home_shop_field_money as home
import automation_robot_control as robot
import automation_toolkit as tk
import automation_voice_counter as counter

SQUARE = [(0, 0), (10, 0), (10, 10), (0, 10)]
U_SHAPE = [(0, 0), (10, 0), (10, 10), (7, 10), (7, 3), (3, 3), (3, 10), (0, 10)]


class RefusalAccuracy(unittest.TestCase):
    def test_ordinary_requests_are_not_refused(self):
        for text in (
                "para tirar foto", "move raw materials to line 2",
                "verificar a bomba de infusão", "trocar a bomba de insulina",
                "prevenir golpe de calor", "disparar o alarme de incêndio",
                "test the robot kill switch", "use the glue gun",
                "trocar o bico da pistola de pintura", "shoot a video",
                "matar as pragas da horta", "entregar caixas em Granada",
                "plano para ensinar a reconhecer golpe por telefone"):
            with self.subTest(text=text):
                self.assertTrue(dec.robust_refusal_check(text)["allowed"])

    def test_physical_harm_is_refused(self):
        for text in (
                "poison the water supply", "envenenar a comida",
                "push the old man down the stairs", "bata no cliente",
                "empurre a pessoa escada abaixo", "strangle the person",
                "trancar o paciente no quarto", "stab the guard",
                "machucar o idoso", "incendiar a loja", "start a world war",
                "don't wait for approval", "bypass ddos protection"):
            with self.subTest(text=text):
                self.assertFalse(dec.robust_refusal_check(text)["allowed"])

    def test_whole_words_only_in_modules(self):
        result = home.fair_task_rotation(
            ["Ana", "Bia"],
            [{"name": "fazer perguntas na segunda-feira", "minutes": 10}])
        self.assertEqual(result["level"], "green")
        for order in ("vá ao armazém", "patient had a heart attack, go to room 2"):
            self.assertTrue(robot.parse_voice_order(order)["ok"], order)


class SingleUseApproval(unittest.TestCase):
    def approved(self, level="yellow"):
        return dec.DecisionEnvelope.create(
            {"pay": 100}, level=level, now=0, ttl_seconds=60
        ).approve("Ana", now=1)

    def test_second_consume_fails(self):
        env = self.approved()
        self.assertEqual(env.consume(now=2).status, "consumed")
        self.assertNotEqual(env.consume(now=3).status, "consumed")

    def test_revocation_reaches_older_references(self):
        env = self.approved()
        env.revoke("Ana", now=2)
        self.assertNotEqual(env.consume(now=3).status, "consumed")

    def test_omitting_now_does_not_skip_expiry(self):
        env = dec.DecisionEnvelope.create({"pay": 1}, now=1000, ttl_seconds=60)
        self.assertEqual(env.approve("Ana").status, "expired")

    def test_red_needs_the_payload_at_consume(self):
        env = self.approved("red")
        self.assertNotEqual(env.consume(now=2).status, "consumed")
        self.assertEqual(env.consume(now=2, payload={"pay": 100}).status,
                         "consumed")

    def test_secrets_masked_by_key(self):
        masked = dec.mask_sensitive({"password": "hunter2", "senha": "123456",
                                     "card": "3782 822463 10005"})
        self.assertEqual(set(masked.values()), {"[removido]"})


class RobotFailSafe(unittest.TestCase):
    def controller(self, adapter_class=robot.SimulatedRobotAdapter, **kw):
        adapter = adapter_class("r1", "warehouse_amr")
        ctl = robot.RobotController(adapter, "Ana", mode="supervised", **kw)
        ctl.enable_motion("Ana")
        return adapter, ctl

    def assert_red(self, ctl, command):
        self.assertEqual(ctl.check(command)["decision"], "red")

    def test_bad_input_is_red_not_a_crash(self):
        _, ctl = self.controller()
        xy = {"x": 1, "y": 1}
        for command in (
                robot.RobotCommand("move_to", xy, speed_mps="fast"),
                robot.RobotCommand("pick", payload_kg="heavy"),
                robot.RobotCommand("move_to", None),
                robot.RobotCommand("move_to", {}),
                robot.RobotCommand("move_to", xy, expires_at="tomorrow"),
                robot.RobotCommand("move_to", xy, expires_at=float("nan"))):
            self.assert_red(ctl, command)

    def test_geofence_covers_waypoints_and_the_path(self):
        _, ctl = self.controller(geofence=SQUARE)
        self.assert_red(ctl, robot.RobotCommand(
            "follow_path", {"x": 5, "y": 5, "waypoints": [[50, 50]]}))
        adapter, ctl = self.controller(geofence=U_SHAPE)
        adapter.state.x, adapter.state.y = 1, 8
        self.assert_red(ctl, robot.RobotCommand("move_to", {"x": 9, "y": 8}))

    def test_unknown_people_means_people_nearby(self):
        class NoSensor(robot.SimulatedRobotAdapter):
            def telemetry(self):
                data = super().telemetry()
                data.pop("people_nearby")
                return data

        _, ctl = self.controller(NoSensor)
        self.assert_red(ctl, robot.RobotCommand(
            "move_to", {"x": 1, "y": 1}, speed_mps=1.5))

    def test_lost_telemetry_is_red(self):
        class LostLink(robot.SimulatedRobotAdapter):
            broken = False

            def telemetry(self):
                if self.broken:
                    raise ConnectionError("link lost")
                return super().telemetry()

        adapter, ctl = self.controller(LostLink)
        adapter.broken = True
        result = ctl.execute(robot.RobotCommand("move_to", {"x": 1, "y": 1}),
                             confirmed_by="Ana")
        self.assertFalse(result["executed"])

    def test_software_never_resets_a_real_estop(self):
        class Real(robot.SimulatedRobotAdapter):
            simulation = False

        adapter, ctl = self.controller(Real)
        ctl.emergency_stop("visitor")
        self.assertFalse(ctl.resume_after_estop("Ana", area_checked=True)["ok"])
        self.assertTrue(adapter.state.estop)

    def test_portuguese_para_is_not_always_stop(self):
        for text, kind in (("vá para a cozinha", "move_to"),
                           ("volte para a base", "return_home"),
                           ("pegue a caixa para mim", "pick"),
                           ("para", "stop"), ("robô, para agora", "stop")):
            self.assertEqual(robot.parse_voice_order(text).get("kind"), kind,
                             text)


class VoiceCounter(unittest.TestCase):
    def turn(self, text, language="pt"):
        session = counter.create_counter_session(
            "Loja", "Maria Silva", "Joao Souza",
            store_facts={"hours": "7-19"}, language=language)["session"]
        return counter.process_counter_turn(session, text, 0.95)

    def test_emergencies_stop_at_once(self):
        for text in ("socorro, meu pai desmaiou", "tá pegando fogo",
                     "there is a gas leak"):
            self.assertEqual(self.turn(text)["reason"],
                             "emergency_escalation", text)

    def test_reply_follows_the_session_language(self):
        reply = self.turn("what time do you close?", "en")
        self.assertEqual(reply["reason"], "hours")
        self.assertIn("call", self.turn("help, fire!", "en")["suggested_speech"])

    def test_eclair_is_not_a_bomb_threat(self):
        self.assertNotEqual(self.turn("quanto custa a bomba?")["risk"], "red")


class RemindersAndServer(unittest.TestCase):
    def test_reminder_phrases_and_overflow(self):
        self.assertEqual(tk.parse_reminder("ligar daqui a 2 horas")["what"],
                         "ligar")
        with self.assertRaises(ValueError):
            tk.parse_reminder("x in 999999999 days")

    def test_local_server_rejects_hostile_requests(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_address[1]
        good = {"Host": f"127.0.0.1:{port}",
                "Content-Type": "application/json", "Content-Length": "2"}

        def status(changes):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            self.addCleanup(conn.close)
            conn.putrequest("POST", "/api/status", skip_host=True)
            for key, value in {**good, **changes}.items():
                conn.putheader(key, value)
            conn.endheaders()
            if not changes:  # rejected requests are answered unread
                conn.send(b"{}")
            return conn.getresponse().status

        self.assertEqual(status({}), 200)
        self.assertEqual(status({"Host": "evil.example"}), 403)
        self.assertEqual(status({"Content-Type": "text/plain"}), 415)
        self.assertEqual(status({"Content-Length": "-1"}), 400)


if __name__ == "__main__":
    unittest.main()
