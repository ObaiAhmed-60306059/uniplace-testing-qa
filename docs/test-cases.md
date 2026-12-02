### Module 1: Application Processing & Matching

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-ENG-001 | APP-04 | Application Processing & Matching | Integration | Black-box Integration | Engine running | Student A applies without required skills, then Student B applies with required skills | Student A: [], Student B: [Java] | Each student receives an independently calculated score | Student B inherits Student A's score due to cache reuse | Fail | test_issue12_match_score_key_ignores_student_skills_obai | #12 |
| TC-ENG-002 | REL-01 | Application Processing & Matching | Integration | Fault Injection | Portal and Engine running | Stop Engine and submit application through Portal | Engine unavailable | Application rejected with clear error | Application accepted with score 0 | Fail | (Manual) | #13 |
| TC-ENG-003 | APP-04 | Application Processing & Matching | Integration | Equivalence Partitioning | Engine running | Submit match request with valid matching skills | Java ↔ Java | Correct score returned | Correct score returned | Pass | (Manual) | - |
| TC-ENG-004 | APP-04 | Application Processing & Matching | Integration | Boundary Value | Engine running | Submit request with empty arrays | Empty skills | Graceful validation | Graceful validation | Pass | (Manual) | - |
| TC-ENG-005 | PERF-02 | Application Processing & Matching | Non-Functional | Performance Testing | Engine running | Execute rank timing script | 200 candidates | p95 < 500 ms | ~2200 ms | Fail | rank_timing.py | - |

### Module 2: Offers & Placement Management

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-OFF-001 | OFF-03 | Offers & Placement Management | System | State Transition | Student has 2 active applications | Accept offer on first application | N/A | Remaining application automatically withdrawn | Remaining application stays active | Fail | (Manual) | #16 |
| TC-OFF-002 | OFF-02 | Offers & Placement Management | System | Boundary Value | Offer issued at 00:22 | View offer deadline | Offer issued at 00:22 | Deadline = issue time + 72 hours | Deadline truncated to 00:00 | Fail | (Manual) | #37 |
| TC-OFF-003 | OFF-01 | Offers & Placement Management | System | Functional | Application SHORTLISTED | Issue offer | N/A | Offer created | Offer created | Pass | (Manual) | - |
| TC-OFF-004 | OFF-03 | Offers & Placement Management | System | State Transition | Posting has one seat left | Accept final offer | Last seat | Posting marked FILLED and remaining applications rejected | Posting remains OPEN and applications remain active | Fail | (Manual) | #16 |
| TC-OFF-005 | OFF-06 | Offers & Placement Management | System | Functional | Accepted internship | View offer statement | N/A | Statement visible | Statement visible | Pass | (Manual) | - |

### Module 3: Reporting & Communications

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-NOT-001 | NOT-05 | Reporting & Communications | System | Fault Injection | Invalid SMTP host | Submit application | SMTP unavailable | Application succeeds despite email failure | Submission fails | Fail | (Manual) | - |
| TC-NOT-002 | NOT-01 | Reporting & Communications | System | Functional | Application submitted | Check notifications | N/A | Student and recruiter notified | Notifications sent | Pass | (Manual) | - |
| TC-NOT-003 | NOT-03 | Reporting & Communications | System | Access Control | Coordinator logged in | View outbox | N/A | All notifications visible | Visible | Pass | (Manual) | - |
| TC-REP-001 | ADM-02 | Reporting & Communications | System | Functional | Accepted, pending and rejected offers exist | View Average Days to Offer report | Mixed offer statuses | Average calculated from accepted offers only | Report includes other statuses and produces inaccurate value | Fail | (Manual) | #42 |
| TC-REP-002 | ADM-02 | Reporting & Communications | System | Functional | Reports available | Export CSV | N/A | CSV generated correctly | CSV generated correctly | Pass | (Manual) | - |

## Traceability (Student 4 - Obai Ahmed)

| Requirement | Test cases | Automated tests | Issues |
| --- | --- | --- | --- |
| APP-04 | TC-ENG-001, TC-ENG-003, TC-ENG-004 | test_issue12_match_score_key_ignores_student_skills_obai | #12 |
| REL-01 | TC-ENG-002 | (Manual) | #13 |
| PERF-02 | TC-ENG-005 | rank_timing.py | - |
| OFF-01 | TC-OFF-003 | (Manual) | - |
| OFF-02 | TC-OFF-002 | (Manual) | #37 |
| OFF-03 | TC-OFF-001, TC-OFF-004 | (Manual) | #16 |
| OFF-06 | TC-OFF-005 | (Manual) | - |
| NOT-01 | TC-NOT-002 | (Manual) | - |
| NOT-03 | TC-NOT-003 | (Manual) | - |
| NOT-05 | TC-NOT-001 | (Manual) | - |
| ADM-02 | TC-REP-001, TC-REP-002 | (Manual) | #42 |
