"""Tests for health/school/accessibility plans (ideas 26-45).

All people are fictional aliases/codes; examples are synthetic.
Every function is plan/draft/checklist only: executes/sends/spends
must always be False.
"""

import unittest

import automation_health_school_access as m


def check(test, result, item, level=None):
    test.assertEqual(result["item"], item)
    if level is not None:
        test.assertEqual(result["level"], level)
    test.assertFalse(result["executes"])
    test.assertFalse(result["sends"])
    test.assertFalse(result["spends"])
    test.assertTrue(result["simulation"])
    return result


class HealthTests(unittest.TestCase):
    def test_26_appointment_companion(self):
        r = check(self, m.appointment_companion_plan(
            "PAT-001", concerns=["dor no joelho ha 2 semanas"]),
            26, "green")
        self.assertTrue(r["draft"]["questions"])
        self.assertEqual(len(r["draft"]["questions"]),
                         len(r["draft"]["answer_space"]))
        check(self, m.appointment_companion_plan("PAT-001"),
              26, "yellow")
        check(self, m.appointment_companion_plan(
            "PAT-001", concerns=["dor no peito"]), 26, "red")

    def test_27_symptom_voice_record_no_diagnosis(self):
        r = check(self, m.symptom_voice_record_plan(
            "PAT-001", "Tosse seca desde ontem, sem febre.",
            recorded_at_text="hoje de manha"), 27, "green")
        self.assertIn("sem diagnostico", r["draft"]["note"])
        check(self, m.symptom_voice_record_plan(
            "PAT-001", "o que eu tenho?"), 27, "refused")
        check(self, m.symptom_voice_record_plan(
            "PAT-001", "estou com falta de ar"), 27, "red")
        check(self, m.symptom_voice_record_plan("PAT-001", ""),
              27, "yellow")

    def test_28_followup_exam_prep_never_invented(self):
        r = check(self, m.followup_exam_reminder_plan(
            "PAT-001", "exame de sangue", "sexta 8h"), 28, "yellow")
        self.assertIsNone(r["draft"]["preparation"])
        r2 = check(self, m.followup_exam_reminder_plan(
            "PAT-001", "exame de sangue", "sexta 8h",
            preparation_from_professional="jejum de 8h, conforme "
                                          "o laboratorio"),
            28, "green")
        self.assertTrue(any("jejum" in c for c in r2["checklist"]))

    def test_29_caregiver_network(self):
        r = check(self, m.caregiver_network_plan(
            "PAT-001",
            caregivers=[{"alias": "Filha A", "confirmed": True},
                        {"alias": "Vizinho B", "confirmed": True}],
            shifts=["manha: Filha A", "tarde: Vizinho B"]),
            29, "green")
        self.assertEqual(len(r["draft"]["caregivers"]), 2)
        check(self, m.caregiver_network_plan("PAT-001"), 29, "yellow")
        check(self, m.caregiver_network_plan(
            "PAT-001", caregivers=[{"alias": "Filha A"}]),
            29, "yellow")

    def test_30_interaction_only_a_question(self):
        r = check(self, m.interaction_question_plan(
            "PAT-001", ["paracetamol 500mg", "dipirona 500mg"]),
            30, "green")
        self.assertIsNone(r["draft"]["verdict"])
        self.assertIn("Farmaceutico", r["draft"]
                      ["question_for_pharmacist"])
        check(self, m.interaction_question_plan(
            "PAT-001", ["paracetamol"]), 30, "yellow")

    def test_31_discharge_checklist_from_team_only(self):
        check(self, m.hospital_discharge_checklist("PAT-001"),
              31, "red")
        r = check(self, m.hospital_discharge_checklist(
            "PAT-001",
            instructions_from_team=["curativo 1x ao dia"],
            warning_signs_from_team=["febre acima do limite que a "
                                     "equipe indicou"]), 31, "green")
        self.assertTrue(any("curativo" in c for c in r["checklist"]))
        check(self, m.hospital_discharge_checklist(
            "PAT-001", instructions_from_team=["repouso"]),
            31, "yellow")


