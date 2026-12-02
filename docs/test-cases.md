# Test Cases - Student 1 ([Your name])
**Scope:** Authentication, User Management and Security (`USR-01..05`, `SEC-02`, `SEC-03`)


### TC-AUTH-01: Login with Valid and Invalid Credentials
* **Requirement:** USR-01, USA-01
* **Technique:** Black-box (Equivalence Partitioning)
* **Preconditions:** System started with `--reset`; seeded password `Uniplace!2026`.
* **Steps:**
  1. Log in as `coordinator`, then `recruiter.qtech`, then `student.amal` (log out between logins).
  2. On the login page enter `student.amal` with the wrong password `wrong1`.
  3. Enter an unknown username `nobody1` with any password.
* **Expected Result:** Step 1: each user reaches the dashboard with the menu of their own role. Steps 2 and 3: login is refused with the same generic message, with no hint about which part was wrong, and no session is created.
* **Actual Result:** TO EXECUTE. Prediction from `SecurityConfig` failure handler: wrong password and unknown user both redirect to `/login?error=bad`.

---

### TC-AUTH-02: Password Rule When a Coordinator Creates a User
* **Requirement:** USR-02
* **Technique:** Black-box (Boundary Value Analysis)
* **Preconditions:** Logged in as `coordinator`; Users page open.
* **Steps:**
  1. Create a Recruiter user with password `Abcdefgh1` (9 characters, has a digit).
  2. Create a user with password `Abcdefghi1` (10 characters, has a digit).
  3. Create a user with password `Abcdefghijk` (11 characters, no digit).
* **Expected Result:** Step 1 is refused with the rule message (at least 10 characters including a digit). Step 2 is accepted. Step 3 is refused (no digit).
* **Actual Result:** TO EXECUTE. Prediction: Pass (`UserService.create` calls `checkPassword`, which checks length and digit).

---

### TC-AUTH-03: Password Rule When a User Changes Their Password
* **Requirement:** USR-02
* **Technique:** Black-box (Equivalence Partitioning, no-digit partition) and White-box code inspection
* **Preconditions:** Logged in as `student.amal`; the change-password page is open (click the username at the top right).
* **Steps:**
  1. Enter current password `Uniplace!2026`, new and repeat `abcdefghijkl` (12 letters, no digit). Submit.
  2. Repeat with `abcdefg1` (8 characters with a digit).
  3. Inspect `UserService.changePassword` (lines 71-80) and compare it with `checkPassword`.
