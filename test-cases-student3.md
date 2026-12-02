# Test design: Companies, Postings and Interviews (Student 3)

Complements `docs/test-cases.md` (the matrix of the other team members). Same columns, same style.

**Status legend:** *Pass (run)* / *Fail (run)* = executed, result is real. *Suspected fail* = found by reading the code, a JUnit test is written, but it has **not yet been reproduced in the running Portal** (do that before filing the issue). *Not run* = designed, to execute manually.
All times are Qatar time (UTC+3). Dates are relative to the day of the run. Reset first with `./start.sh --reset`.

## Module A: Companies (COM)

| Test case ID | Requirement | Level | Technique | Preconditions | Steps and test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-COM-001 | COM-03 | Unit (white-box) | Equivalence | Company "Pearl Logistics" exists | Register a company named `"  PEARL LOGISTICS "` | Refused as duplicate | Refused | Expected pass (not yet run) | companyNameDuplicateIgnoringCaseAndSpacesOnRegistration | - |
| TC-COM-002 | COM-03 | Unit (white-box) | Equivalence | "Falcon Tech" exists; recruiter of another company | Recruiter renames own company to `falcon tech` | Refused as duplicate | Accepted (code: `existsByNameAndIdNot` is case-sensitive) | Suspected fail | companyNameDuplicateIgnoringCaseOnUpdateDefect | #XX |
| TC-COM-003 | COM-02 | Unit + System | State transition | SHORTLISTED application of an APPROVED company | Coordinator suspends the company; recruiter schedules an interview | Refused: applications are frozen | Interview created (code: `assertNotFrozen` checks only PENDING) | Suspected fail | suspendedCompanyApplicationsAreFrozenDefect | #XX |
| TC-COM-004 | POS-05, USR-05, SEC-05 | Integration (MockMvc) | Negative / access control | Posting of company A; recruiter of company B | B posts the edit form to `/recruiter/postings/{idOfA}` | 403, posting unchanged | Edit accepted (code: `update` has no `assertRecruiterOwns`, unlike `edit`, `publish`, `close`) | Suspected fail | recruiterOfAnotherCompanyCannotEditAPostingDefect | #XX |
| TC-COM-005 | COM-01, COM-02 | System | State transition | Seeded PENDING company "Desert Bloom Media" | Its recruiter publishes a draft posting | Refused: only approved companies publish | Not run (vendor unit test covers the service) | Not run | (vendor) pendingCompanyCannotPublish | - |
| TC-COM-006 | COM-02, POS-04 | System | State transition | APPROVED company with an OPEN posting | Suspend it; log in as a student; open `/postings` and the posting URL | Posting hidden from the list and the detail URL | Not run | Not run | - | - |
| TC-COM-007 | SEC-07 | System | Injection | Recruiter without company | Register company `<script>alert(1)</script>`; view it as coordinator, recruiter and student | Text shown escaped everywhere | Not run | Not run | - | - |

## Module B: Postings (POS)

