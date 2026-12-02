# Test design

## Test case matrix

### Module 1: Engine API (Black-box)

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-ENG-001 | APP-04 | Engine API | Integration | Black-box Integration | Engine running | Apply to same posting using two students with different skills | Student A: no Java, Student B: Java | Student B receives independently calculated score | Student B inherits Student A score | Fail | test_issue12_match_score_cache_key_ignores_student_skills_obai | #12 |
| TC-ENG-002 | REL-01 | Engine API | Integration | Fault Injection | Engine stopped | Submit application through Portal | Engine unavailable | Operation rejected with clear error | Application accepted with score 0 | Fail | (Manual) | #13 |
| TC-ENG-003 | APP-04 | Engine API | Integration | Equivalence Partitioning | Engine running | Submit match request with valid data | Student skills match requirements | Score calculated correctly | Score calculated correctly | Pass | (Manual) | - |
| TC-ENG-004 | APP-04 | Engine API | Integration | Boundary Value | Engine running | Submit request with empty skill lists | Empty arrays | Validation result returned | Validation result returned | Pass | (Manual) | - |
| TC-ENG-005 | APP-09 | Engine API | Integration | Functional | Engine running | Rank candidates with unique scores | Multiple candidates | Ranked correctly | Ranked correctly | Pass | (Manual) | - |
| TC-ENG-006 | REL-02 | Engine API | Integration | Error Handling | Engine running | Submit malformed request | Missing fields | HTTP 400 | HTTP 400 | Pass | (Manual) | - |
| TC-ENG-007 | INT-03 | Engine API | Integration | Functional | Engine running | Validate interview schedule | Non-overlapping slots | Valid=true | Valid=true | Pass | (Manual) | - |
| TC-ENG-008 | OFF-05 | Engine API | Integration | Functional | Engine running | Calculate allowance | Normal values | Correct allowance | Correct allowance | Pass | (Manual) | - |
| TC-ENG-009 | PERF-02 | Engine API | Non-Functional | Performance | Engine running | Execute rank_timing.py | 200 candidates | p95 < 500ms | 2200ms | Fail | rank_timing.py | Performance Finding |
| TC-ENG-010 | POS-01 | Engine API | Integration | Boundary Value | Engine running | Eligibility with GPA above minimum | GPA=3.0 | Eligible=true | Eligible=true | Pass | (Manual) | - |

### Module 2: Offers & Applications

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-OFF-001 | OFF-03 | Offers | System | State Transition | Student has 2 active applications | Accept one offer | N/A | Remaining application withdrawn | Remaining application still active | Fail | (Manual) | #16 |
| TC-OFF-002 | OFF-02 | Offers | System | Boundary Value | Offer issued at 00:22 | View response deadline | Issued time 00:22 | Deadline = issued time + 72h | Deadline truncated to 00:00 | Fail | (Manual) | #37 |
| TC-OFF-003 | OFF-01 | Offers | System | Functional | Application at INTERVIEW stage | Issue offer | N/A | Offer created | Offer created | Pass | (Manual) | - |
| TC-OFF-004 | OFF-03 | Offers | System | State Transition | Posting has one seat left | Accept final offer | N/A | Posting FILLED and remaining applicants rejected | Posting remains OPEN | Fail | (Manual) | #16 |
| TC-OFF-005 | OFF-04 | Offers | System | Functional | Multiple offers exist | View offers | N/A | Correct offers shown | Correct offers shown | Pass | (Manual) | - |
| TC-OFF-006 | OFF-05 | Offers | System | Functional | Accepted internship | Calculate allowance | Standard case | Correct allowance | Correct allowance | Pass | (Manual) | - |
| TC-OFF-007 | OFF-06 | Offers | System | Functional | Accepted offer | View statement | N/A | Statement visible | Statement visible | Pass | (Manual) | - |
| TC-OFF-008 | OFF-07 | Offers | System | Boundary Value | Late submission | Apply penalty | lateDays=10 | Correct penalty | Correct penalty | Pass | (Manual) | - |
| TC-OFF-009 | APP-05 | Applications | System | Functional | Student logged in | Submit application | Valid details | Application submitted | Application submitted | Pass | (Manual) | - |
| TC-OFF-010 | APP-06 | Applications | System | Functional | Application submitted | View application state | N/A | Correct state shown | Correct state shown | Pass | (Manual) | - |

