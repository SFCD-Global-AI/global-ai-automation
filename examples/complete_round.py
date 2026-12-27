"""Print the completeness report (plan/simulate only)."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from automation_complete import completeness_report

if __name__ == "__main__":
    print(json.dumps(completeness_report(), ensure_ascii=False, indent=2, default=str))
