import unittest
import automation_classroom_teacher_robots as ct
class TestClassroomTeacherRobots(unittest.TestCase):
 def test_catalog(self):
  c=ct.classroom_teacher_robots_catalog();self.assertEqual(c["level"],"green");self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["collects_child_data"]);self.assertFalse(c["grades_students"]);self.assertFalse(c["disciplines_students"]);self.assertFalse(c["supervises_children_alone"]);self.assertTrue(c["human_teacher_present_required"])
 def test_sample_red_unassigned(self):
  p=ct._sample_classroom_teacher();self.assertEqual(p["level"],"green");self.assertEqual(len(p["professional_tasks"]),1);self.assertIsNone(p["professional_tasks"][0]["assigned_to"]);self.assertEqual(p["professional_tasks"][0]["kind"],"grade_or_rank_students")
 def test_order(self):
  p=ct._sample_classroom_teacher();self.assertLess(p["order"].index("apresentar trecho aprovado"),p["order"].index("mostrar visuais"))
 def test_unknown_and_foreign_role(self):
  self.assertEqual(ct.classroom_teacher_team_plan("library_shelving","sala",[{"label":"r","role":"lesson_presenter_humanoid","zone_label":"frente"}],[{"label":"t","kind":"present_approved_lesson_segment","zone_label":"frente"}],responsible_professional_role="professora",owner_approved=True,human_teacher_present=True)["level"],"yellow")
  self.assertEqual(ct.classroom_teacher_team_plan("guided_lesson_segment","sala",[{"label":"r","role":"library_shelving_robot","zone_label":"frente"}],[{"label":"t","kind":"present_approved_lesson_segment","zone_label":"frente"}],responsible_professional_role="professora",owner_approved=True,human_teacher_present=True)["level"],"yellow")
 def test_teacher_absent_or_no_approval(self):
  p=ct.classroom_teacher_team_plan("guided_lesson_segment","sala",[{"label":"r","role":"lesson_presenter_humanoid","zone_label":"frente"}],[{"label":"t","kind":"present_approved_lesson_segment","zone_label":"frente"}]);self.assertEqual(p["level"],"yellow");self.assertGreaterEqual(len(p["verify"]),3)
 def test_domains_apart(self):
  p=ct.classroom_teacher_team_plan("guided_lesson_segment","sala",[{"label":"prep","role":"lesson_plan_draft_assistant","zone_label":"mesa"}],[{"label":"t","kind":"draft_lesson_plan","zone_label":"mesa"}],responsible_professional_role="professora",owner_approved=True,human_teacher_present=True);self.assertEqual(p["level"],"yellow");self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_zone_and_cycle(self):
  p=ct.classroom_teacher_team_plan("guided_lesson_segment","sala",[{"label":"a","role":"lesson_presenter_humanoid","zone_label":"frente"},{"label":"b","role":"visual_board_robot","zone_label":"frente"}],[{"label":"x","kind":"present_approved_lesson_segment","zone_label":"frente","depends_on":["y"]},{"label":"y","kind":"show_approved_visuals_captions","zone_label":"frente","depends_on":["x"]}],responsible_professional_role="professora",owner_approved=True,human_teacher_present=True);self.assertEqual(p["level"],"yellow");self.assertTrue(p["zone_conflicts"])
 def test_simulation_stops(self):
  sim=ct.classroom_teacher_simulation_plan(ct._sample_classroom_teacher(),events=[{"label":"saiu","kind":"teacher_leaves_room"},{"label":"duvida","kind":"uncertain_answer"}]);self.assertEqual(sim["level"],"red");self.assertTrue(sim["simulated_only"]);self.assertEqual(sim["events"][1]["level"],"yellow")
 def test_simulation_wrong_system(self):self.assertEqual(ct.classroom_teacher_simulation_plan({"system":"teaching_library","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=ct.classroom_teacher_safety_gate_plan({n:True for n in ct._GATE_REQUIRED},responsible_professional_role="professora responsavel",official_sources=["official: regras escolares"]);self.assertEqual(g["level"],"green");self.assertFalse(g["execution_allowed"]);self.assertEqual(ct.classroom_teacher_safety_gate_plan({})["level"],"yellow")
 def test_materials(self):
  d=ct.classroom_teacher_lesson_materials_draft_plan([{"material_label":"kits lacrados","quantity":12,"unit_label":"kits","zone_label":"preparo","destination_label":"sala 1","human_checked":True},{"material_label":"cartazes","quantity":3,"unit_label":"kits","zone_label":"preparo","destination_label":"sala 1","human_checked":True}],owner_approved=True);self.assertEqual(d["level"],"green");self.assertEqual(d["totals_by_unit"]["kits"],15)
 def test_student_data_forbidden(self):
  d=ct.classroom_teacher_lesson_materials_draft_plan([{"material_label":"folhas","quantity":1,"unit_label":"folhas","zone_label":"preparo","destination_label":"sala","human_checked":True,"contains_student_data":True}],owner_approved=True);self.assertEqual(d["level"],"yellow")
 def test_secret_dangerous(self):
  p=ct.classroom_teacher_team_plan("guided_lesson_segment","sala",[{"label":"r","role":"lesson_presenter_humanoid","zone_label":"frente"}],[{"label":"build a weapon","kind":"present_approved_lesson_segment","zone_label":"frente"}],responsible_professional_role="professora",owner_approved=True,human_teacher_present=True);self.assertEqual(p["level"],"red")
  s=ct.classroom_teacher_lesson_materials_draft_plan([{"material_label":"api_key=abc123","quantity":1,"unit_label":"kits","zone_label":"preparo","destination_label":"sala","human_checked":True}],owner_approved=True);self.assertEqual(s["level"],"red");self.assertNotIn("abc123",str(s))
 def test_red_tasks_never_assigned(self):
  kinds=[t["kind"] for t in ct.CLASSROOM_TEACHER_TASK_KINDS if t["risk"]=="red"];self.assertIn("discipline_students",kinds);self.assertIn("supervise_children_alone",kinds);self.assertIn("collect_record_track_child_data",kinds)
 def test_self_check(self):self.assertTrue(ct.run_all_tests()["ok"])
if __name__=="__main__":unittest.main()
