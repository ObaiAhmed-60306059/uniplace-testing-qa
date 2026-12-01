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