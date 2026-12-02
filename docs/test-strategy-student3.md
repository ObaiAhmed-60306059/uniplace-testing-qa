# Test strategy: testing process and my modules (Student 3)

Section to merge into `docs/test-strategy.md` ("Risks and scope", "Test levels, techniques and tools", "Team organisation and Git workflow"). Kept in its own file so that it does not conflict with the other members' edits.

## Scope of Student 3
Companies (COM), Postings (POS) and Interviews (INT), with the Portal-to-Engine integration used by interview scheduling (INT-05).

## Understanding of my area (reverse-engineered, high level)
- **Postings:** `PostingController` (web) calls `PostingService` (rules POS-01 to POS-07: validation in `apply`, status changes in `publish`/`close`/`closeExpired`, student search in `search`) and `PostingRepository` (JPQL queries).
- **Companies:** `CompanyService` (register, update, approve, suspend) and `Company.status` (PENDING, APPROVED, SUSPENDED). The freeze of a suspended company is **not** implemented in the company code but in `ApplicationService.assertNotFrozen`, called by interview and offer services: a rule enforced in one place far from where it is declared.
- **Interviews:** `InterviewService.schedule` builds a `SlotRequest` through `EngineRequestMapper`, sends it to the Engine (`/schedule/validate`), then stores the interview and moves the application to INTERVIEW. The Portal itself only checks that the end is after the start; **all** INT-02/INT-03 rules live in the Engine, so the contract (formats, time zone) is a risk of its own.
- **Access control:** each controller calls `AccessGuard` per request (there is no central filter by record). A forgotten call is a security hole, so every handler that takes an id is a test target.

## Risks and how they drive my tests
| # | Risk | Why it is likely or costly | Test response |
| --- | --- | --- | --- |
| R1 | Time handling between Portal and Engine (no offset, UTC vs Qatar) | Contract says "no offset = UTC"; one wrong mapper breaks every interview | Black-box contract tests on the Engine; JUnit test on what the mapper sends |
| R2 | Date and boundary rules (deadline, 4 weeks, 6 months, 08:00, 18:00, 15/120 min) | Off-by-one errors are the commonest defect; the vendor tests skip boundary days | Boundary value analysis, one test per side of each boundary |
| R3 | Authorisation checked per controller | A single missing guard exposes another company's data | Negative tests per endpoint with a user of another company |
| R4 | Rules spread over several classes (COM-02 freeze) | The rule is enforced far from its declaration | State-transition tests across company status x application action |
| R5 | Sorting, filtering, pagination | Easy to break when a second query variant is added | Decision-table and pairwise tests |
| R6 | Ambiguous requirements (holidays, "recently", "4 weeks") | Cannot be tested as written | Record as specification defects with both requirement IDs quoted |

## Levels, techniques and tools (my part)
| Level | Technique | Tool | Why |
| --- | --- | --- | --- |
| Unit / service (white-box) | Boundary value analysis, equivalence classes, statement and branch review | JUnit 5 + Spring test, in `portal/src/test` | Rules are in Java services; the in-memory H2 database makes them cheap to run |
| Controller (white-box) | Negative access-control tests | MockMvc | Authorisation is per controller |
| Integration (black-box) | Boundary value, equivalence, contract testing | pytest + requests against the Engine on 8081 | The Engine is a black box with a published contract |
| System | State transition, decision table, pairwise, fault injection (Engine stopped) | Manual, with the Portal and the seeded accounts | Needs the UI and several roles |
| Non-functional | Load of list pages with 1,000 generated applications | Portal's ADM-05 generator (with Student 4's timing tooling) | PERF-01, PERF-05 |

**Alternatives considered:** Selenium for the UI was rejected because the rules I test are in services and the Engine; MockMvc gives the same reach faster and runs in CI. Property-based testing of the slot rules was considered but boundary analysis already covers the rules, which have few inputs.

## Conventions
- Every test name carries its test-case ID (`test_tc_int_003_*` in Python; Javadoc `TC-POS-005` on the JUnit method), and `docs/test-cases-student3.md` links back to the test name.
- Tests that assert the **required** behaviour and fail on the vendor code end in `Defect` (Java) or are marked `DEFECT` in their docstring (Python); they are the evidence for an issue and are quoted in the issue.
- Dates in tests and issues are relative to today ("a posting whose deadline is today").
- Execution evidence per test case: status, date, who ran it, and the screenshot or command in the Actual result column.

## Git workflow (my part)
- One branch per member and topic (`student3/test-design`), pull request into `main`, reviewed by a teammate before merging.
- Commit messages start with the test-case ID or issue number (`TC-INT-003: add 120-minute boundary test`, `#NN: ...`).
- Never commit `portal/data` or keys. Reset the data (`./start.sh --reset`) before reproducing a defect.

## Changes along the way
| Date | What changed | Why |
| --- | --- | --- |
| 01/12 | Added black-box probing of `/schedule/validate` and a white-box review of the posting, company and interview services | Needed boundary evidence for INT-01/INT-02; the review found that the Portal sends slots without an offset (risk R1) and that `PostingController.update` has no ownership guard (risk R3) |
| 01/12 | Defect-evidence tests are kept in separate, clearly named classes | So that vendor-style passing tests and defect evidence are not mixed, and the CI result can be explained |
