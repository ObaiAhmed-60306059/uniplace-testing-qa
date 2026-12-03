# Test Cases

### Module 1: Application Processing & Matching

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-ENG-001 | APP-04 | Application Processing & Matching | Integration | Black-box Integration | Engine running | Student A applies without required skills, then Student B applies with required skills | Student A: [], Student B: [Java] | Each student receives an independently calculated score | Student B inherits Student A's score due to cache reuse | Fail | test_issue12_match_score_key_ignores_student_skills_obai | #12 |
| TC-ENG-002 | REL-01 | Application Processing & Matching | Integration | Fault Injection | Portal and Engine running | Stop Engine and submit application through Portal | Engine unavailable | Application rejected with clear error | Application accepted with score 0 | Fail | (Manual) | #13 |
| TC-ENG-003 | APP-04 | Application Processing & Matching | Integration | Equivalence Partitioning | Engine running | Submit match request with valid matching skills | Java ↔ Java | Correct score returned | Correct score returned | Pass | (Manual) | - |
| TC-ENG-004 | APP-04 | Application Processing & Matching | Integration | Boundary Value | Engine running | Submit request with empty arrays | Empty skills | Graceful validation | Graceful validation | Pass | (Manual) | - |
| TC-ENG-005 | PERF-02 | Application Processing & Matching | Non-Functional | Performance Testing | Engine running | Execute rank timing script | 200 candidates | p95 < 500 ms | ~2200 ms | Fail | rank_timing.py | - |
| TC-ENG-006 | APP-05 | Application Processing & Matching | Integration | Concurrency | System running | Double-click application submit | Student account | Exactly one application created | Two active applications created | Fail | (Manual) | #14 |
| TC-ENG-007 | APP-06 | Application Processing & Matching | Integration | State Transition | System running | Force state jump from SUBMITTED to ACCEPTED | Direct API manipulation | Invalid transition refused | Invalid transition accepted | Fail | (Manual) | #23 |
| TC-ENG-008 | APP-09 | Application Processing & Matching | Integration | Boundary Value | Engine running | POST /rank with 2 candidates tied on score | 2 candidates, seats=1 | Rank 101 (GPA 3.9) first | Rank 100 (GPA 3.0) first | Fail | (Manual) | #25 |
| TC-ENG-009 | APP-03 | Application Processing & Matching | Integration | State Transition | Application rejected | Student tries to re-apply | N/A | New application accepted | Refused with active application error | Fail | (Manual) | #36 |
| TC-ENG-010 | PERF-05 | Application Processing & Matching | Non-Functional | Performance Testing | System running | Generate 20,000 applications | 20k records | Applications page loads in < 2s | Loads in ~457 ms (Passed) | Pass | (Manual) | - |

### Module 2: Offers & Placement Management

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-OFF-001 | OFF-03 | Offers & Placement Management | System | State Transition | Student has 2 active applications | Accept offer on first application | N/A | Remaining application automatically withdrawn | Remaining application stays active | Fail | (Manual) | #16 |
| TC-OFF-002 | OFF-02 | Offers & Placement Management | System | Boundary Value | Offer issued at 00:22 | View offer deadline | Offer issued at 00:22 | Deadline = issue time + 72 hours | Deadline truncated to 00:00 | Fail | (Manual) | #37 |
| TC-OFF-003 | OFF-01 | Offers & Placement Management | System | Functional | Application SHORTLISTED | Issue offer | N/A | Offer created | Offer created | Pass | (Manual) | - |
| TC-OFF-004 | OFF-03 | Offers & Placement Management | System | State Transition | Posting has one seat left | Accept final offer | Last seat | Posting marked FILLED and remaining applications rejected | Posting remains OPEN and applications remain active | Fail | (Manual) | #16 |
| TC-OFF-005 | OFF-06 | Offers & Placement Management | System | Functional | Accepted internship | View offer statement | N/A | Statement visible | Statement visible | Pass | (Manual) | - |
| TC-OFF-006 | OFF-05 | Offers & Placement Management | System | Logic | Engine running | POST /allowance with cap exceeded | 4800/mo, 6 months | Total <= 30,000 | Total > 30,000 | Fail | (Manual) | #38 |
| TC-OFF-007 | OFF-04 | Offers & Placement Management | System | Concurrency | 1 seat left, 2 students | Both accept simultaneously | 2 students | 1 accepted, 1 refused | Both accepted | Fail | (Manual) | #16 |
| TC-OFF-008 | OFF-07 | Offers & Placement Management | System | Logic | Accepted offer, agreement recorded | View recalculated allowance | lateDays = 10 | 10% penalty applied | 10% penalty applied | Pass | (Manual) | - |
| TC-OFF-009 | OFF-02 | Offers & Placement Management | System | Boundary Value | Offer issued 71h ago | Wait for expiry | N/A | Offer expired | Offer expired | Pass | (Manual) | - |
| TC-OFF-010 | OFF-05 | Offers & Placement Management | System | Logic | Accepted offer | View allowance statement | N/A | Correct total (line by line) | Incorrect total (cap not applied) | Fail | (Manual) | #39 |

