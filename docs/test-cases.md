# Test design

## Test case matrix

### Module 1: Engine API (Black-box)

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-ENG-001 | APP-04 | Engine API | Integration | Boundary Value | Engine running | POST /match with empty nice-to-have | required: [Java], nice: [] | Score = 70 | Score = 100 | Fail | test_match_empty_nice_to_have | #XX |
| TC-ENG-002 | APP-04 | Engine API | Integration | Equivalence | Engine running | POST /match with lowercase skill | studentSkills: [java] | Score = 70 | Score = 0 | Fail | test_match_case_sensitive | #XX |
| TC-ENG-003 | APP-09 | Engine API | Integration | Boundary Value | Engine running | POST /rank with 2 candidates tied on score | 2 candidates, seats=1 | Rank 101 (GPA 3.9) first | Rank 100 (GPA 3.0) first | Fail | test_rank_gpa_tiebreaker | #XX |
| TC-ENG-004 | OFF-05 | Engine API | Integration | Boundary Value | Engine running | POST /allowance with cap exceeded | 4800/mo, 6 months | Total <= 30,000 | Total > 30,000 | Fail | test_allowance_monthly_cap | #XX |
| TC-ENG-005 | POS-01 | Engine API | Integration | Boundary Value | Engine running | POST /eligibility with GPA == min | GPA=2.50, min=2.50 | Eligible: true | Eligible: false | Fail | test_eligibility_gpa_boundary | #XX |
| TC-ENG-006 | INT-03 | Engine API | Integration | Boundary Value | Engine running | POST /schedule/validate with back-to-back | End=10:00, Next Start=10:00 | Valid: true | Valid: false | Fail | test_schedule_back_to_back | #XX |
| TC-ENG-007 | REL-02 | Engine API | Integration | Error Handling | Engine running | POST /eligibility with missing field | Missing gpa | HTTP 400 + field name | HTTP 500 | Fail | test_rel02_missing_fields | #XX |
| TC-ENG-008 | REL-02 | Engine API | Integration | Error Handling | Engine running | POST /rank with missing candidates | seats only | HTTP 400 + field name | HTTP 500 | Fail | (Manual test) | #XX |
| TC-ENG-009 | PERF-02 | Engine API | Non-Functional | Performance | Engine running | Run /rank with 200 candidates, 10 iterations | 200 candidates | p95 < 500ms | 2,200ms | Fail | rank_timing.py | #XX |
| TC-ENG-010 | STU-04 | Engine API | Integration | Boundary Value | Engine running | POST /eligibility with transcript at day 180 | Issue date = today - 179 days | Eligible: true | Eligible: false | Fail | (Manual test) | #XX |