| Test case ID | Requirement | Level | Technique | Preconditions | Steps and test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-POS-001 | POS-02 | Unit | Boundary value | Approved recruiter | Create with deadline = yesterday / today / tomorrow | Yesterday refused; today and tomorrow accepted | As expected | Expected pass (not yet run) | deadlineBoundaryYesterdayTodayTomorrow | - |
| TC-POS-002 | POS-02 | Unit | Boundary value | Same | Start = deadline, then deadline + 1 | Equal refused; +1 accepted | As expected | Expected pass (not yet run) | startDateMustBeStrictlyAfterTheDeadline | - |
| TC-POS-003 | POS-02 | Unit | Boundary value | Same | End = start+27d, +28d, +6 months, +6 months +1d | 27d and 6m+1d refused; 28d and 6m accepted | As expected. Note: "at least 4 weeks" is ambiguous (OFF-05 counts dates inclusively, so 28 days inclusive would end at start+27) | Expected pass (not yet run) | durationBoundaries | spec question |
| TC-POS-004 | POS-01 | Unit | Boundary value | Same | Seats 0/1/20/21; hours 9/10/40/41; allowance -1/0/5000/5000.01 | Only in-range accepted | As expected | Expected pass (not yet run) | numericFieldBoundaries | - |
| TC-POS-005 | POS-04 | Unit + System | Boundary value | OPEN posting with deadline = today | Open it as a student at 10:00 and press Apply | Application accepted until 23:59 | Refused (code: `today.isBefore(deadline)`); vendor tests never test the deadline day | Suspected fail | postingAcceptsApplicationsOnItsDeadlineDayDefect | #XX |
| TC-POS-006 | POS-05 | System | Rule / state | OPEN posting with 2 seats and 1 accepted offer | Recruiter edits seats from 2 to 0/1 | Seats below accepted offers refused (1 must be allowed, 0 refused) | Not run (code: `update`/`apply` have no such check) | Suspected fail | - | #XX |
| TC-POS-007 | POS-06 | Unit + System | Decision table | Two OPEN postings of one company, deadlines +5 and +20 days, created in reverse order | `/postings?companyId=X` | Earliest deadline first | Ordered by id (code: `findVisibleForCompany`) | Suspected fail | searchByCompanyIsSortedByDeadlineDefect | #XX |
| TC-POS-008 | POS-06, USA-07 | System | Combinatorial / pairwise | Seed data | Filters: skill x company x min allowance (blank, value, 0, above max); open page 2 and back | Correct results; filters kept between pages; "java" must not match "JavaScript" unless the spec says so | Not run (code: skill search uses `contains`) | Not run | - | - |
| TC-POS-009 | POS-07 | System | Boundary value | Postings whose deadline passed 6, 7 and 8 days ago | List as a student | Visible and marked closed for "recently" passed deadlines | Not run (code: 7-day window; spec does not define "recently") | Not run | - | spec question |
| TC-POS-010 | USA-02, USA-06, USA-03 | System | Usability | Recruiter logged in | Submit the posting form with an invalid deadline; then a valid one | Message names the rule; typed values kept; dd/MM/yyyy; lands on the posting page with confirmation | Not run | Not run | - | - |
| TC-POS-011 | PERF-05, PERF-01 | Non-functional | Load | 1,000 generated applications (ADM-05) | Open posting lists, candidates and applications | At most 2 s at p95 and paginated | Not run | Not run | (Student 4 owns the load tooling) | - |

## Module C: Interviews (INT)

