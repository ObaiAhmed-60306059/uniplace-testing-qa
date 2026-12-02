# Draft defect reports (Student 3)

Ready to paste into the **Defect Report** issue template (`.github/ISSUE_TEMPLATE/defect.yml`). Fields: requirement, description, steps, expected, actual, severity, priority, category, environment, evidence, discovered by, technique.

**Before filing any of them:**
1. Reproduce it yourself in the running Portal after `./start.sh --reset` and attach a screenshot. A report that cannot be reproduced counts as invalid (-1 in R5).
2. Check the existing issues, so you do not file a duplicate (a duplicate counts once).
3. The severity below is a proposal; the instructor confirms it.

Status of evidence: **D1 and D2 are verified on the shipped Engine jar** (pytest run). D3 to D8 were found by reading the Portal source and have a JUnit test, but have **not been reproduced in the UI yet**.

---

## D1. Interview slots are sent to the Engine without a UTC offset, so valid afternoon interviews are refused
- **Requirement:** INT-02, INT-05; Requirements section 3 ("a date-time without an offset is read as UTC")
- **Severity / Priority / Category:** Major (argue Critical: blocks scheduling for part of every working day) / P1 / integration
- **Technique:** Black-box contract testing of `/schedule/validate`, then white-box review of `EngineRequestMapper.toSlot`
- **Description:** `EngineRequestMapper.toSlot` passes a `LocalDateTime` to the Engine, so it travels as `2026-12-06T15:30:00` with no offset. The Engine reads this as UTC (18:30 Qatar time). The recruiter's local times are therefore shifted by 3 hours before the 08:00 to 18:00 rule is checked.
- **Steps:**
  1. `./start.sh --reset`, log in as `recruiter.qtech`.
  2. Open a SHORTLISTED application and schedule an interview on the next Sunday, 15:30 to 16:30, location "Room 4".
  3. Repeat with 07:00 to 08:00.
- **Expected:** 15:30-16:30 is accepted (inside 08:00-18:00); 07:00-08:00 is refused ("must start at or after 08:00").
- **Actual (to confirm in UI):** 15:30-16:30 is refused ("Interview must end by 18:00"); 07:00-08:00 is accepted.
- **Engine evidence (verified):** `cd tests/api && pytest test_interview_schedule.py -k tc_int_009 -v`. Direct call: `POST /schedule/validate` with `2026-12-06T15:30:00` returns `valid:false`; with `2026-12-06T15:30:00+03:00` returns `valid:true`.
- **Root cause / fix:** send `OffsetDateTime` with the clock's zone (as `withOffset` already does for `submittedAt` in the same class). Add a mapper test that asserts an offset.

## D2. The Engine accepts interviews that end after 18:00, and refuses a 120-minute interview
- **Requirement:** INT-02 ("an interview must end by 18:00"), INT-01 (15 to 120 minutes), `openapi.yaml` description of `/schedule/validate`
- **Severity / Priority / Category:** Major (end time) and Minor (120 minutes); consider two issues / P2 / functional
- **Technique:** Black-box boundary value analysis
- **Steps:** `POST /schedule/validate` with `+03:00` offsets on Sunday 06/12/2026, no existing slots:
  1. 17:30 to 18:30 (60 min), then 17:00 to 18:01, then 17:59 to 18:59.
  2. 09:00 to 11:00 (120 min).
- **Expected:** 1 is `valid:false` ("must end by 18:00"); 2 is `valid:true`.
- **Actual (verified):** 1 is `valid:true`; 2 is `valid:false` ("Duration must be between 15 and 120 minutes").
- **Evidence:** `pytest test_interview_schedule.py -k "ending_after or 120_minutes" -v` (4 failing tests).
- **Hint:** the end check looks at the start time (a slot starting before 18:00 passes) and the duration check uses `< 120`.

## D3. A posting stops accepting applications on its deadline day
- **Requirement:** POS-04 (deadline inclusive, accepted until 23:59 on the deadline date)
- **Severity / Priority / Category:** Major / P1 / functional
- **Technique:** White-box code review, boundary value analysis
- **Steps:** `--reset`; as `recruiter.qtech` create and publish a posting with the deadline = today; log in as `student.amal`; open the posting.
- **Expected:** the Apply form is available until 23:59 today.
- **Actual (to confirm):** the posting is shown as not open (`PostingService.acceptsApplications` uses `today.isBefore(deadline)`).
- **Evidence:** `postingAcceptsApplicationsOnItsDeadlineDayDefect`. The vendor tests check "yesterday" and "tomorrow" but never the deadline day.
- **Fix:** `!today.isAfter(deadline)`.