### Module 2: Offers & Applications

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-OFF-001 | OFF-03 | Offers | System | State Transition | Student has 2 active apps | Accept offer on app A | N/A | App B withdrawn | App B still active | Fail | (Manual) | #XX |
| TC-OFF-002 | APP-05 | Applications | System | State Transition | None | Double-click submit button | N/A | 1 application created | 2 applications created | Fail | (Manual) | #XX |
| TC-OFF-003 | OFF-02 | Offers | System | Boundary Value | Offer issued 71h ago | Wait for expiry | N/A | Offer expired | Offer expired | Pass | (Manual) | - |
| TC-OFF-004 | OFF-01 | Offers | System | Functional | Application in INTERVIEW state | Issue offer | N/A | Offer created | Offer created | Pass | (Manual) | - |
| TC-OFF-005 | OFF-05 | Offers | System | Logic | Accepted offer | View allowance statement | N/A | Correct total (line by line) | Incorrect total (cap not applied) | Fail | (Manual) | #XX |
| TC-OFF-006 | OFF-04 | Offers | System | Concurrency | 1 seat left, 2 students | Both accept simultaneously | N/A | 1 accepted, 1 refused | Both accepted | Fail | (Manual) | #XX |
| TC-OFF-007 | OFF-07 | Offers | System | Logic | Accepted offer, agreement recorded | View recalculated allowance | lateDays = 10 | 10% penalty applied | 10% penalty applied | Pass | (Manual) | - |
| TC-OFF-008 | OFF-06 | Offers | System | Functional | Accepted offer | View statement as student | N/A | Statement visible | Statement visible | Pass | (Manual) | - |
| TC-OFF-009 | APP-06 | Applications | System | State Transition | Application in SUBMITTED | Force state to ACCEPTED via URL manipulation | N/A | Refused | Accepted | Fail | (Manual) | #XX |
| TC-OFF-010 | OFF-03 | Offers | System | State Transition | Posting has 1 seat left | Accept the last offer | N/A | Posting FILLED, remaining apps REJECTED | Posting still OPEN | Fail | (Manual) | #XX |
| TC-AUTH-01 | USR-01, USA-01 | Authentication | System | Equivalence Partitioning | System started with `--reset` | (1) Log in as `coordinator`, `recruiter.qtech`, `student.amal`; (2) log in as `student.amal` with a wrong password; (3) log in with an unknown username | Password `Uniplace!2026`; wrong password `wrong1`; unknown user `nobody1` | Each user reaches the dashboard of their own role; wrong password and unknown user get the same generic refusal and no session | As expected: all three logins succeed; both refusals redirect to `/login?error=bad` | Pass | test_tc_auth_01_seeded_users_can_log_in; test_tc_auth_01_wrong_password_and_unknown_user_get_same_refusal | - |
| TC-AUTH-02 | USR-02 | User Management | System | Boundary Value | Logged in as `coordinator`, Users page open | Create users with passwords of 9 characters, 10 characters, and 11 characters without a digit | `Abcdefgh1`, `Abcdefghi1`, `Abcdefghijk` | 9 characters refused; 10 characters with a digit accepted; no digit refused | Not run yet. Code inspection: `UserService.create` calls `checkPassword`, so a Pass is expected | Not run | (Manual) | - |
| TC-AUTH-03 | USR-02 | User Management | System | Equivalence Partitioning (no-digit partition) | Logged in as `student.amal`, change-password page open | Change the password to a 12-letter password without a digit, then to an 8-character password with a digit | `abcdefghijkl`; `abcdefg1` | Both refused (no digit; shorter than 10) | The 12-letter password without a digit is accepted ("Password changed."). `UserService.changePassword` checks only the length, while `create` refuses the same password | Fail | test_tc_auth_03_password_change_requires_a_digit | #XX |
| TC-AUTH-04 | USR-03 | Authentication | System | Boundary Value, State Transition | System started with `--reset`; target `student.omar` | (1) Enter 5 wrong passwords in a row with the exact username; (2) enter the correct password; (3) as `coordinator` read "Locked until" on the Users page | Username `student.omar`; correct password `Uniplace!2026` | Step 2 refused with the lock message; "Locked until" shows 15 minutes after the 5th failure | Account locks and the Users page shows "Locked until" 15 minutes later with an Unlock button. The 4-failure boundary and counter reset are not run yet | Pass | test_tc_auth_04_five_failures_lock_the_account | - |
| TC-AUTH-05 | USR-03 | Authentication | System | Equivalence Partitioning (username input) | System started with `--reset`; target `student.omar` | (1) Enter `STUDENT.OMAR` with a wrong password 10 times; (2) log in as `student.omar` with the correct password | Upper-case username; correct password `Uniplace!2026` | Account locks after 5 failures whatever the case typed; step 2 refused | 10 failures never lock the account. `SecurityConfig` passes the raw username to `LoginAttemptService.failed()`, which does not normalise it, while login itself does | Fail | test_tc_auth_05_lockout_cannot_be_bypassed_by_username_case | #31 |
| TC-AUTH-06 | USR-04 | Authentication | System | State Transition, Request Replay | Logged in as `student.amal`; `JSESSIONID` copied | Click Log out, then replay the old cookie against `/dashboard` | Old `JSESSIONID` value | Replay redirects to `/login` (session dead) | The old session still returns HTTP 200. The Log out button posts to `/account/logout`, which only deletes the cookie in the browser | Fail | test_tc_auth_06_logout_invalidates_the_session | #XX |
| TC-AUTH-07 | USR-05, SEC-05 | Access Control | System | Forced Browsing (record ID) | Two students with applications; application 100 belongs to another student | As `student.amal`, open `/applications/100`; as a recruiter of another company, open an application of a foreign posting | Application ID 100 | Access-denied page revealing nothing about the record | HTTP 200: `student.amal` opens another student's application. `ApplicationController.view()` never calls `AccessGuard.assertCanView` | Fail | test_tc_auth_07_student_cannot_open_another_students_application | #XX |
| TC-AUTH-08 | USR-05, SEC-05 | Access Control | System | Forced Browsing (by role) | Logged in as `student.amal`, then as `recruiter.qtech` | Open `/coordinator/users`, `/settings`, `/audit`, `/outbox`, `/tools`, `/reports`, `/reports/placement.csv` | 7 URLs x 2 roles | Access-denied page for every URL; redirect to login when not logged in | 10 of 14 combinations denied. `/coordinator/reports` and its CSV return HTTP 200 for both roles: they are missing from the Coordinator-only matcher list | Fail | test_tc_auth_08_coordinator_pages_denied_to_other_roles | #XX |
| TC-AUTH-09 | SEC-02 | Security | System | Request Replay, Configuration Inspection | Logged in as `coordinator`; `JSESSIONID` copied | POST to `/coordinator/settings` without a CSRF token; compare with a POST without a token to another form | No token | Both requests refused with HTTP 403 | Settings accepts the POST (HTTP 302). `SecurityConfig` line 25 excludes `/coordinator/settings/**` from CSRF | Fail | test_tc_auth_09_post_without_csrf_token_is_refused_on_settings | #41 |
| TC-AUTH-10 | SEC-03, USA-01 | Security | System | Negative Testing, Configuration Inspection | Logged in as `coordinator` | Create a student with an empty form; open "Technical details"; check `server.error.include-stacktrace` | Empty form | Friendly validation message; no stack trace, class names or framework details | Error page shows `MissingServletRequestParameterException`, Spring and Tomcat classes. `include-stacktrace=always` | Fail | test_tc_auth_10_error_page_has_no_stack_trace | #14 |
| TC-AUTH-11 | USR-05, USA-01 | Access Control | System | Negative Testing | Logged in as `student.amal` | POST a Coordinator-only action (for example `/coordinator/users/1/unlock`) with a valid CSRF token | Valid token | Access-denied page, HTTP 403 | Not run yet. Observed for the missing-token case: HTTP 405, because `/denied` accepts GET only | Not run | (Manual) | #XX |

