"""Kaggle / notebook: verify the installed package without test files.

In a Kaggle notebook:
    !pip install -q ai-automation-toolkit
    import automation_selftest
    automation_selftest.doctor()
    automation_selftest.self_test()
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import automation_selftest

print(json.dumps(automation_selftest.doctor(), ensure_ascii=False, indent=2))
print(json.dumps(automation_selftest.self_test(), ensure_ascii=False,
                 indent=2)[:2000])