## D4. Recruiters can edit postings of other companies
- **Requirement:** POS-05, USR-05, SEC-05
- **Severity / Priority / Category:** Critical (broken access control) / P1 / security
- **Technique:** White-box review of controllers, negative access-control testing
- **Description:** `PostingController.update` (`POST /recruiter/postings/{id}`) never calls `guard.assertRecruiterOwns`, while `editForm`, `publish`, `close` and `candidates` do.
- **Steps (to confirm):** `--reset`; log in as `recruiter.gulfbank`; note the ID of a QTech posting (`/postings`); submit the edit form for it (browser dev tools: change the form action from your own posting's URL to the QTech posting's URL, keep the CSRF token).
- **Expected:** access-denied page; posting unchanged.
- **Actual (to confirm):** the QTech posting is changed.
- **Evidence:** `recruiterOfAnotherCompanyCannotEditAPostingDefect`.
- **Fix:** add the guard in `update` (or inside `PostingService.update(User, ...)`) so no controller can forget it.

## D5. Applications of a suspended company are not frozen
- **Requirement:** COM-02
- **Severity / Priority / Category:** Major (argue Critical: a core business rule is not enforced) / P1 / state
- **Technique:** State-transition testing, white-box review
- **Description:** `ApplicationService.assertNotFrozen` only throws when the company is `PENDING`. A `SUSPENDED` company is never frozen, so shortlisting, interviews, offers and withdrawals continue.
- **Steps (to confirm):** `--reset`; coordinator suspends QTech Solutions (Coordinator, Companies); as `recruiter.qtech` schedule an interview for a SHORTLISTED application.
- **Expected:** refused, application frozen. **Actual:** interview scheduled.
- **Evidence:** `suspendedCompanyApplicationsAreFrozenDefect`. The vendor test only checks the "on hold" notification.
- **Fix:** freeze when `status != APPROVED`.

## D6. Searching postings by company ignores the deadline order
- **Requirement:** POS-06
- **Severity / Priority / Category:** Minor / P3 / functional
- **Steps (to confirm):** as a student open `/postings?companyId=<id of QTech>` and compare the order with the deadlines. **Expected:** earliest deadline first. **Actual:** ordered by posting ID (`findVisibleForCompany` has `order by p.id`; `findVisible` has `order by p.deadline`).
- **Evidence:** `searchByCompanyIsSortedByDeadlineDefect`; the vendor sort test does not use the company filter.

## D7. A student who never asked loses their reschedule request after a recruiter cancels and re-books
- **Requirement:** INT-04 ("a Student may request one reschedule per application")
- **Severity / Priority / Category:** Minor / P3 / state
- **Steps (to confirm):** recruiter schedules an interview, cancels it, schedules a new one; `student.amal` presses "Request reschedule". **Expected:** accepted. **Actual:** "A reschedule was already requested" (`requestReschedule` treats any cancelled interview as a request).
- **Evidence:** `studentRescheduleStillAvailableAfterRecruiterCancelledDefect`.

## D8. Company names are only unique ignoring case when registering, not when editing
- **Requirement:** COM-03
- **Severity / Priority / Category:** Minor / P3 / functional
- **Steps (to confirm):** log in as a recruiter, edit own company name to the same name as another company with different capitals (for example `gulf bank`). **Expected:** refused. **Actual:** accepted (`CompanyService.update` uses `existsByNameAndIdNot`, which is case-sensitive; `register` uses `nameTaken`).
- **Evidence:** `companyNameDuplicateIgnoringCaseOnUpdateDefect`.

---

## Specification defects to consider (label `requirements`, quote both IDs)
- **INT-02** excludes "public holidays", but neither the Requirements nor `openapi.yaml` defines a holiday calendar, so the rule cannot be tested or implemented.
- **POS-04 vs POS-07:** "Students see OPEN postings" versus "recently passed deadlines remain visible"; "recently" is undefined (the code uses 7 days).
- **POS-02:** "at least 4 weeks" does not say whether days are counted inclusively (OFF-05 does).
- **INT-04:** "request one reschedule" defines no process (who proposes the new time, what happens to the interview).
- **OFF-02 vs NOT-04** (Student 4's area): a 72-hour response window versus "the 48-hour response window".

## Hand-over to teammates (outside my modules, do not file twice)
- **Student 2 (eligibility):** `EngineRequestMapper.toEligibilityRequest` sends `settings.DEFAULT_MIN_GPA` as `minGpa` instead of `posting.getMinGpa()`. A posting with its own minimum GPA (POS-01) is therefore checked against the default. Candidate Major defect (APP-04).
- **Student 1 (security):** `SecurityConfig` disables CSRF for `/coordinator/settings/**` (SEC-02).
- **Student 4:** back-to-back interview slots are already in `test_schedule_back_to_back`.