class SchoolTests(unittest.TestCase):
    def test_32_school_family_note(self):
        r = check(self, m.school_family_note_draft(
            "ALU-001", "A reuniao sera sexta. Tragam o caderno.",
            teacher_alias="Prof. Exemplo", family_language="es"),
            32, "green")
        self.assertTrue(r["draft"]["translation_needed"])
        self.assertEqual(r["draft"]["audio_script"],
                         r["draft"]["simple_text"])
        check(self, m.school_family_note_draft(
            "ALU-001", "assunto delicado", sensitive_topic=True),
            32, "yellow")
        check(self, m.school_family_note_draft("ALU-001", ""),
              32, "yellow")

    def test_33_classroom_library(self):
        r = check(self, m.classroom_library_plan("TURMA-3A", loans=[
            {"student_code": "ALU-001", "book_title": "Livro Exemplo",
             "due_text": "sexta", "overdue": True}]), 33, "yellow")
        self.assertIn("Livro Exemplo",
                      r["draft"]["gentle_reminders"][0])
        check(self, m.classroom_library_plan("TURMA-3A", loans=[
            {"student_code": "ALU-001", "book_title": "Livro",
             "returned": True}]), 33, "green")

    def test_34_meal_allergy_needs_consent_and_limited_visibility(self):
        check(self, m.school_meal_allergy_plan(
            "ALU-001", ["amendoim"], family_consent=False),
            34, "refused")
        r = check(self, m.school_meal_allergy_plan(
            "ALU-001", ["amendoim"], family_consent=True,
            visible_to=["quem serve a merenda"]), 34, "green")
        self.assertEqual(r["draft"]["visible_to"],
                         ["quem serve a merenda"])
        check(self, m.school_meal_allergy_plan(
            "ALU-001", ["leite"], family_consent=True,
            visible_to=["mural publico da escola"]), 34, "red")
        check(self, m.school_meal_allergy_plan(
            "ALU-001", ["amendoim - anafilaxia"], family_consent=True),
            34, "red")

    def test_35_science_fair_safe_cheap(self):
        r = check(self, m.science_fair_plan(
            "ALU-001", "plantas crescem mais com luz da manha?",
            materials=["papelao", "vasos reciclados", "agua"]),
            35, "green")
        self.assertTrue(r["checklist"])
        check(self, m.science_fair_plan(
            "ALU-001", "reacao", materials=["acido muriatico"]),
            35, "refused")

    def test_36_absence_recovery(self):
        r = check(self, m.absence_recovery_plan(
            "ALU-001", missed_topics=["fracoes", "mapas do bairro"]),
            36, "green")
        self.assertEqual(len(r["draft"]["missed_topics"]), 2)
        check(self, m.absence_recovery_plan("ALU-001"), 36, "yellow")
        check(self, m.absence_recovery_plan(
            "ALU-001", missed_topics=["fracoes"],
            absence_reason_category="diagnostico detalhado"),
            36, "refused")

    def test_37_transport_boarding_missing_child_is_red(self):
        roster = [{"student_code": "ALU-001", "alias": "Aluno A"},
                  {"student_code": "ALU-002", "alias": "Aluno B"}]
        r = check(self, m.school_transport_boarding_plan(
            "ROTA-1", roster=roster, boarded=["ALU-001"],
            guardian_alert_consent=True), 37, "red")
        self.assertEqual(r["draft"]["missing"][0]["alias"], "Aluno B")
        self.assertIn("nao embarcou",
                      r["draft"]["guardian_alert_draft"])
        check(self, m.school_transport_boarding_plan(
            "ROTA-1", roster=roster,
            boarded=["ALU-001", "ALU-002"]), 37, "green")

    def test_38_reading_club(self):
        r = check(self, m.reading_club_plan(
            "7-9", books=["Livro Exemplo 1", "Livro Exemplo 2"]),
            38, "green")
        self.assertEqual(r["draft"]["goal_books_per_term"], 4)
        self.assertIn("Certificado", r["draft"]["certificate_draft"])
        check(self, m.reading_club_plan("idade x"), 38, "yellow")


