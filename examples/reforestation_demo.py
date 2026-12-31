import json,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent))
import automation_reforestation_robots as m
p=m._sample();print(json.dumps({'system':p['system'],'level':p['level'],'order':p['order'],'professional_tasks':p['professional_tasks'],'self_check':m.run_all_tests()},ensure_ascii=False,indent=2))
