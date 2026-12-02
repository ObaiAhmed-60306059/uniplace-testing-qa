# AI Usage Log — Khaled Albouchi (Student 1)

| Date | Member | Tool and model | Purpose | Prompt summary | Kept | Modified (how) | Rejected (why) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 29/11 | Khaled Albouchi | Claude (Sonnet 5.5) | Start of my branch and contribution file | Asked for a head start for `Authentication/User-Management` and for my contribution file in Student 4's format. | Branch setup steps; Q4/Q5 structure with three root causes. | Used only issues that exist (#14, #31, #41, and #24/#30 marked as a teammate's); replaced #21 with #41. | Counting defects I had not filed yet. |
| 30/11 | Khaled Albouchi | Claude (Sonnet 5.5) | Test cases and commit message | Asked for 10 authentication and security test cases traced to USR/SEC IDs, and a commit message. | TC-AUTH-01 to 10 and the commit text. | Filled results only where I had observed them (lockout, stack trace); the rest stayed "to execute". | Overwriting the team's `test-cases.md` with my file. |
| 01/12 | Khaled Albouchi | Claude (Sonnet 5.5) | Security notes and black-box test script | Asked for `docs/auth/security-notes.md` and a pytest script to collect evidence for the pending items. | Notes structure and risk table; the pytest + requests script (26 tests). | Marked a line **[observed]** only after my run. Script: the control test expected 403 but the Portal answers 405, so it now accepts 403 or 405. | Treating predicted results as observed. |
| 02/12 | Khaled Albouchi | Claude (Sonnet 5.5) | Running the script and updating files | Pasted the PowerShell and pytest errors, then the run output (15 passed, 11 failed). | Working commands (`python -m pytest`, `Out-File`); updated test cases, notes and contribution file; issue texts. | Saved a clean `evidence-run.txt` and deleted the one that only held the error. Checked the issue steps on the running Portal before filing. | Creating `evidence-run.txt` by hand. |
| 02/12 | Khaled Albouchi | Claude (Sonnet 5.5) | Notes, test-case matrix and commits | Asked for a code section in the notes, my cases in the team matrix (no new module) and separate commits. | Code evidence C1 to C12 with line references; 11 matrix rows; one commit per file. | Checked line numbers against the repository; used `#XX` for unfiled issues; left other members' rows unchanged. | A separate "Module 4" table; committing `__pycache__`. |

## Reflection

Claude helped me read the Portal code and draft the documents and the test script, and it saved time on pytest and git syntax. I found the defects (#14, #31, #41) by using the Portal, and I ran the script myself and checked the results before changing any **[pending]** tag. Items I have not reproduced are still marked **[pending]** or "Not run".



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

# AI Usage Log — Obai Ahmed (Student 4)

| Date | Member | Tool and model | Purpose | Prompt summary | Kept | Modified (how) | Rejected (why) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 28/11 | Obai Ahmed | ChatGPT | Generating automated test code | Asked the AI to write the initial boilerplate for the pytest scripts that would test the Engine API endpoints (e.g., how to structure a POST request with `requests`). | Kept the basic `requests` code structure. | Heavily modified: I wrote the specific assertions myself based on the defects I found. The AI only provided the syntax. | Rejected AI suggestions to test endpoints I wasn't assigned to (like Authentication). |
| 28/11 | Obai Ahmed | ChatGPT | Python performance script boilerplate | Asked for a basic Python script to measure API latency over multiple iterations. | Kept the `time.perf_counter()` loop structure. | Modified the JSON payload to match the exact `/rank` OpenAPI specification. | Rejected the AI's suggestion to use `unittest` because `pytest` is simpler for this task. |
| 29/11 | Obai Ahmed | DeepSeek | Defect reporting and issue documentation | Asked DeepSeek to help structure GitHub defect reports according to the project issue template and improve the wording of descriptions, expected results, actual results and reproduction steps. | Kept the overall issue structure and formatting recommendations. | Modified all issue descriptions, reproduction steps, evidence, priority and severity values to match the behaviour observed in the running system and the project requirements. | Rejected suggested root causes and severity ratings that could not be verified through testing or evidence collected from the system. |

## Reflection

AI was helpful as both a coding assistant and a documentation assistant.

ChatGPT helped with Python syntax for the Engine API automated tests and the performance-testing script. DeepSeek helped improve the structure and clarity of GitHub defect reports so they followed the project issue template consistently.

However, I discovered the defects myself through manual exploratory testing, black-box API testing, integration testing, fault-injection testing, boundary-value testing and by reviewing the Requirements document. I reproduced every defect on the running system before reporting it and collected the supporting evidence myself.

The AI tools did not discover the bugs. Their role was limited to helping write Python code, improve issue documentation and organise defect reports. All final test cases, defect reports, issue severities, priorities, evidence and conclusions were verified and refined manually before submission.
