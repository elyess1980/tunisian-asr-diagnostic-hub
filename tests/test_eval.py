from agents.differences import find_differences
from agents.pipeline import _forced_category
from evals.run_eval import grade, load_cases


def test_golden_set_is_consistent():
    cases = load_cases()
    assert len(cases) == 24
    for case in cases:
        found = find_differences(case["reference_text"], case["hypothesis_text"])
        assert len(found) == len(case["expected"]), case["case_id"]


def test_known_city_is_a_name():
    difference = {"reference": "بنزرت", "hypothesis": "بنزرة"}
    assert _forced_category(difference, "بنزرت", "بنزرة") == "name"


def test_missed_critical_is_reported():
    result = grade([["number", "critical"]], [{"category": "other", "severity": "medium"}])
    assert result["critical_missed"] and result["status"] == "failed"
