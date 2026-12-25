"""Example: a morning briefing from tasks and notes."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from automation_toolkit import Task, daily_briefing

if __name__ == "__main__":
    print(daily_briefing(
        [Task("write report", 60, priority=1), Task("gym", 45, priority=3),
         Task("answer email", 15, priority=2)],
        notes="TODO: call Ana\nlembrar de: pagar conta",
        available_minutes=120,
    ))
