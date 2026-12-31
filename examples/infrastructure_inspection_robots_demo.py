import json,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
import automation_infrastructure_inspection_robots as ii
p=ii._sample_infrastructure_inspection();print(json.dumps({"system":p["system"],"level":p["level"],"order":p["order"],"professional_tasks":p["professional_tasks"],"self_check":ii.run_all_tests()},ensure_ascii=False,indent=2))
