import requests
import pytest

ENGINE_URL = "http://127.0.0.1:8081/api/v1"


def test_health():
    """Sanity check: Engine must be running."""
    r = requests.get(f"{ENGINE_URL}/health")
    assert r.status_code == 200
    assert r.json()["status"] == "UP"


def test_issue12_match_score_cache_key_ignores_student_skills_obai():
    """
    Author: Obai Ahmed

    GitHub Issue #12
    Requirement: APP-04

    Defect:
    The match-score cache incorrectly ignores student skills and may
    reuse the score of a previous applicant applying to the same posting.

    Expected:
    Each student's score must be calculated independently based on
    their own skills.
    """
    
    payload_a = {
        "studentSkills": [],
        "requiredSkills": ["Java"],
        "niceToHaveSkills": []
    }

    payload_b = {
        "studentSkills": ["Java"],
        "requiredSkills": ["Java"],
        "niceToHaveSkills": []
    }

    # Student A receives a low score
    r1 = requests.post(f"{ENGINE_URL}/match", json=payload_a)
    assert r1.status_code == 200

    # Student B should receive a different score based on their skills
    r2 = requests.post(f"{ENGINE_URL}/match", json=payload_b)
    assert r2.status_code == 200

    # Fails if Student B inherits Student A's cached result
    assert r2.json()["score"] == 70
