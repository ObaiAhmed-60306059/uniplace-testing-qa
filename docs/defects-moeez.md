# Defect Reports — Moeez Moazzam (Applications, Document Uploads & AI Assistant)

## Issue 1: Re-applying after a rejected application is blocked
**Requirement violated:** APP-03
**Description:** Students are supposed to be able to re-apply to an open posting if their previous application was either `WITHDRAWN` or `REJECTED`. Right now, the submission check only excludes `WITHDRAWN` applications, so a `REJECTED` application still blocks the student from submitting again.
**Steps to reproduce** (from a fresh start of the system):
1. Start the system with `--reset` and log in as `student.amal` (password `Uniplace!2026`).
2. Submit an application to any `OPEN` posting where `student.amal` is eligible.
3. Log in as that company's recruiter and reject the application (`REJECTED`).
4. Log back in as `student.amal`, open the same `OPEN` posting, and try to submit a new application.
**Expected result:** The system accepts the new application because the earlier one was rejected and the posting is still open.
**Actual result:** Submission fails with "You already have an active application for this posting."
**Severity:** Major
**Priority:** P1
**Category:** functional
**Environment:** Windows 11 / Edge / Java 17
**Evidence:** In `ApplicationService.submit()` (`portal/src/main/java/com/halcyon/uniplace/service/ApplicationService.java`), the duplicate check calls `applications.existsByStudentAndPostingAndStateNot(student, posting, ApplicationState.WITHDRAWN)`, which treats `REJECTED` as still active.
**Discovered by:** Moeez Moazzam
**Technique that found it:** White-box code inspection and boundary/state transition testing (Service / System level)

---

## Issue 2: Student can withdraw an already accepted application
**Requirement violated:** APP-08, APP-06
**Description:** Once a student accepts an offer, `ACCEPTED` is supposed to be a final state and cannot be withdrawn. Right now, withdrawing an application changes its state directly to `WITHDRAWN` without blocking `ACCEPTED` applications or checking allowed state transitions.
**Steps to reproduce** (from a fresh start of the system):
1. Start the system with `--reset`, log in as a recruiter, and issue an offer on an application.
2. Log in as the student (e.g., `student.amal`) and accept the offer so the application becomes `ACCEPTED`.
3. Open that accepted application page (or send `POST /applications/{id}/withdraw` as the student).
**Expected result:** Withdrawing an `ACCEPTED` application is refused with a clear error because `ACCEPTED` is final and cannot be withdrawn (APP-06, APP-08).
**Actual result:** The application state changes directly to `WITHDRAWN` even after being `ACCEPTED`.
**Severity:** Critical
**Priority:** P1
**Category:** functional
**Environment:** Windows 11 / Edge / Java 17
**Evidence:** In `ApplicationService.withdraw()` (`portal/src/main/java/com/halcyon/uniplace/service/ApplicationService.java`), `a.setState(ApplicationState.WITHDRAWN)` runs directly instead of checking `ApplicationStateMachine.assertCanMove(a.getState(), ApplicationState.WITHDRAWN)`.
**Discovered by:** Moeez Moazzam
**Technique that found it:** White-box state-machine inspection (Unit / Integration level)

---

## Issue 3: AI prompt includes student personal data (name, student number, GPA)
**Requirement violated:** AI-03
**Description:** The AI provider request is supposed to include only the posting title, required and nice-to-have skills, and the motivation letter text. Instead, the prompt builder adds the student's full name, student number, and GPA, sending personal student data to the AI provider.
**Steps to reproduce** (from a fresh start of the system):
1. Start the system with `--reset`, log in as `coordinator`, go to Settings, configure an OpenAI-compatible AI provider API key, and save.
2. Log in as `student.amal`, open an `OPEN` posting application form, enter a valid motivation letter, and request AI feedback (or log in as a recruiter and request interview questions on an application).
3. Inspect the prompt string built by `PromptBuilder`.
**Expected result:** Only the posting title, required skills, nice-to-have skills, and the letter text are included in the prompt, with no student personal data (AI-03).
**Actual result:** The prompt includes the student's full name, student number, and GPA.
**Severity:** Critical
**Priority:** P1
**Category:** ai
**Environment:** Windows 11 / Edge / Java 17
**Evidence:** In `PromptBuilder.postingAndLetter()` (`portal/src/main/java/com/halcyon/uniplace/ai/PromptBuilder.java`), the text includes `ctx.student().getFullName()`, `ctx.student().getStudentNumber()`, and `ctx.student().getGpa()`.
**Discovered by:** Moeez Moazzam
**Technique that found it:** White-box code inspection (Unit level)
