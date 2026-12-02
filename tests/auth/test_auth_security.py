"""
Black-box security tests for UniPlace: Authentication, User Management and Access Control (Student 1).

Run (Portal must be running on port 8080, started with --reset):
    pip install pytest requests
    pytest tests/auth/test_auth_security.py -v

Each test states the requirement it checks. A FAILING test is a candidate defect:
reproduce it by hand (steps in docs/test-cases-student-1.md), then file or update the GitHub issue.
The tests change data (password change is restored, test users are created): run `--reset` afterwards.
Environment: BASE_URL (default http://127.0.0.1:8080), SEED_PASSWORD (default Uniplace!2026).
"""
import os
import re
import uuid

import pytest
import requests

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:8080").rstrip("/")
PASSWORD = os.environ.get("SEED_PASSWORD", "Uniplace!2026")
CSRF_RE = re.compile(r'name="_csrf"\s+value="([^"]+)"')


#helpers
def csrf_from(html):
    m = CSRF_RE.search(html)
    assert m, "no CSRF token found in the page (page layout changed?)"
    return m.group(1)


def attempt_login(username, password, session=None):
    """One login attempt. Returns (session, redirect_location)."""
    s = session or requests.Session()
    token = csrf_from(s.get(f"{BASE}/login").text)
    r = s.post(f"{BASE}/login", data={"username": username, "password": password, "_csrf": token},
               allow_redirects=False)
    return s, r.headers.get("Location", "")


def logged_in(location):
    return location.endswith("/dashboard")


def login(username, password=PASSWORD):
    s, loc = attempt_login(username, password)
    assert logged_in(loc), f"login as {username} failed, redirected to {loc!r}"
    return s


def token_of(session):
    """CSRF token of an authenticated session (the logout form is on every page)."""
    return csrf_from(session.get(f"{BASE}/dashboard").text)


def application_ids(session, path):
    html = session.get(f"{BASE}{path}").text
    return set(re.findall(r'/applications/(\d+)', html))


#USR-01
@pytest.mark.parametrize("user", ["coordinator", "recruiter.qtech", "student.amal"])
def test_tc_auth_01_seeded_users_can_log_in(user):
    """TC-AUTH-01 / USR-01."""
    login(user)


def test_tc_auth_01_wrong_password_and_unknown_user_get_same_refusal():
    """TC-AUTH-01 / USR-01, USA-01: no hint about which part was wrong."""
    _, loc_wrong = attempt_login("student.amal", "wrong-password-1")
    _, loc_unknown = attempt_login("nobody-" + uuid.uuid4().hex[:6], "wrong-password-1")
    assert not logged_in(loc_wrong) and not logged_in(loc_unknown)
    assert loc_wrong == loc_unknown


#USR-02
def test_tc_auth_03_password_change_requires_a_digit():
    """TC-AUTH-03 / USR-02: the rule applies when any user changes their password."""
    s = login("student.amal")
    weak = "abcdefghijkl"  # 12 letters, no digit
    try:
        r = s.post(f"{BASE}/account/password", data={"current": PASSWORD, "next": weak, "confirm": weak,
                                                     "_csrf": token_of(s)})
        changed = "Password changed" in r.text
        assert not changed, "a password without a digit was accepted (USR-02)"
    finally:
        # restore the seeded password if the change went through
        s2, loc = attempt_login("student.amal", weak)
        if logged_in(loc):
            s2.post(f"{BASE}/account/password", data={"current": weak, "next": PASSWORD, "confirm": PASSWORD,
                                                      "_csrf": token_of(s2)})


#USR-03
def create_test_user(coord):
    name = "qa." + uuid.uuid4().hex[:8]
    pw = "QaTest-12345"
    r = coord.post(f"{BASE}/coordinator/users", data={
        "username": name, "password": pw, "role": "RECRUITER", "displayName": "QA " + name,
        "email": name + "@example.org", "_csrf": token_of(coord)}, allow_redirects=False)
    assert r.status_code in (302, 303), "could not create the test user"
    return name, pw