### Module 3: Notifications & Reports

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-NOT-001 | NOT-05 | Notifications | System | Fault Injection | Invalid SMTP host | Submit application | N/A | Application succeeds | Application fails with error | Fail | (Manual) | #XX |
| TC-NOT-002 | NOT-01 | Notifications | System | State | None | Submit application | N/A | 2 notifications (student + recruiter) | 2 notifications | Pass | (Manual) | - |
| TC-NOT-003 | NOT-03 | Notifications | System | Access Control | Logged in as Coordinator | View Outbox | N/A | Coordinator sees all | Coordinator sees all | Pass | (Manual) | - |
| TC-NOT-004 | PERF-05 | Notifications | Non-Functional | Performance | 10,000 notifications generated | Load Outbox page | N/A | < 2 seconds | Timeout / crash | Fail | (Manual) | #XX |
| TC-NOT-005 | NOT-04 | Notifications | System | Boundary Value | Offer 24h from expiry | Wait for scheduler | N/A | Reminder sent | Reminder sent | Pass | (Manual) | - |
| TC-NOT-006 | NOT-02 | Notifications | System | Security | Any notification | Check body for secrets | N/A | No passwords/API keys | No secrets found | Pass | (Manual) | - |
| TC-REP-001 | ADM-02 | Reports | System | Functional | Mixed offers (accepted, declined, pending) | View "Average days to offer" report | N/A | Only accepted offers counted | All offers counted | Fail | (Manual) | #XX |
| TC-REP-002 | ADM-02 | Reports | System | Functional | None | Export CSV | N/A | Valid CSV with header row | Valid CSV | Pass | (Manual) | - |
| TC-REP-003 | ADM-02 | Reports | System | Functional | None | View placement rate report | N/A | Correct % per program | Correct % | Pass | (Manual) | - |
| TC-REP-004 | PERF-05 | Reports | Non-Functional | Performance | 10,000 applications | Load Applications page | N/A | < 2 seconds | Timeout / crash | Fail | (Manual) | #XX |



