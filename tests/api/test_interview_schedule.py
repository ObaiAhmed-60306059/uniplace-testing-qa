"""Black-box tests of POST /schedule/validate (INT-01, INT-02, INT-03, INT-05).

Written by Student 3 (Postings & Interviews). Each test name carries its test-case ID
from docs/test-cases-student3.md. All times are Qatar time (+03:00), so the tests do
not depend on the machine's time zone. 06/12/2026 is a Sunday.

Run (Engine must be running on port 8081):
    cd tests/api
    pytest test_interview_schedule.py -v

Tests marked DEFECT assert the behaviour the Requirements demand; they FAIL on the
shipped Engine and are the evidence for the matching issue.
(Back-to-back slots, INT-03, is already covered by test_schedule_back_to_back
in test_engine_api.py, so it is not repeated here.)
"""
import datetime as dt

import pytest
import requests

ENGINE_URL = "http://127.0.0.1:8081/api/v1"
SUNDAY = dt.date(2026, 12, 6)


def at(h, m=0, day=SUNDAY):
    return dt.datetime.combine(day, dt.time(h, m))


def iso(t, offset="+03:00"):
    return t.strftime("%Y-%m-%dT%H:%M:%S") + offset


def validate(start, end, recruiter=(), student=(), offset="+03:00"):
    body = {
        "candidate": {"start": iso(start, offset), "end": iso(end, offset)},
        "recruiterSlots": [{"start": iso(a, offset), "end": iso(b, offset)} for a, b in recruiter],
        "studentSlots": [{"start": iso(a, offset), "end": iso(b, offset)} for a, b in student],
    }
    r = requests.post(f"{ENGINE_URL}/schedule/validate", json=body)
    assert r.status_code == 200, r.text
    return r.json()


def minutes(n):
    return dt.timedelta(minutes=n)


# ---- INT-01: duration 15 to 120 minutes (boundary value analysis) -------------------

@pytest.mark.parametrize("length, ok", [(14, False), (15, True), (60, True), (121, False)])
def test_tc_int_003_duration_boundaries(length, ok):
    assert validate(at(9), at(9) + minutes(length))["valid"] is ok


def test_tc_int_003_duration_120_minutes_is_accepted():
    """DEFECT: INT-01 allows 15 to 120 minutes, so exactly 120 must be valid."""
    result = validate(at(9), at(9) + minutes(120))
    assert result["valid"] is True, result["conflicts"]


# ---- INT-02: Sunday to Thursday, 08:00 to 18:00 -------------------------------------

@pytest.mark.parametrize("day, ok", [(6, True), (10, True), (11, False), (12, False)])
def test_tc_int_002_working_days(day, ok):
    """06/12 Sun, 10/12 Thu are valid; 11/12 Fri and 12/12 Sat are not."""
    d = dt.date(2026, 12, day)
    assert validate(at(10, day=d), at(11, day=d))["valid"] is ok


@pytest.mark.parametrize("h, m, ok", [(7, 59, False), (8, 0, True)])
def test_tc_int_001_start_boundary(h, m, ok):
    assert validate(at(h, m), at(h, m) + minutes(60))["valid"] is ok


def test_tc_int_001_end_exactly_18_00_is_accepted():
    assert validate(at(17), at(18))["valid"] is True


@pytest.mark.parametrize("start, end", [(at(17), at(18, 1)), (at(17, 30), at(18, 30)), (at(17, 59), at(18, 59))])
def test_tc_int_001_interview_ending_after_18_00_is_refused(start, end):
    """DEFECT: INT-02 'an interview must end by 18:00'. The Engine accepts these slots."""
    result = validate(start, end)
    assert result["valid"] is False, f"{start:%H:%M}-{end:%H:%M} was accepted"


def test_tc_int_001_start_at_18_00_is_refused():
    assert validate(at(18), at(18, 30))["valid"] is False


# ---- INT-03: overlaps (recruiter and student) ---------------------------------------

def test_tc_int_004_overlap_with_recruiter_is_refused():
    result = validate(at(10, 30), at(11, 30), recruiter=[(at(10), at(11))])
    assert result["valid"] is False and result["conflicts"]


def test_tc_int_004_overlap_with_student_is_refused():
    result = validate(at(9), at(10), student=[(at(9, 30), at(10, 30))])
    assert result["valid"] is False and result["conflicts"]


def test_tc_int_004_slot_inside_an_existing_slot_is_refused():
    assert validate(at(10, 15), at(10, 45), recruiter=[(at(10), at(11))])["valid"] is False


def test_tc_int_004_non_overlapping_slot_is_accepted():
    assert validate(at(12), at(13), recruiter=[(at(10), at(11))], student=[(at(9), at(10))])["valid"] is True


# ---- INT-05 / API contract: date-times without an offset are read as UTC ------------

def test_tc_int_009_datetime_without_offset_is_read_as_utc():
    """Documents the contract rule the Portal must respect (Requirements section 3).

    15:30-16:30 is a valid Qatar slot. Sent WITHOUT an offset, the Engine reads it as UTC
    (= 18:30-19:30 in Qatar) and refuses it, so the Portal must always send '+03:00'.
    The Portal's EngineRequestMapper.toSlot sends no offset: see
    PostingInterviewDefectEvidenceTest.slotSentToTheEngineCarriesAnOffset and the draft issue.
    """
    with_offset = validate(at(15, 30), at(16, 30), offset="+03:00")
    without_offset = validate(at(15, 30), at(16, 30), offset="")
    assert with_offset["valid"] is True
    assert without_offset["valid"] is False


def test_tc_int_009_early_morning_slot_without_offset_is_wrongly_accepted():
    """Same contract rule, other direction: 07:00-08:00 Qatar is invalid (before 08:00)."""
    assert validate(at(7), at(8), offset="+03:00")["valid"] is False
    assert validate(at(7), at(8), offset="")["valid"] is True  # read as 10:00-11:00 Qatar


# ---- REL-02: invalid input -----------------------------------------------------------

def test_tc_int_010_end_before_start_returns_400_with_field():
    r = requests.post(f"{ENGINE_URL}/schedule/validate", json={
        "candidate": {"start": iso(at(11)), "end": iso(at(10))},
        "recruiterSlots": [], "studentSlots": []})
    assert r.status_code == 400
    assert r.json().get("field")