def test_tc_auth_04_five_failures_lock_the_account():
    """TC-AUTH-04 / USR-03 (exact username): control case, should pass."""
    coord = login("coordinator")
    name, pw = create_test_user(coord)
    for i in range(5):
        attempt_login(name, f"bad-{i}")
    _, loc = attempt_login(name, pw)
    assert not logged_in(loc), "correct password accepted after 5 failed logins (USR-03)"


def test_tc_auth_05_lockout_cannot_be_bypassed_by_username_case():
    """TC-AUTH-05 / USR-03 (issue #31)."""
    coord = login("coordinator")
    name, pw = create_test_user(coord)
    for i in range(10):
        attempt_login(name.upper(), f"bad-{i}")
    _, loc = attempt_login(name, pw)
    assert not logged_in(loc), "10 failures typed in upper case never locked the account (USR-03)"


#USR-04
def test_tc_auth_06_logout_invalidates_the_session():
    """TC-AUTH-06 / USR-04."""
    s = login("student.amal")
    old_sid = s.cookies.get("JSESSIONID")
    assert old_sid
    s.post(f"{BASE}/account/logout", data={"_csrf": token_of(s)}, allow_redirects=False)  # what the Log out button does
    replay = requests.Session()
    replay.cookies.set("JSESSIONID", old_sid)
    r = replay.get(f"{BASE}/dashboard", allow_redirects=False)
    assert r.status_code in (301, 302, 303) and "/login" in r.headers.get("Location", ""), \
        f"old session still valid after Log out (HTTP {r.status_code}) (USR-04)"


#USR-05 / SEC-05
def test_tc_auth_07_student_cannot_open_another_students_application():
    """TC-AUTH-07 / USR-05, SEC-05."""
    amal = login("student.amal")
    own = application_ids(amal, "/applications")
    all_ids = application_ids(login("coordinator"), "/coordinator/applications")
    others = sorted(all_ids - own)
    assert others, "could not find an application of another student (check the page links)"
    r = amal.get(f"{BASE}/applications/{others[0]}", allow_redirects=False)
    assert r.status_code == 403, \
        f"student.amal opened application {others[0]} of another student (HTTP {r.status_code}) (USR-05)"


COORDINATOR_ONLY = ["/coordinator/users", "/coordinator/settings", "/coordinator/audit", "/coordinator/outbox",
                    "/coordinator/tools", "/coordinator/reports", "/coordinator/reports/placement.csv"]


@pytest.mark.parametrize("user", ["student.amal", "recruiter.qtech"])
@pytest.mark.parametrize("path", COORDINATOR_ONLY)
def test_tc_auth_08_coordinator_pages_denied_to_other_roles(user, path):
    """TC-AUTH-08 / USR-05, SEC-05."""
    s = login(user)
    r = s.get(f"{BASE}{path}", allow_redirects=False)
    assert r.status_code == 403, f"{user} got HTTP {r.status_code} for {path} (expected 403)"


#SEC-02
def test_tc_auth_09_post_without_csrf_token_is_refused_on_settings():
    """TC-AUTH-09 / SEC-02 (issue #41)."""
    s = login("coordinator")
    r = s.post(f"{BASE}/coordinator/settings", data={}, allow_redirects=False)
    assert r.status_code == 403, f"Settings accepted a POST without a CSRF token (HTTP {r.status_code}) (SEC-02)"


def test_tc_auth_09_control_post_without_csrf_token_is_refused_elsewhere():
    """Control for TC-AUTH-09: a protected form must answer 403 (validates the harness)."""
    s = login("coordinator")
    r = s.post(f"{BASE}/coordinator/users/1/unlock", data={}, allow_redirects=False)
    assert r.status_code == 403


#SEC-03
def test_tc_auth_10_error_page_has_no_stack_trace():
    """TC-AUTH-10 / SEC-03 (issue #14): the empty create-student form."""
    s = login("coordinator")
    r = s.post(f"{BASE}/coordinator/students", data={"_csrf": token_of(s)})
    leaked = [w for w in ("MissingServletRequestParameterException", "org.springframework", "at java.base",
                          "Technical details") if w in r.text]
    assert not leaked, f"error page exposes internals: {leaked} (SEC-03)"