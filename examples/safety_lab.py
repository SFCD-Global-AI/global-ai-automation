"""Safety lab: dedupe, rollback, audit chain, priority. Plans only.
Run: python examples/safety_lab.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import automation_app

print(json.dumps(automation_app.safety_lab(), ensure_ascii=False, indent=2))