| Test case ID | Requirement | Level | Technique | Preconditions | Steps and test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-INT-001 | INT-02 | Integration (black-box, Engine) | Boundary value | Engine running | Start 07:59 / 08:00; end 18:00; 17:00-18:01; 17:30-18:30; 17:59-18:59; start 18:00 | 07:59, any end after 18:00, start 18:00 refused; 08:00 and end 18:00 accepted | Slots ending after 18:00 are **accepted** (4 test runs) | **Fail (run)** | test_tc_int_001_* | #XX |
| TC-INT-002 | INT-02 | Integration (Engine) | Equivalence | Engine running | Thu 03/12 and 10/12, Fri 11/12, Sat 12/12, Sun 06/12 at 10:00-11:00 | Sun-Thu valid; Fri, Sat refused | As expected | Pass (run) | test_tc_int_002_working_days | - |
| TC-INT-003 | INT-01 | Integration (Engine) | Boundary value | Engine running | Durations 14, 15, 60, 120, 121 minutes | 15-120 inclusive valid | **120 minutes refused** ("between 15 and 120") | **Fail (run)** | test_tc_int_003_* | #XX |
| TC-INT-004 | INT-03 | Integration (Engine) | Equivalence | Engine running | Overlap with recruiter slot; overlap with student slot; slot inside another; disjoint slot | Overlaps refused; disjoint accepted | As expected | Pass (run) | test_tc_int_004_* | - |
| TC-INT-005 | INT-03 | Integration (Engine) | Boundary value | Engine running | Back-to-back slots (end = next start) | Accepted | Refused as overlap | Fail (run) | test_schedule_back_to_back (Student 4's file, **do not file twice**) | see Student 4 |
| TC-INT-006 | INT-01, APP-06 | System | State transition | Application in SUBMITTED, INTERVIEW and OFFERED | Try to schedule an interview from the UI and by posting the form URL directly | Refused unless SHORTLISTED | Not run (vendor unit tests cover part of it) | Not run | - | - |
| TC-INT-007 | INT-04 | Unit + System | State transition | SHORTLISTED application | Recruiter schedules, cancels, schedules again; student requests a reschedule (never requested before) | Student's one reschedule request is accepted | Refused as "already requested" (code: any cancelled interview counts) | Suspected fail | studentRescheduleStillAvailableAfterRecruiterCancelledDefect | #XX |
| TC-INT-008 | REL-01 | System (fault injection) | Fault injection | Portal running | Stop the Engine; schedule an interview | Refused with a clear message; no interview saved | Not run | Not run | - | - |
| TC-INT-009 | INT-05, Engine contract | Integration + Unit | Contract / boundary | Portal running; Engine reads a date-time without offset as UTC | Schedule 15:30-16:30 on a Sunday; then 07:00-08:00 | 15:30 valid; 07:00 refused | Engine verified: without an offset 15:30 is refused and 07:00 accepted. Portal side: code sends no offset | **Fail (Engine run)**; Portal Suspected | test_tc_int_009_*, slotSentToTheEngineCarriesAnOffsetDefect | #XX |
| TC-INT-010 | REL-02 | Integration (Engine) | Error guessing | Engine running | End before start | HTTP 400 and field name | As expected | Pass (run) | test_tc_int_010_* | - |
| TC-INT-011 | INT-02 | Specification review | Requirement analysis | - | Look for a public-holiday calendar in the Requirements and `openapi.yaml` | A defined holiday list or source | None is defined: not testable as written | Spec defect candidate | - | #XX (spec) |
| TC-INT-012 | USR-05, SEC-05 | System | Negative / access control | Applications of two companies | recruiter.gulfbank posts to schedule/cancel an application of QTech by URL | 403, nothing revealed | Not run (code: guard present in `InterviewService`) | Not run | - | - |

## Traceability (my requirements)

| Requirement | Test cases | Automated | Issues |
| --- | --- | --- | --- |
| COM-01, COM-02 | TC-COM-003, 005, 006 | suspendedCompanyApplicationsAreFrozenDefect | #XX |
| COM-03 | TC-COM-001, 002 | two JUnit tests | #XX |
| POS-01 | TC-POS-004 | numericFieldBoundaries | - |
| POS-02 | TC-POS-001, 002, 003 | three JUnit tests | spec question |
| POS-04 | TC-POS-005 | postingAcceptsApplicationsOnItsDeadlineDayDefect | #XX |
| POS-05, USR-05, SEC-05 | TC-COM-004, TC-POS-006, TC-INT-012 | recruiterOfAnotherCompanyCannotEditAPostingDefect | #XX |
| POS-06 | TC-POS-007, 008 | searchByCompanyIsSortedByDeadlineDefect | #XX |
| POS-07 | TC-POS-009 | - | spec question |
| INT-01 | TC-INT-003, 006 | test_tc_int_003_* | #XX |
| INT-02 | TC-INT-001, 002, 011 | test_tc_int_001_*, test_tc_int_002_* | #XX |
| INT-03 | TC-INT-004, 005 | test_tc_int_004_* | see Student 4 |
| INT-04 | TC-INT-007 | studentRescheduleStillAvailableAfterRecruiterCancelledDefect | #XX |
| INT-05 | TC-INT-009 | test_tc_int_009_*, slotSentToTheEngineCarriesAnOffsetDefect | #XX |
| REL-01, REL-02 | TC-INT-008, 010 | test_tc_int_010_* | - |
| PERF-01, PERF-05, USA-02/03/06/07 | TC-POS-008, 010, 011 | - | - |
