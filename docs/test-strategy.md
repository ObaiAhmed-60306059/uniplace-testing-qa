# Test strategy

Presented at M1 and kept up to date.

## Risks and scope

### Risks
1. **Integration risk:** The Portal communicates with the Engine over REST. A mismatch in request/response format could cause silent failures. (High risk, evidenced by the cache bug and the fail-open behavior.)
2. **Performance risk:** Loading all records into memory for large datasets could crash the server. (High risk, evidenced by the Outbox and Applications page crashes.)
3. **Security risk:** Role-based access control is implemented in the service layer but not at the database level, leading to IDOR vulnerabilities. (High risk, evidenced by the recruiter CV download bug.)
4. **State risk:** Application state transitions are managed in the service layer but not at the domain level, allowing bypass via direct API calls. (Medium risk.)

### Scope
- **In scope:** Engine API (all 5 endpoints), Offers, Applications, Reports, Notifications. Portal UI for user-level testing.
- **Out of scope:** AI provider integration testing (requires external API keys), SMTP server setup (hard to automate), H2 database internals (tested indirectly via the API).

## Primary modules (three) and why

1. **Engine API:** The Engine is the core of the matching logic. If it fails, every application gets a wrong score. It is also the black-box component we cannot see the source of (only the OpenAPI contract).
2. **Offers & Applications:** This is the business-critical workflow. Bugs here (e.g., not withdrawing applications, not filling postings) directly impact students and companies.
3. **Notifications & Reports:** These are the non-functional pillars. Notifications must not block business operations, and Reports must be accurate for the Coordinator to make decisions.

## Test levels, techniques and tools, and why

| Level | Technique | Tool | Why |
| --- | --- | --- | --- |
| Integration | Boundary Value Analysis | pytest + requests | Test the Engine API contract (OpenAPI) with valid and invalid inputs at boundaries (GPA == min, transcript day 180, allowance cap). |
| Integration | Equivalence Partitioning | pytest + requests | Test that the Engine correctly handles different skill types (case-sensitive vs. case-insensitive). |
| Integration | Fault Injection | Manual | Stop the Engine and observe Portal behavior (REL-01). |
| Non-functional | Performance Testing | Python script | Measure `/rank` latency with 200 candidates (PERF-02). |
| State | State Transition Testing | Manual UI testing | Verify that application states cannot be manipulated (APP-06) and that offers properly cascade (OFF-03). |

## Team organisation and Git workflow

- **Student 1:** Authentication, user management, security (issues #X, #X, #X, #X).
- **Student 2:** Student applications, AI Assistant (issues #X, #X, #X, #X, #X).
- **Student 3:** Postings, interviews, configuration (issues #X, #X).
- **Student 4:** Engine API, offers, reports, notifications (issues #X, #X, #X, #X, #X, #X, #X, #X, #X, #X, #X).

**Git workflow:**
- Main branch is protected. All changes go through pull requests.
- Issues are labelled with `bug`, `help wanted`, and assigned to the discovering member.
- Tests are committed under `tests/api/` and `tests/performance/`.
- Documentation (test cases, AI log, report) is committed to `docs/`.
- The repository is tagged `final` at M3.

## Changes along the way (date, what changed, why)

| Date | What changed | Why |
| --- | --- | --- |
| 15/11 | Defined 3 primary modules (Engine, Offers, Notifications) | These are the highest-risk areas for the business workflow. |
| 20/11 | Switched severity labels from Critical/Major/Minor to High/Medium/Low | To align with the Lab 6 template. |
| 25/11 | Added performance testing to scope | Discovered the `/rank` bottleneck during exploratory testing. |
| 28/11 | Added fault injection testing (Engine offline) | Discovered the fail-open behavior in `EngineClient`. |