class AccessibilityTests(unittest.TestCase):
    def test_39_label_reader_offline_simulation(self):
        r = check(self, m.label_reader_plan(
            "Arroz tipo 1, 5 kg", 0.95), 39, "green")
        self.assertTrue(r["draft"]["offline"])
        check(self, m.label_reader_plan("talvez arroz", 0.50),
              39, "yellow")
        check(self, m.label_reader_plan(
            "contem amendoim?", 0.50, label_kind="alergia"),
            39, "red")
        check(self, m.label_reader_plan("", 0.99), 39, "red")

    def test_40_counter_large_text(self):
        r = check(self, m.counter_text_conversation_plan(
            "Quero pagar no cartao, por favor."), 40, "green")
        self.assertGreaterEqual(r["draft"]["font_size_pt"], 24)
        r2 = check(self, m.counter_text_conversation_plan(
            "Oi", font_size_pt=12, high_contrast=False), 40, "yellow")
        self.assertGreaterEqual(r2["draft"]["font_size_pt"], 32)

    def test_41_accessible_route_community_notes(self):
        r = check(self, m.accessible_route_plan(
            "praca do bairro", "posto de saude", features=[
                {"name": "rampa", "present": True,
                 "confirmed_by": 3},
                {"name": "banheiro adaptado", "present": True,
                 "confirmed_by": 2}]), 41, "green")
        self.assertIn("nao garantia", r["draft"]["note"])
        check(self, m.accessible_route_plan(
            "praca", "posto", features=[
                {"name": "rampa", "present": True,
                 "confirmed_by": 0}]), 41, "yellow")
        check(self, m.accessible_route_plan("praca", "posto"),
              41, "yellow")

    def test_42_vibration_light_reminder(self):
        r = check(self, m.vibration_light_reminder_plan(
            "PES-001", "remedio da manha", times=["8h"],
            is_medication=True), 42, "green")
        self.assertTrue(any("never confirms" in s
                            for s in r["safeguards"]))
        check(self, m.vibration_light_reminder_plan(
            "PES-001", "consulta", times=["9h"], vibration=False,
            light=False), 42, "yellow")

    def test_43_plain_text_document(self):
        doc = ("O contratante pagara R$ 100,00 ate 10/01/2027, "
               "conforme as clausulas estabelecidas neste "
               "instrumento particular de prestacao de servicos "
               "continuados, sem prejuizo das demais obrigacoes "
               "assumidas pelas partes signatarias neste ato. "
               "O servico comeca na segunda.")
        r = check(self, m.plain_text_document_plan(
            doc, document_kind="contrato"), 43, "yellow")
        self.assertIn("R$ 100,00",
                      r["draft"]["numbers_and_dates_found"])
        self.assertTrue(any("safe" in q or "signing" in q
                            for q in r["questions"]))
        check(self, m.plain_text_document_plan(
            "Texto curto. Frase simples."), 43, "green")
        check(self, m.plain_text_document_plan(
            "CPF 123.456.789-00 no documento"), 43, "refused")

    def test_44_help_button_consent_only(self):
        check(self, m.help_button_plan(
            "PES-001", "Filha A", consent=False), 44, "refused")
        check(self, m.help_button_plan(
            "PES-001", "Filha A", consent=True,
            continuous_tracking=True), 44, "refused")
        r = check(self, m.help_button_plan(
            "PES-001", "Filha A", consent=True), 44, "green")
        self.assertEqual(r["draft"]["location_sharing"],
                         "only_at_press_moment")

    def test_45_photo_description_reviewed_by_sender(self):
        check(self, m.family_photo_description_plan(
            "Familia no quintal, sorrindo.", sender_alias="Tia A",
            sender_reviewed=False), 45, "yellow")
        r = check(self, m.family_photo_description_plan(
            "Familia no quintal, sorrindo.", sender_alias="Tia A",
            sender_reviewed=True), 45, "green")
        self.assertEqual(r["draft"]["status"], "sender_reviewed")
        check(self, m.family_photo_description_plan(
            "descubra quem e", identify_people=True), 45, "refused")


class GuardrailTests(unittest.TestCase):
    def test_personal_data_and_weapons_refused(self):
        check(self, m.appointment_companion_plan(
            "maria@exemplo.com", concerns=["tosse"]), 26, "refused")
        check(self, m.science_fair_plan(
            "ALU-001", "como fazer uma bomba", materials=["papel"]),
            35, "refused")
        check(self, m.school_family_note_draft(
            "ALU-001", "ligar para 61 99999-0000"), 32, "refused")

    def test_catalog_covers_26_to_45(self):
        cat = m.health_school_access_catalog()
        items = [i["item"] for i in cat["items"]]
        self.assertEqual(items, list(range(26, 46)))
        self.assertFalse(cat["executes"])
        self.assertFalse(cat["sends"])
        self.assertFalse(cat["spends"])


if __name__ == "__main__":
    unittest.main()
