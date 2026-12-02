# Student 1 Contribution: Authentication, User Management & Security


## My contribution (summary)

- Branch: `Authentication/User-Management`.
- Test cases: 10 designed cases `TC-AUTH-01` to `TC-AUTH-10` in `docs/test-cases-student-1.md`, traced to USR-01 to USR-05, SEC-02, SEC-03 and SEC-05. They use boundary value analysis, equivalence partitioning, state transition testing, request replay (black-box) and code inspection (white-box).
- Automated tests: [list the file and test names you committed, for example `AuthenticationSecurityTest`. Delete this line if none.]
- Defects: see Q4. Security section of the report: see Q5 and the risk table in `docs/security-notes.md` [if you committed it].

## Q4. What did you find? [R4, R5]

I reported [5] valid defects in authentication, user management and security.

### Defects by Severity (issues that exist today)
- **Critical:** 1
- **Major:** 3
- **Minor:** 1
- **Total:** 5

### Critical Defects Named
- Plaintext secrets written to system logs (SEC-04) - [#24]

### Full Defect Table
| Issue | Title | Category | Severity | Requirement | Discovered by |
|---|---|---|---|---|---|
| #24 | Plaintext secrets written to system logs | Security | Critical | SEC-04 | Obai |
| #14 | Stack trace exposed on error page when creating a student with an empty form | Security | Major | SEC-03 | Khaled |
| #41 | CSRF protection disabled for Coordinator Settings | Security | Major | SEC-02 | Khaled |
| #31 | Account lockout can be bypassed by changing the case of the username | Security | Major | USR-03 | Khaled |
| #30 | All demo accounts share the same password hash | Security | Minor | SEC-01 | Obai |

**Reports closed as duplicate or invalid:** [2]: CSRF report #21 was replaced by #41 I was with Obai when we discovered the issue so I told him asked for his permission to reassign the issue so I could be the author.


## Q5. Why do these defects exist, and what should change? [R6]

I grouped the defects into three root causes. For each one I also checked why the vendor's own tests (`SecurityTest`, `UserServiceTest`) did not catch it.

### Root Cause 1: Access control is configured by hand, URL by URL, with no deny-by-default
- **Defects:** #41 (CSRF switched off for Settings); PENDING #__ (application view without a check), #__ (Reports missing from the Coordinator-only list).
- **Analysis:** `SecurityConfig` lists the Coordinator-only URLs one by one and everything else falls through to "any logged-in user". `AccessGuard.assertCanView` exists, but `ApplicationController.view()` never calls it. `csrf.ignoringRequestMatchers("/coordinator/settings/**")` removes CSRF protection from the page that stores the AI API key and the SMTP password. The vendor's `SecurityTest` has only two negative role tests (a student opening Settings and opening recruiter pages), so a forgotten URL or a missing guard call is not noticed.
- **Recommendation (P1):** Use deny-by-default (`/coordinator/**` requires COORDINATOR) and call the ownership check in one place for every record loaded by ID. Remove the CSRF exclusion. Add a test matrix of role by URL that fails when any route is open.

### Root Cause 2: The same rule is implemented in several code paths and they disagree
- **Defects:** #31 (lockout counts the raw username, login normalises it); (password change skips the digit rule), (two logout paths, only the unused one invalidates the session), (`th:utext` in one template).
- **Analysis:** `LoginAttemptService.failed()` looks up the username exactly as typed, while `PortalUserDetailsService` and `succeeded()` normalise it. `UserService.create` calls `checkPassword`, `changePassword` checks only the length. The vendor's tests exercise each rule through one path: `UserServiceTest.fiveFailuresLockTheAccount` calls the service directly with the exact lower-case name, and the weak-password tests only use the create path, so the other paths stay untested.
- **Recommendation (P1):** Put username normalisation and the password policy in one method used by every entry point, use the framework's `/logout`, and escape all output with `th:text`. Test every rule through the web layer (the real login form and every form that changes a password), not only through the service.

### Root Cause 3: Development and seed shortcuts were delivered in the production configuration
- **Defects:** #14 (`server.error.include-stacktrace=always`), #24 (`SettingsController` logs the raw old and new values of secrets), #30 (`DataSeeder` hashes the password once and gives the same hash to every account).
- **Analysis:** Debug-friendly settings and a seeding shortcut were never separated from the delivered configuration. The audit log masks secrets, but the log line written next to it does not. None of the vendor's tests inspects error pages, log output or the seeded data.
- **Recommendation (P2):** Use separate dev and production profiles (no stack traces, no exception details, no secrets in logs) and hash the demo password per user. Add a test that fails when the error page contains a stack trace and one that scans the log output for secrets.