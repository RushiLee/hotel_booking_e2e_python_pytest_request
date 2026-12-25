import json
from pathlib import Path

import pytest

CASES_DIR = Path(__file__).parent / "cases"


def load_cases(filename):
    """Read test cases from data/cases and use the TC id as the test name."""
    cases = json.loads((CASES_DIR / filename).read_text(encoding="utf-8"))
    return [
        pytest.param(case, id=f"{case['id']} {case['title']}", marks=pytest.mark.tc(case["id"]))
        for case in cases
    ]
