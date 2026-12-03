# UniPlace Test Strategy

**Course:** INFS4202 Software Testing & Quality Assurance — Fall 2026  
**Project:** UniPlace  
**Updated:** 3 December 2026

## 1. Purpose

This document records the team's risk-based testing approach for UniPlace, including system understanding, scope, priorities, test levels, techniques, tools, team responsibilities and changes made during testing. The requirements document is the acceptance oracle. Engine API behaviour is checked against `engine/openapi.yaml`.

## 2. System understanding

UniPlace consists of a web Portal and a separate Engine service.

- **Portal:** Java 17 / Spring Boot 3 application using Thymeleaf, Spring Data JPA, H2 and Spring Security. It handles user-facing workflows and business records.
- **Engine:** A separate REST service used for matching and compliance-related operations. It is treated as a black-box component because its implementation source is not part of the test target.
- **AI Assistant:** Provides assistance with motivation letters and interview preparation. External-provider behaviour depends on configuration and credentials.
- **Data:** The Portal manages business records and calls the Engine when a workflow requires Engine calculations or validation.

The main interaction under test is: a user performs an operation in the Portal; the Portal validates and processes the request; where required, it sends a request to the Engine; then it handles the response and updates or displays the result.

## 3. Scope

### 3.1 Three primary modules

The test-case matrix in `docs/test-cases.md` currently contains **32 test cases** across the three selected modules: 10 in Module 1, 10 in Module 2 and 12 in Module 3. This exceeds the minimum of 10 cases per module and 30 overall.

1. **Application Processing & Matching**
   - Application submission and eligibility.
   - Match scoring and candidate ranking.
   - Application state transitions and re-application.
   - Portal–Engine integration and Engine-unavailable behaviour.
   - Performance of ranking and application-page loading.

2. **Offers & Placement Management**
   - Offer creation and response deadlines.
   - Acceptance, expiry and placement state changes.
   - Withdrawal or rejection of other active applications.
   - Seat allocation and concurrent acceptance.
   - Allowance calculation and placement statements.

3. **Reporting & Communications**
   - Notification creation, visibility and reminders.
   - Email failure handling.
   - Coordinator Outbox access and notification content.
   - Report calculations and CSV exports.
   - Application-page and navigation performance.

### 3.2 Additional requirement areas

The wider requirements also cover authentication, users, companies, postings, interviews, security, administration and the AI Assistant. Include tests for these areas where the team has actually designed and executed them. Do not claim full coverage without corresponding test cases and evidence.

### 3.3 Constraints and exclusions

- External AI-provider integration is not considered fully tested unless a provider is configured and the tests are run.
- Real SMTP delivery is not assumed; controlled email-failure behaviour can still be tested.
- H2 internals are not tested directly; persistence is checked through application behaviour and relevant service/repository tests.
- The Engine is tested through its documented API contract and observed responses, not by inspecting its implementation.

## 4. Risk-based priorities

| Risk | Why it matters | Testing response |
|---|---|---|
| Portal–Engine integration failure | Matching and validation results affect core workflows. | API contract and integration tests; failure injection; verify clear failure handling when Engine is unavailable. |
| Incorrect application or offer transitions | Invalid transitions can produce incorrect placement outcomes. | State-transition tests for valid and invalid lifecycle changes. |
| Concurrent requests and seat allocation | Simultaneous submissions or acceptances can create duplicate or inconsistent records. | Concurrency tests using repeated or simultaneous requests. |
| Incorrect calculations and boundary handling | Scores, dates, deadlines, allowances and reports can affect decisions. | Boundary Value Analysis, equivalence classes and independently calculated expected results. |
| Performance degradation | Slow ranking and large data loads reduce usability. | Repeatable workload tests with recorded timings and environment. |
| Notification/email failure | Communication problems should not incorrectly block core business operations. | Verify notification records and failure isolation. |
| Unauthorized access or data exposure | Users must only access records permitted by their role and ownership. | Positive and negative role/ownership tests; verify server-side authorization. |

## 5. Test levels and approach

### 5.1 White-box Portal testing

Use JUnit and Maven to test Portal code where source is available. Focus on service-layer rules, validation, state transitions, authorization and error handling. Assert observable outcomes and relevant side effects.