### Module 3: Documents, Reports & Notifications

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-DOC-001 | USR-05 | Documents | System | Access Control Testing | Recruiter A logged in | Access Recruiter B student document URL | Valid document ID | Access denied | Document downloads successfully | Fail | (Manual) | #15 |
| TC-DOC-002 | USR-05 | Documents | System | Functional | Recruiter viewing own applicants | Download CV | Own applicant | Download allowed | Download allowed | Pass | (Manual) | - |
| TC-NOT-001 | NOT-01 | Notifications | System | Functional | Application submitted | Check notifications | N/A | Notifications sent | Notifications sent | Pass | (Manual) | - |
| TC-NOT-002 | NOT-05 | Notifications | System | Fault Injection | Invalid mail server | Submit application | SMTP unavailable | Application succeeds | Application fails | Fail | (Manual) | - |
| TC-REP-001 | ADM-02 | Reports | System | Functional | Reports available | View statistics | N/A | Accurate report | Accurate report | Pass | (Manual) | - |
| TC-REP-002 | ADM-02 | Reports | System | Functional | Reports available | Export CSV | N/A | Valid CSV | Valid CSV | Pass | (Manual) | - |
| TC-REP-003 | PERF-05 | Reports | Non-Functional | Performance | Large dataset | Load report | 10,000 applications | < 2 seconds | Timeout | Fail | (Manual) | - |
| TC-REP-004 | NOT-04 | Notifications | System | Boundary Value | Offer near expiry | Scheduler executes | N/A | Reminder sent | Reminder sent | Pass | (Manual) | - |
| TC-REP-005 | NOT-02 | Notifications | System | Security | Notifications exist | Inspect content | N/A | No secrets exposed | No secrets exposed | Pass | (Manual) | - |
| TC-REP-006 | NOT-03 | Notifications | System | Access Control | Coordinator logged in | View outbox | N/A | Access granted | Access granted | Pass | (Manual) | - |

## Requirement to test traceability matrix

| Requirement | Test cases | Automated tests | Issues found | Covered? |
| --- | --- | --- | --- | --- |
| APP-04 | TC-ENG-001, TC-ENG-003, TC-ENG-004 | test_issue12_match_score_cache_key_ignores_student_skills_obai | #12 | Yes |
| APP-05 | TC-OFF-009 | (Manual) | - | Yes |
| APP-06 | TC-OFF-010 | (Manual) | - | Yes |
| APP-09 | TC-ENG-005 | (Manual) | - | Yes |
| OFF-01 | TC-OFF-003 | (Manual) | - | Yes |
| OFF-02 | TC-OFF-002 | (Manual) | #37 | Yes |
| OFF-03 | TC-OFF-001, TC-OFF-004 | (Manual) | #16 | Yes |
| OFF-04 | TC-OFF-005 | (Manual) | - | Yes |
| OFF-05 | TC-ENG-008, TC-OFF-006 | (Manual) | - | Yes |
| OFF-06 | TC-OFF-007 | (Manual) | - | Yes |
| OFF-07 | TC-OFF-008 | (Manual) | - | Yes |
| POS-01 | TC-ENG-010 | (Manual) | - | Yes |
| REL-01 | TC-ENG-002 | (Manual) | #13 | Yes |
| REL-02 | TC-ENG-006 | (Manual) | - | Yes |
| INT-03 | TC-ENG-007 | (Manual) | - | Yes |
| PERF-02 | TC-ENG-009 | rank_timing.py | Performance Finding | Yes |
| PERF-05 | TC-REP-003 | (Manual) | - | Yes |
| STU-04 | N/A | (Manual) | - | No |
| USR-05 | TC-DOC-001, TC-DOC-002 | (Manual) | #15 | Yes |
| NOT-01 | TC-NOT-001 | (Manual) | - | Yes |
| NOT-02 | TC-REP-005 | (Manual) | - | Yes |
| NOT-03 | TC-REP-006 | (Manual) | - | Yes |
| NOT-04 | TC-REP-004 | (Manual) | - | Yes |
| NOT-05 | TC-NOT-002 | (Manual) | - | Yes |
| ADM-02 | TC-REP-001, TC-REP-002 | (Manual) | - | Yes |