* **Expected Result:** Step 1 is refused because there is no digit (USR-02: the rule applies "when any user changes their password"). Step 2 is refused because it is shorter than 10.
* **Actual Result:** Fail (GitHub Issue #__ to be filed): only the length is checked, so a password without a digit is accepted ("Password changed."). The same password is refused on the Coordinator's create-user form (TC-AUTH-02).

---

### TC-AUTH-04: Account Locks After 5 Consecutive Failed Logins
* **Requirement:** USR-03
* **Technique:** Black-box (Boundary Value Analysis) and State Transition Testing
* **Preconditions:** `--reset`; target account `student.omar`.
* **Steps:**
  1. Enter 4 wrong passwords for `student.omar`, then the correct one: login succeeds and the failure counter resets.
  2. Log out. Enter 5 wrong passwords in a row (exact username `student.omar`).
  3. Enter the correct password `Uniplace!2026`.
  4. As `coordinator`, open Users and read "Locked until" for `student.omar`.
* **Expected Result:** Step 3 is refused with the lock message ("locked for 15 minutes after 5 failed attempts"). Step 4 shows a time 15 minutes after the 5th failure.
* **Actual Result:** Partly observed, Pass: after repeated failures the login page showed the lock message and the Users page showed "Locked until 28/11/2026 22:26" (15 minutes later) with an Unlock button. Steps 1 and 2 (the exact 4 / 5 boundary and the counter reset) are TO EXECUTE; the code locks on the 5th failure (`LoginAttemptService`).

---

### TC-AUTH-05: Lockout Cannot Be Bypassed by Changing the Username Case
* **Requirement:** USR-03
* **Technique:** Black-box (Equivalence Partitioning on the username input) and White-box code inspection
* **Preconditions:** `--reset`; target account `student.omar`.
* **Steps:**
  1. On the login page enter `STUDENT.OMAR` with a wrong password, 10 times.
  2. As `coordinator`, open Users and check "Locked until" for `student.omar`.
  3. Log in as `student.omar` (lower case) with the correct password.
* **Expected Result:** The account is locked after 5 failures whatever the case typed; step 3 is refused.
* **Actual Result:** Fail (GitHub Issue #31): failures typed with a different case are not counted, so the account never locks. Cause found in code: `SecurityConfig` passes the raw username to `LoginAttemptService.failed()`, which does not normalise it, while the login itself does.

---

### TC-AUTH-06: Logging Out Invalidates the Session Immediately
* **Requirement:** USR-04
* **Technique:** State Transition Testing and Request Replay (black-box)
* **Preconditions:** `--reset`; logged in as `student.amal`.
* **Steps:**
  1. In the browser DevTools copy the value of the `JSESSIONID` cookie.
  2. Click **Log out**.
  3. Replay the old cookie: `curl.exe -i http://127.0.0.1:8080/dashboard -H "Cookie: JSESSIONID=<value>"`
* **Expected Result:** Step 3 returns a redirect to `/login` (the session is dead).
* **Actual Result:** TO EXECUTE. Prediction: Fail. The Log out button posts to `/account/logout` (`AccountController`), which only deletes the cookie in the browser and does not invalidate the server session. Issue #__ to be filed.

---

### TC-AUTH-07: A Student Cannot Open Another Student's Application
* **Requirement:** USR-05, SEC-05
* **Technique:** Black-box (forced browsing, changing the record ID) and White-box code inspection
* **Preconditions:** `--reset`. As `coordinator`, note the ID of one application of `student.amal` (for example `/applications/57`).
* **Steps:**
  1. Log in as `student.omar`.
  2. Open `http://127.0.0.1:8080/applications/57` (the ID from the preconditions).
  3. Log in as `recruiter.gulfbank` and open the ID of an application to a QTech Solutions posting.
* **Expected Result:** The access-denied page in both cases, revealing nothing about the record.
* **Actual Result:** TO EXECUTE. Prediction: Fail. `ApplicationController.view()` loads and shows the application without calling `guard.assertCanView`. Issue #__ to be filed.

---

### TC-AUTH-08: Coordinator-Only Pages Are Denied to Students and Recruiters
* **Requirement:** USR-05, SEC-05
* **Technique:** Black-box (forced browsing by role)
* **Preconditions:** `--reset`; logged in as `student.amal`, then repeat as `recruiter.qtech`.
* **Steps:**
  1. Open each URL directly: `/coordinator/users`, `/coordinator/settings`, `/coordinator/audit`, `/coordinator/outbox`, `/coordinator/tools`, `/coordinator/reports`, `/coordinator/reports/placement.csv`.
  2. Repeat with no login at all.
* **Expected Result:** Every URL shows the access-denied page for a Student and a Recruiter, and redirects to the login page when not logged in.
* **Actual Result:** TO EXECUTE. Prediction: Fail for the last two URLs only. `SecurityConfig` does not list `/coordinator/reports/**` among the Coordinator-only matchers. Issue #__ to be filed.

---

### TC-AUTH-09: CSRF Protection on Forms That Change Data
* **Requirement:** SEC-02
* **Technique:** White-box configuration inspection and Request Replay (black-box)
* **Preconditions:** `--reset`; logged in as `coordinator` (copy the `JSESSIONID` cookie).
* **Steps:**
  1. Read `SecurityConfig.filterChain` and look at the `csrf(...)` configuration.
  2. POST to Settings without a CSRF token: `curl.exe -i -X POST http://127.0.0.1:8080/coordinator/settings -H "Cookie: JSESSIONID=<value>" -d "<any settings field>=1"`.
  3. For comparison POST without a token to `/coordinator/users/1/unlock`.
* **Expected Result:** Both requests are refused with HTTP 403.
* **Actual Result:** Fail (GitHub Issue #21): `SecurityConfig` line 25 calls `csrf.ignoringRequestMatchers("/coordinator/settings/**")`, so Settings has no CSRF protection. The replay result in steps 2 and 3 is TO CONFIRM.

---

### TC-AUTH-10: Error Pages Do Not Reveal Internal Details
* **Requirement:** SEC-03, USA-01
* **Technique:** Black-box (Negative Testing) and White-box configuration inspection
* **Preconditions:** `--reset`; logged in as `coordinator`.
* **Steps:**
  1. Open Students, create a new student and submit the empty form.
  2. On the error page click **Technical details**.
  3. Inspect `application.properties` (`server.error.include-stacktrace`).
* **Expected Result:** A friendly validation message naming the missing field; no stack trace, class names or framework details.
* **Actual Result:** Fail (GitHub Issue #14): the page shows "Something went wrong (status 400): Required parameter 'gpa' is not present" and "Technical details" contains the full Java stack trace (`MissingServletRequestParameterException`, Spring and Tomcat classes). Cause: `server.error.include-stacktrace=always`.

---

## Requirement traceability

| Requirement | Test cases | Issues found |
| --- | --- | --- |
| USR-01 | TC-AUTH-01 | none expected |
| USR-02 | TC-AUTH-02, TC-AUTH-03 | #__ (password change) |
| USR-03 | TC-AUTH-04, TC-AUTH-05 | #31 |
| USR-04 | TC-AUTH-06 | #__ (logout) |
| USR-05 | TC-AUTH-07, TC-AUTH-08 | #__ (application view), #__ (reports) |
| SEC-02 | TC-AUTH-09 | #21 |
| SEC-03 | TC-AUTH-10 | #14 |
| SEC-05 | TC-AUTH-07, TC-AUTH-08 | same as USR-05 |




# Test Cases - Student 2 (Moeez Moazzam)
**Scope:** Student Profile, Document Uploads, Applications, and AI Assistant (`STU-01..04`, `APP-01..10`, `AI-01..11`)

---

### TC-01: View and Update Student Profile
* **Requirement:** STU-01, STU-02
* **Technique:** Black-box (Equivalence Partitioning)
* **Preconditions:** System started with `--reset`; logged in as `student.amal` (`Uniplace!2026`).
* **Steps:**
  1. Navigate to the Student Profile page.
  2. Update editable profile fields (e.g., phone number or bio) with valid values and save.
* **Expected Result:** Profile updates are saved and displayed after page reload.
* **Actual Result:** Pass — changes persist properly.

---

### TC-02: Upload Valid PDF Document
* **Requirement:** STU-03
* **Technique:** Black-box (Equivalence Partitioning)
* **Preconditions:** Logged in as `student.amal`.
* **Steps:**
  1. Open the Documents section on the student profile.
  2. Select a valid `.pdf` file under the maximum size limit and upload it as a CV/Transcript.
* **Expected Result:** Document uploads successfully and appears in the student's document list.
* **Actual Result:** Pass — PDF appears in the document list with download/delete options.

---

### TC-03: Reject Invalid File Type or Oversized Upload
* **Requirement:** STU-03
* **Technique:** Black-box (Boundary Value Analysis)
* **Preconditions:** Logged in as `student.amal`.
* **Steps:**
  1. Attempt to upload a non-PDF file (e.g., `.exe` or `.txt`) or a file exceeding the size limit.
* **Expected Result:** Upload is rejected with a clear validation error message.
* **Actual Result:** Pass — invalid file is blocked with an error banner.

---

### TC-04: Eligibility Cache Refresh After Document Upload
* **Requirement:** STU-04, APP-04
* **Technique:** White-box & Integration Testing
* **Preconditions:** Student initially lacks a required document for an `OPEN` posting, then uploads it.
* **Steps:**
  1. View an `OPEN` posting requiring a CV before uploading a CV (confirm ineligible status).
  2. Upload the required CV document.
  3. Return immediately to the same posting and check eligibility.
* **Expected Result:** Posting eligibility updates immediately to reflect the newly uploaded document.
* **Actual Result:** Fail (Defect found) — cached eligibility is not invalidated on document upload.

---

### TC-05: Submit Application to Eligible Open Posting
* **Requirement:** APP-01, APP-02
* **Technique:** Black-box (Happy Path)
* **Preconditions:** Logged in as `student.amal`; eligible `OPEN` posting exists with no active application.
* **Steps:**
  1. Open an eligible `OPEN` posting.
  2. Enter a valid motivation letter and click Submit.
* **Expected Result:** Application is created in `SUBMITTED` state and appears under My Applications.
* **Actual Result:** Pass — application created with status `SUBMITTED`.

---

### TC-06: Block Duplicate Active Application
* **Requirement:** APP-03
* **Technique:** Black-box (Negative Testing)
* **Preconditions:** `student.amal` already has an active (`SUBMITTED`) application for a posting.
* **Steps:**
  1. Navigate back to the same `OPEN` posting and attempt to submit a second application.
* **Expected Result:** Duplicate submission is blocked with an active-application error message.
* **Actual Result:** Pass — duplicate submission prevented.

---

### TC-07: Re-Apply After Rejected Application
* **Requirement:** APP-03
* **Technique:** White-box & State Transition Testing
* **Preconditions:** `student.amal` submitted to an `OPEN` posting and the recruiter moved the application to `REJECTED`.
* **Steps:**
  1. Log in as `student.amal`.
  2. Open the same `OPEN` posting and submit a new application.
* **Expected Result:** Re-application is allowed because the previous application is `REJECTED` and the posting is still `OPEN`.
* **Actual Result:** Fail (GitHub Issue #1) — blocked with "You already have an active application for this posting."

---

### TC-08: Withdraw Submitted Application
* **Requirement:** APP-06, APP-07
* **Technique:** State Transition Testing
* **Preconditions:** `student.amal` has an application in `SUBMITTED` state.
* **Steps:**
  1. Open My Applications and click Withdraw on the `SUBMITTED` application.
* **Expected Result:** Application state transitions to `WITHDRAWN`.
* **Actual Result:** Pass — state updates to `WITHDRAWN`.

---

### TC-09: Block Withdrawal of Accepted Application
* **Requirement:** APP-08, APP-06
* **Technique:** White-box State-Machine Inspection
* **Preconditions:** Recruiter issued an offer and `student.amal` accepted it (`ACCEPTED` state).
* **Steps:**
  1. Attempt to withdraw the `ACCEPTED` application via the UI or `POST /applications/{id}/withdraw`.
* **Expected Result:** Withdrawal is blocked because `ACCEPTED` is a terminal state.
* **Actual Result:** Fail (GitHub Issue #2) — state changes directly to `WITHDRAWN`.

---

### TC-10: AI Motivation Letter Feedback Generation
* **Requirement:** AI-01, AI-02
* **Technique:** Black-box Functional Testing
* **Preconditions:** Coordinator configured AI provider settings; logged in as `student.amal`.
* **Steps:**
  1. Open an `OPEN` posting application form, enter a motivation letter, and click Get AI Feedback.
* **Expected Result:** AI assistant returns a score, strengths, gaps, suggestions, and summary.
* **Actual Result:** Pass — structured AI feedback is displayed on screen.

---

### TC-11: Exclude Student PII from AI Prompts
* **Requirement:** AI-03
* **Technique:** White-box Code Inspection
* **Preconditions:** Student profile has full name, student number, and GPA populated.
* **Steps:**
  1. Trigger AI feedback generation and inspect the prompt built by `PromptBuilder.postingAndLetter()`.
* **Expected Result:** Prompt includes only posting title, skills, and motivation letter text—no student PII.
* **Actual Result:** Fail (GitHub Issue #3) — prompt includes student full name, student number, and GPA.

---

### TC-12: AI Feedback Cache Invalidation on Letter Edit
* **Requirement:** AI-08
* **Technique:** White-box Unit Testing (`FeedbackCacheTest`)
* **Preconditions:** AI feedback was generated and cached for a motivation letter draft.
* **Steps:**
  1. Request AI feedback for draft A (`FeedbackCache.put`).
  2. Modify the motivation letter text to draft B and request feedback (`FeedbackCache.get`).
* **Expected Result:** Cache returns empty (`Optional.empty()`) so fresh feedback is generated for the updated letter.
* **Actual Result:** Fail (Verified in `FeedbackCacheTest`) — cache ignores letter text and returns stale feedback for draft A.