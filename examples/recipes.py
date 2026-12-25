"""Examples: 0.2 recipes for real life (plans and drafts only)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from automation_toolkit import (content_week, inbox_triage, price_watch,
                                small_business_day, study_plan)

if __name__ == "__main__":
    print(study_plan(["math", "english"], days=3))
    print(small_business_day(orders=["Ana - cake"], follow_ups=["Bob"]))
    print(content_week(["quick tip", "behind the scenes"], posts_per_week=2))
    print(inbox_triage([{"subject": "URGENT: deadline today"},
                        {"subject": "Can you help?"}]))
    print(price_watch(100.0, 79.9, target_price=85.0))