### 5.2 Black-box Engine API testing

Use Python, `pytest` and `requests` to send JSON requests to the Engine. Verify HTTP status codes, response structure, field values and validation behaviour against `engine/openapi.yaml`.

Test the applicable documented API operations, including matching/ranking and allowance calculations. The Engine health endpoint can be used to check service availability.

### 5.3 Integration testing

Test Portal–Engine requests and responses, including payload fields, date/time formats, error responses and unavailable-service behaviour. For REL-01, verify that the Portal does not silently accept an operation when the Engine is unreachable and instead presents a clear failure.

### 5.4 System and UI testing

Use the running Portal to verify end-to-end workflows, role-specific visibility, confirmation messages and state changes. Manual testing is also used for controlled failure injection, concurrency scenarios and workflows not yet automated.

### 5.5 Non-functional testing

- **Performance — PERF-02:** Measure ranking with 200 candidates against the test-case target of p95 below 500 ms. The recorded actual result in `docs/test-cases.md` is approximately 2,200 ms (Fail).
- **Performance — PERF-05:** The matrix records one application-page load test with 20,000 applications at approximately 457 ms (Pass), and another with 10,000 applications that timed out/crashed (Fail). Keep the workloads and results separate; investigate whether the test environments or data setup differed before drawing a general conclusion.
- **Performance — PERF-01:** The matrix records a database query on each page navigation where the expected behaviour says the user session should be retained without that query (Fail). Confirm that the stated expectation is explicitly required before treating this as a defect.
- **Reliability:** Make the Engine unavailable and verify the required Portal behaviour under REL-01.
- **Security:** Test server-side access control, CSRF protection, safe error handling and other security requirements that are included in the executed test scope.

A requirement is not marked as passed unless its corresponding test has been run and evidence retained.

## 6. Test design techniques

| Technique | Application in UniPlace |
|---|---|
| Boundary Value Analysis | Empty skills arrays, dates and deadlines, allowance caps, seat limits and performance thresholds. |
| Equivalence Partitioning | Valid and invalid skills, document types, roles, application states and API input groups. |
| State Transition Testing | Application, offer and posting lifecycles; verify both permitted and prohibited transitions. |
| Concurrency Testing | Double submission and simultaneous offer acceptance where only one seat remains. |
| Fault Injection | Make the Engine or SMTP service unavailable and observe the required application behaviour. |
| API/contract testing | Compare Engine request and response behaviour with the OpenAPI contract. |
| Performance testing | Measure ranking and application-page response times for the documented workloads. |
| Exploratory testing | Investigate workflows and edge cases, then turn confirmed findings into reproducible test cases. |

## 7. Tools and evidence

| Tool | Use |
|---|---|
| JUnit / Maven | Automated white-box Portal tests. |
| Python / pytest / requests | Automated black-box Engine API tests. |
| Python performance script | Measure ranking response time for the configured candidate workload. |
| Browser and running Portal | Manual UI and end-to-end workflow testing. |
| GitHub Issues | Defect reports, assignment, labels and evidence. |
| GitHub Actions | Run configured automated checks and retain test reports. |
| JaCoCo | Measure Portal service-layer line coverage when available. |

Evidence can include test output, request/response excerpts, screenshots, logs and performance results. Evidence must be reproducible and must not expose passwords, API keys or unnecessary personal data.

## 8. Test cases and defect reporting

### 8.1 Test case records

Test cases are maintained in `docs/test-cases.md`. Each case should include a unique ID, requirement ID, module, level, technique, preconditions, steps, test data, expected result, actual result, status, automated test reference and related issue where applicable.

The current matrix contains 32 cases: 10 for Application Processing & Matching, 10 for Offers & Placement Management and 12 for Reporting & Communications. It therefore meets the minimum count of 10 per module and 30 overall. The matrix currently records **18 Fail** and **14 Pass** results. These are test-case outcomes, not a count of unique confirmed defects; multiple test cases may refer to the same issue, and issue mappings must be audited.

### 8.2 Defect reports

Report each distinct defect as a GitHub Issue using the repository's defect issue template. Each report should contain:

- Requirement violated (or explain why the report is an enhancement).
- Description and impact.
- Reproducible steps from a fresh start.
- Expected result and actual result.
- Severity and priority.
- Category and environment.
- Evidence.
- Discovering member and discovery technique.

The person who opens an issue is not necessarily the person who discovered the defect. Keep the `Discovered by` field accurate. Duplicates and invalid reports should be identified and closed with an explanation. Do not count duplicates as separate defects.

### 8.3 Traceability

The test-case document includes a separate traceability table for Student 4. Keep requirement-to-test-to-issue links accurate. In particular, verify that each linked issue describes the same behaviour as the test case; a related issue number alone is not sufficient evidence of traceability.

## 9. Team responsibilities and Git workflow

The documented division of work is:

- **Student 1:** Authentication, user management and security.
- **Student 2:** Student applications and AI Assistant.
- **Student 3:** Postings, interviews and configuration.
- **Student 4:** Engine API, offers, reports and notifications.

The documented workflow uses a protected `main` branch, pull requests, issue labels and assignment, automated tests under `tests/`, and project documentation under `docs/`. The final repository is intended to be tagged `final`.

For submission, use repository history, pull requests, issue records and CI runs as evidence that the workflow was followed. Verify that the instructor has repository access.

## 10. Changes during testing

The strategy was adjusted as testing exposed additional risks:

| Date | Change | Reason |
|---|---|---|
| 15/11/2026 | Selected the three primary testing modules. | Established the test scope around important business workflows. |
| 20/11/2026 | Changed severity labels from Critical/Major/Minor to High/Medium/Low. | This was the classification used at that stage of the project. Before final submission, reconcile the live labels and report terminology with the final rubric's severity scale. |
| 25/11/2026 | Added performance testing for `/rank`. | Exploratory testing recorded approximately 2,200 ms for 200 candidates, above the PERF-02 target. |
| 28/11/2026 | Added Engine fault-injection testing. | Testing identified Portal behaviour that accepted an application while the Engine was unavailable, contrary to REL-01. |

Keep these dates and explanations consistent with the actual commit history and test evidence.

## 11. Execution and completion criteria

A test run is complete when:

1. The tested build, environment and test data are identified.
2. The documented command or manual steps have been executed.
3. Actual results and status are recorded in `docs/test-cases.md`.
4. Failures are investigated and linked to GitHub Issues when they represent defects.
5. Evidence is retained and the result can be reproduced.

Before final submission, verify the 30-case minimum, automated tests at two or more levels, complete defect reports, documented test commands, actual coverage/test results, AI usage log, final report, individual statements and presentation.

## 12. Review items before final submission

Based on the current test-case matrix:

- The test-case quantity requirement is met (32 total; 10, 10 and 12 per module).
- The matrix records 18 failed and 14 passed cases. Confirm that each actual result has reproducible evidence.
- Audit issue references against issue titles and bodies. The matrix links some cases to the same issue and some issue references may not describe the exact tested behaviour. Do not treat the number of linked issue references as the number of unique defects.
- Review the two PERF-05 application-page results (20,000 records / approximately 457 ms and 10,000 records / timeout or crash). Re-run under controlled, documented conditions if they are intended to measure the same requirement.
- Review the PERF-01 expected result and confirm it is supported by a stated requirement.
- Complete `tests/README.md` with the actual commands for each automated test level and any required services or configuration.
- Audit all GitHub Issues for required fields, accurate discoverer attribution, severity/priority/category labels, assignees and reproducible evidence.
- Calculate defect totals by category and severity from the live issue tracker. Identify duplicates and invalid reports separately; do not estimate these counts.
- Review `docs/ai-usage-log.md` against the template. If the UniPlace AI Assistant was evaluated, record the properties, number of runs, criteria and results. Do not claim an evaluation that was not performed.
- Include actual automated test results and JaCoCo coverage in the final report.
- Each member should prepare the required individual statement and a live demonstration of a defect they personally discovered.

---

**Document maintenance:** Update this strategy whenever scope, risks, techniques, tools or team workflow change. Keep dates, metrics and claims consistent with repository history, test evidence and GitHub Issues.