## Requirement to test traceability matrix

| Requirement | Test cases | Automated tests | Issues found | Covered? |
| --- | --- | --- | --- | --- |
| APP-04 | TC-ENG-001, TC-ENG-002 | test_match_empty_nice_to_have, test_match_case_sensitive | #XX | Yes |
| APP-05 | TC-OFF-002 | (Manual) | #XX | Yes |
| APP-06 | TC-OFF-009 | (Manual) | #XX | Yes |
| APP-09 | TC-ENG-003 | test_rank_gpa_tiebreaker | #XX | Yes |
| OFF-01 | TC-OFF-004 | (Manual) | - | Yes |
| OFF-02 | TC-OFF-003 | (Manual) | - | Yes |
| OFF-03 | TC-OFF-001, TC-OFF-010 | (Manual) | #XX | Yes |
| OFF-04 | TC-OFF-006 | (Manual) | #XX | Yes |
| OFF-05 | TC-ENG-004, TC-OFF-005 | test_allowance_monthly_cap | #XX | Yes |
| OFF-06 | TC-OFF-008 | (Manual) | - | Yes |
| OFF-07 | TC-OFF-007 | (Manual) | - | Yes |
| POS-01 | TC-ENG-005 | test_eligibility_gpa_boundary | #XX | Yes |
| STU-04 | TC-ENG-010 | (Manual) | #XX | Yes |
| REL-02 | TC-ENG-007, TC-ENG-008 | test_rel02_missing_fields | #XX | Yes |
| INT-03 | TC-ENG-006 | test_schedule_back_to_back | #XX | Yes |
| PERF-02 | TC-ENG-009 | rank_timing.py | #XX | Yes |
| PERF-05 | TC-NOT-004, TC-REP-004 | (Manual) | #XX | Yes |
| NOT-01 | TC-NOT-002 | (Manual) | - | Yes |
| NOT-02 | TC-NOT-006 | (Manual) | - | Yes |
| NOT-03 | TC-NOT-003 | (Manual) | - | Yes |
| NOT-04 | TC-NOT-005 | (Manual) | - | Yes |
| NOT-05 | TC-NOT-001 | (Manual) | #XX | Yes |
| ADM-02 | TC-REP-001, TC-REP-002, TC-REP-003 | (Manual) | #XX | Yes |
| USR-01 | TC-AUTH-01 | test_tc_auth_01_* | - | Yes |
| USR-02 | TC-AUTH-02, TC-AUTH-03 | test_tc_auth_03_password_change_requires_a_digit | #XX | Yes |
| USR-03 | TC-AUTH-04, TC-AUTH-05 | test_tc_auth_04_*, test_tc_auth_05_* | #31 | Yes |
| USR-04 | TC-AUTH-06 | test_tc_auth_06_logout_invalidates_the_session | #XX | Yes |
| USR-05 | TC-AUTH-07, TC-AUTH-08, TC-AUTH-11 | test_tc_auth_07_*, test_tc_auth_08_* | #XX | Yes |
| SEC-02 | TC-AUTH-09 | test_tc_auth_09_* | #41 | Yes |
| SEC-03 | TC-AUTH-10 | test_tc_auth_10_error_page_has_no_stack_trace | #14 | Yes |
| SEC-05 | TC-AUTH-07, TC-AUTH-08 | test_tc_auth_07_*, test_tc_auth_08_* | #XX | Yes |
| USA-01 | TC-AUTH-01, TC-AUTH-10, TC-AUTH-11 | test_tc_auth_01_*, test_tc_auth_10_* | #14 | Yes |