### Module 3: Reporting & Communications

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-NOT-001 | NOT-05 | Reporting & Communications | System | Fault Injection | Invalid SMTP host | Submit application | SMTP unavailable | Application succeeds despite email failure | Submission fails | Fail | (Manual) | #20 |
| TC-NOT-002 | NOT-01 | Reporting & Communications | System | Functional | Application submitted | Check notifications | N/A | Student and recruiter notified | Notifications sent | Pass | (Manual) | - |
| TC-NOT-003 | NOT-03 | Reporting & Communications | System | Access Control | Coordinator logged in | View outbox | N/A | All notifications visible | Visible | Pass | (Manual) | - |
| TC-REP-001 | ADM-02 | Reporting & Communications | System | Functional | Accepted, pending and rejected offers exist | View Average Days to Offer report | Mixed offer statuses | Average calculated from accepted offers only | Report includes other statuses and produces inaccurate value | Fail | (Manual) | #42 |
| TC-REP-002 | ADM-02 | Reporting & Communications | System | Functional | Reports available | Export CSV | N/A | CSV generated correctly | CSV generated correctly | Pass | (Manual) | - |
| TC-NOT-004 | NOT-04 | Reporting & Communications | System | Boundary Value | Offer 24h from expiry | Wait for scheduler | N/A | Reminder sent | Reminder sent | Pass | (Manual) | - |
| TC-NOT-005 | NOT-02 | Reporting & Communications | System | Security | Any notification | Check body for secrets | N/A | No passwords/API keys | No secrets found | Pass | (Manual) | - |
| TC-REP-003 | ADM-02 | Reporting & Communications | System | Functional | None | View placement rate report | N/A | Correct % per program | Correct % | Pass | (Manual) | - |
| TC-REP-004 | PERF-05 | Reporting & Communications | Non-Functional | Performance Testing | 10,000 applications | Load Applications page | N/A | < 2 seconds | Timeout / crash | Fail | (Manual) | #18 |
| TC-REP-005 | PERF-01 | Reporting & Communications | Non-Functional | Performance Testing | Logged in user | Navigate between pages | N/A | System remembers user without DB query | DB queried on every page load | Fail | (Manual) | #26 |
| TC-NOT-006 | NOT-01 | Reporting & Communications | System | Functional | Posting becomes FILLED | Check rejected applicant notifications | N/A | Notification sent | Notification sent | Pass | (Manual) | - |
| TC-REP-006 | ADM-02 | Reporting & Communications | System | Functional | Company has multiple applications | View Average Match Score report | N/A | Average calculated correctly | Calculated correctly | Pass | (Manual) | - |

## Traceability (Student 4 - Obai Ahmed)

| Requirement | Test cases | Automated tests | Issues |
| --- | --- | --- | --- |
| APP-03 | TC-ENG-009 | (Manual) | #36 |
| APP-04 | TC-ENG-001, TC-ENG-003, TC-ENG-004 | test_issue12_match_score_key_ignores_student_skills_obai | #12 |
| APP-05 | TC-ENG-006 | (Manual) | #14 |
| APP-06 | TC-ENG-007 | (Manual) | #23 |
| APP-09 | TC-ENG-008 | (Manual) | #25 |
| REL-01 | TC-ENG-002 | (Manual) | #13 |
| PERF-01 | TC-REP-005 | (Manual) | #26 |
| PERF-02 | TC-ENG-005 | rank_timing.py | - |
| PERF-05 | TC-ENG-010, TC-REP-004 | (Manual) | #18 |
| OFF-01 | TC-OFF-003 | (Manual) | - |
| OFF-02 | TC-OFF-002, TC-OFF-009 | (Manual) | #37 |
| OFF-03 | TC-OFF-001, TC-OFF-004, TC-OFF-007 | (Manual) | #16 |
| OFF-04 | TC-OFF-007 | (Manual) | #16 |
| OFF-05 | TC-OFF-006, TC-OFF-010 | (Manual) | #38, #39 |
| OFF-06 | TC-OFF-005 | (Manual) | - |
| OFF-07 | TC-OFF-008 | (Manual) | - |
| NOT-01 | TC-NOT-002, TC-NOT-006 | (Manual) | - |
| NOT-02 | TC-NOT-005 | (Manual) | - |
| NOT-03 | TC-NOT-003 | (Manual) | - |
| NOT-04 | TC-NOT-004 | (Manual) | - |
| NOT-05 | TC-NOT-001 | (Manual) | #20 |
| ADM-02 | TC-REP-001, TC-REP-002, TC-REP-003, TC-REP-006 | (Manual) | #42 |
