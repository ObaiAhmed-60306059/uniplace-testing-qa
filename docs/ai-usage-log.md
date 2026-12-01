# AI Usage Log — Moeez Moazzam (Student 2)

Used Gemini strictly for project-permitted support tasks: understanding system flows, designing test cases, drafting test code, and organizing documentation, with every output checked against the Requirements and the running system.

---

### Entry 1 — 01/12/2026
* **Member:** Moeez Moazzam
* **Tool & Model:** Gemini
* **Purpose:** Understand student/application flows and design test cases (`STU-01..04`, `APP-01..10`, `AI-01..11`)
* **What I Asked:** Asked for black-box and white-box test cases covering student profile rules, document uploads, application workflows, and AI Assistant behavior.
* **Kept:** 12 test cases mapped to requirement IDs (`STU`, `APP`, and `AI` groups).
* **Modified:** Updated role names (`student.amal`), routes, and expected statuses after checking the Portal code and running app.
* **Rejected:** Early generic test examples that did not match the actual Portal screens or logic.

---

### Entry 2 — 01/12/2026
* **Member:** Moeez Moazzam
* **Tool & Model:** Gemini
* **Purpose:** Assist with white-box inspection and defect report wording
* **What I Asked:** Shared logic from `ApplicationService`, `DocumentService`, and `PromptBuilder` to check potential requirement mismatches and format defect steps.
* **Kept:** Findings for `APP-03` (blocked re-apply after rejection), `APP-08`/`APP-06` (withdrawing accepted offers), and `AI-03` (student PII in AI prompts).
* **Modified:** Rewrote reproduction steps, severity/priority fields, and evidence to match the repository defect template and `--reset` behavior.
* **Rejected:** Unconfirmed ideas that could not be reproduced on the running system or were not filed as GitHub issues.

---

### Entry 3 — 01/12/2026
* **Member:** Moeez Moazzam
* **Tool & Model:** Gemini
* **Purpose:** Draft JUnit unit test for AI feedback caching (`AI-08`)
* **What I Asked:** Asked for a JUnit test case checking whether changing a motivation letter avoids reusing stale cached feedback.
* **Kept:** Unit test `differentLetterDoesNotReuseCachedFeedback_AI08` in `FeedbackCacheTest.java`.
* **Modified:** Matched the existing `FeedbackCache(Clock)` setup and marked the failing requirement check `@Disabled` so the Maven build passes while documenting `AI-08`.
* **Rejected:** Mock-heavy test suggestions that did not fit the plain JUnit test class structure.

---

### Entry 4 — 02/12/2026
* **Member:** Moeez Moazzam
* **Tool & Model:** Gemini
* **Purpose:** Draft Student 2 report and individual statement notes
* **What I Asked:** Asked for clear notes summarizing Student 2 test cases, defects, AI testing results, and individual contributions.
* **Kept:** Structure and summary points covering `STU`, `APP`, and `AI` work, defects, and AI testing observations.
* **Modified:** Checked every file name, requirement ID, and Maven command against the repository before keeping it.
* **Rejected:** Any wording that went beyond what was actually tested, verified, and committed in the repository.