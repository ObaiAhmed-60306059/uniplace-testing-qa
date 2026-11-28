import requests
import pytest

ENGINE_URL = "http://127.0.0.1:8081/api/v1"

def test_health():
    """Sanity check: Engine must be running."""
    r = requests.get(f"{ENGINE_URL}/health")
    assert r.status_code == 200
    assert r.json()["status"] == "UP"

def test_match_empty_nice_to_have():
    """Proves Issue #1 (Cache/Logic). Empty nice-to-have should return 70, not 100."""
    payload = {
        "studentSkills": ["Java"],
        "requiredSkills": ["Java"],
        "niceToHaveSkills": []
    }
    r = requests.post(f"{ENGINE_URL}/match", json=payload)
    assert r.status_code == 200
    # This assertion will fail, proving the defect exists
    assert r.json()["score"] == 70

def test_match_case_sensitive():
    """Proves Issue #3 (Logic). Skill matching is case-sensitive."""
    payload = {
        "studentSkills": ["java"],
        "requiredSkills": ["Java"],
        "niceToHaveSkills": []
    }
    r = requests.post(f"{ENGINE_URL}/match", json=payload)
    assert r.status_code == 200
    # This assertion fails (returns 0 instead of 70)
    assert r.json()["score"] == 70

def test_rank_gpa_tiebreaker():
    """Proves Issue #4 (Logic). Rank ignores GPA tie-breaker."""
    payload = {
        "seats": 1,
        "candidates": [
            {"applicationId": 100, "score": 80, "gpa": 3.0, "submittedAt": "2026-01-01T09:00:00+03:00"},
            {"applicationId": 101, "score": 80, "gpa": 3.9, "submittedAt": "2026-01-02T09:00:00+03:00"}
        ]
    }
    r = requests.post(f"{ENGINE_URL}/rank", json=payload)
    assert r.status_code == 200
    # This fails because it ranks 100 first instead of 101
    assert r.json()["ranked"][0] == 101

def test_allowance_monthly_cap():
    """Proves Issue #6 (Logic). Allowance doesn't apply the cap."""
    payload = {
        "monthlyAllowance": 4800,
        "startDate": "2026-01-01",
        "endDate": "2026-06-30",
        "weeklyHours": 35,
        "lateDays": 0,
        "transportSupplement": 300,
        "monthlyCap": 5000,
        "penaltyRate": 5,
        "penaltyCap": 20
    }
    r = requests.post(f"{ENGINE_URL}/allowance", json=payload)
    assert r.status_code == 200
    # The total should be capped, but it isn't
    assert r.json()["total"] <= 30000

def test_eligibility_gpa_boundary():
    """Proves Issue #9 (Logic). GPA exactly at minimum is rejected."""
    payload = {
        "gpa": 2.50, "creditsCompleted": 100, "standing": "GOOD", "priorInternships": 0,
        "minGpa": 2.50, "minCredits": 80,
        "documents": [
            {"type": "CV", "sizeBytes": 100000, "mimeType": "application/pdf", "issueDate": "2026-01-01"},
            {"type": "TRANSCRIPT", "sizeBytes": 200000, "mimeType": "application/pdf", "issueDate": "2026-01-01"}
        ],
        "asOf": "2026-01-15"
    }
    r = requests.post(f"{ENGINE_URL}/eligibility", json=payload)
    assert r.status_code == 200
    # This fails because it returns eligible: false
    assert r.json()["eligible"] == True

def test_schedule_back_to_back():
    """Proves Issue #13 (Logic). Back-to-back interviews are treated as overlaps."""
    payload = {
        "candidate": {"start": "2026-11-16T10:00:00+03:00", "end": "2026-11-16T11:00:00+03:00"},
        "recruiterSlots": [{"start": "2026-11-16T09:00:00+03:00", "end": "2026-11-16T10:00:00+03:00"}],
        "studentSlots": []
    }
    r = requests.post(f"{ENGINE_URL}/schedule/validate", json=payload)
    assert r.status_code == 200
    # This fails (it treats it as an overlap)
    assert r.json()["valid"] == True

def test_rel02_missing_fields():
    """Proves Issue #14 (REL-02). Missing fields return 500 instead of 400."""
    payload = {"creditsCompleted": 100, "standing": "GOOD"}
    r = requests.post(f"{ENGINE_URL}/eligibility", json=payload)
    # This fails (returns 500)
    assert r.status_code == 400
    assert "field" in r.json()