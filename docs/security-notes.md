# Security notes: Authentication, User Management and Access Control

Owner: Student 1 (Khaled Albouchi)
Feeds: report Q1 (understanding), Q4 (findings), Q5 (root causes), and the security part of the presentation.


## 1. How authentication and access control work (Q1)

| Area | What the system does | Where | Evidence |
|---|---|---|---|
| Stack | Spring Boot 3.3.5 on Java 17; starters for web, Thymeleaf, data-jpa, security, validation and mail; H2 database; Thymeleaf-Spring-Security extras | `portal/pom.xml` lines 9-10, 21, 29-57 | |
| Login | Form login at `/login` (line 36); success clears the failure counter and redirects to `/dashboard` (lines 37-40); failure counts the attempt and redirects to `/login?error=bad` or `?error=locked` (lines 41-48); the login page text comes from `HomeController.login()` lines 67-75 | `config/SecurityConfig.java`, `web/HomeController.java` | (C4) |
| Roles | Three roles (Student, Recruiter, Coordinator): `enum Role { STUDENT, RECRUITER, COORDINATOR }`; each user has exactly one, stored as a single `@Enumerated(EnumType.STRING)` field; Spring authority is `ROLE_` + the name | `domain/Role.java` lines 3-5, `domain/User.java` lines 31-33, `security/PortalUserDetails.java` lines 33-35 | |
| Password storage | `BCryptPasswordEncoder` bean (`SecurityConfig` lines 17-20); `UserService.create` stores `encoder.encode(password)` (line 64); the column holds only the hash (`User.passwordHash`, length 100, lines 28-29); login compares through Spring's provider using `PortalUserDetails.getPassword()` | `SecurityConfig`, `UserService`, `domain/User.java` | (C11 for the seeded hash) |
| Password rule | At least 10 characters and a digit; `checkPassword()` is called only when a user is created. `changePassword()` has its own length-only check | `UserService` lines 35-40, 63, 75-77 | (C5) |
| Lockout | 5 failures lock the account for 15 minutes; the thresholds are constants (`MAX_FAILURES`, `LOCK_MINUTES`); the lock time is shown to the Coordinator in Users, with an Unlock button. The failure handler passes the raw typed username to the counter, while login itself normalises it | `security/LoginAttemptService.java`, `config/SecurityConfig.java` lines 41-48 | (C4), lock and "Locked until" [observed] |
| Session | 30 minutes of inactivity (`server.servlet.session.timeout=30m`); the Log out button posts to `/account/logout`. A correct Spring Security logout (`/logout`, session invalidated) is configured but no page uses it | `application.properties` line 4, `AccountController` lines 157-165, `layout.html` line 42, `SecurityConfig` lines 50-54 | (C6) |
| URL authorisation | Coordinator-only URL list, `/recruiter/**` for recruiters, `/student/**` for students, everything else "authenticated" (allow-list, not deny-by-default for `/coordinator/**`) | `SecurityConfig` lines 26-34 | (C1) |
| Record ownership | `AccessGuard` has `assertStudentOwns`, `assertRecruiterOwns` (called in `ApplicationService`, `InterviewService`, `OfferService`, `PostingController` and the questions action) and `assertCanView`, which is **never called anywhere**; denied requests show the denied page with HTTP 403 | `service/AccessGuard.java`, `WebExceptionHandler` | (C2, C3) |
| CSRF | On, except for `/coordinator/settings/**` | `SecurityConfig` line 25 | (C7) |
| Error pages | Stack trace, exception and message are enabled in the response and printed by `error.html` | `application.properties` lines 20-22, `templates/error.html` lines 10-13 | (C8), stack trace [observed] |
| Output escaping | Thymeleaf `th:text` everywhere except one `th:utext` (company name in the postings list); a recruiter can set that name with no markup filtering | `templates/postings/list.html` line 29, `CompanyService` | (C10) |
| Audit | Settings changes are written to the audit log with secrets masked; the application log written next to it is not masked | `SettingsController` lines 116-118, `AuditService` | (C9) |

Seeded accounts: `coordinator`, `recruiter.qtech`, `recruiter.gulfbank`, `student.amal`, `student.omar` (password `Uniplace!2026`).
The Engine (Part B) has no user concept: access control is entirely a Portal responsibility.

### Access matrix as designed versus as implemented

| URL group | Designed (USR-05) | Implemented | Gap |
|---|---|---|---|
| `/coordinator/settings, audit, students, companies, users, applications, offers, outbox, tools` | Coordinator only | `hasRole("COORDINATOR")` | |
| `/coordinator/reports`, `/coordinator/reports/*.csv` | Coordinator only | Not in the matcher list, so any logged-in user (C1) | HTTP 200 for `student.amal` and `recruiter.qtech` (run of 02/12) |
| `/applications/{id}` (view) | Owner student, own-company recruiter, Coordinator | No `assertCanView` call (C2) | `student.amal` opened application 100 of another student, HTTP 200 (run of 02/12) |
| `/applications/{id}/withdraw` | Owner student, active application only | Owner checked, state machine skipped | duplicate of #39 (APP-08) |
| `/coordinator/settings` POST | Coordinator, CSRF-protected | Role checked, CSRF excluded (C7) | #41 |

## 2. Risks (drives the test plan)

| # | Risk | Requirement | Likelihood | Impact | Test cases |
|---|---|---|---|---|---|
| R1 | A user reads or changes another user's or another company's data (broken access control) | USR-05, SEC-05 | High | High | TC-AUTH-07, 08 |
| R2 | Session stays valid after logout | USR-04 | Medium | High | TC-AUTH-06 |
| R3 | Account lockout bypassed (brute force of passwords) | USR-03 | High | High | TC-AUTH-04, 05 |
| R4 | Weak passwords accepted through one path | USR-02 | High | Medium | TC-AUTH-02, 03 |
| R5 | State-changing forms open to CSRF | SEC-02 | Medium | High | TC-AUTH-09 |
| R6 | Internal details or secrets leak (error pages, logs) | SEC-03, SEC-04 | High | Medium | TC-AUTH-10 (+ #24) |
| R7 | Injected markup runs in other users' browsers | SEC-07 | Medium | High | [no case yet] |

These risks follow the team's strategy (security and state risks), but the cause turned out to be different from the strategy's assumption: checks are missing on specific endpoints and settings, not "missing at database level".

## 3. Defect log

### Filed
| Issue | Title | Requirement | Severity | Evidence |
|---|---|---|---|---|
| #14 | Stack trace exposed on error page when creating a student with an empty form | SEC-03 | Major | [observed] screenshot and trace |
| #41 | CSRF protection disabled for Coordinator Settings | SEC-02 | Major | `SecurityConfig` line 25; [observed] POST without a token accepted, HTTP 302 (run of 02/12) |
| #31 | Account lockout can be bypassed by changing the case of the username | USR-03 | Major | [code] `SecurityConfig` line 44 passes the raw username to `LoginAttemptService.failed()` line 85, which does not normalise (C4); 10 failures typed in upper case never locked the account (run of 02/12). Leading or trailing spaces take the same path (`normalise()` trims, `failed()` does not): [pending] |
| #24 | Plaintext secrets written to system logs | SEC-04 | Critical |  `SettingsController` line 118 logs old and new values unmasked, while the audit call two lines above masks them (C9); [confirm in the log] |
| #30 | All demo accounts share the same password hash | SEC-01 | Minor | `DataSeeder` line 138 computes one hash, line 310 assigns it to every user (BCrypt itself is salted) (C11) |
| #23 | Application states can be manipulated directly | APP-06, APP-08 | n/a | duplicate of #39, keep only one |

### Reproduced, issue not filed yet
| Finding | Requirement | Expected severity | Cause |
|---|---|---|---|
| Any logged-in user can open any application by ID | USR-05, SEC-05 | Critical | `ApplicationController.view()` (lines 97-104) has no `assertCanView`, and nothing else in the code calls it (C2) HTTP 200 on another student's application |
| Log out does not invalidate the server session | USR-04 | Critical | Button uses `/account/logout`, which only clears the cookie and never touches the session (C6) [observed: the old session returned HTTP 200 after Log out] |
| Students and Recruiters can open Reports and CSV exports | USR-05, SEC-05 | Major | `/coordinator/reports/**` missing from the role matcher, so it falls to `anyRequest().authenticated()` (C1) [observed: HTTP 200 on the report page and the CSV for both roles] |
| Password change does not require a digit | USR-02 | Major | `changePassword` checks only the length, while `create` calls `checkPassword` (C5) a 12-letter password without a digit was accepted (manual check and automated run) |
| Stored XSS in the company name | SEC-07 | Major | `th:utext` in `postings/list.html` line 29; a recruiter sets the name through `/recruiter/company` with only a length check, so a 28-character payload fits (C10) [pending: not tested yet, no automated test] |
| Refused POST returns HTTP 405 instead of the access-denied page | USR-05, USA-01 | Minor | `/denied` accepts GET only (`HomeController` lines 82-86) and the access-denied handler forwards the POST to it (C12) observed for the missing-CSRF case; role-denied POST pending, TC-AUTH-11 |

### Automated evidence

`tests/auth/test_auth_security.py` (pytest + requests, black-box) was run against a fresh Portal on 02/12/2026: 26 tests, 15 passed, 11 failed. The 11 failures are: password change without a digit (1), lockout bypass by username case (1), logout session replay (1), another student's application (1), Reports page and CSV for two roles (4), CSRF on Settings (1), stack trace on the error page (1), and one control test that expected 403 where the Portal answers 405 (a wrong expectation of the test, not a defect; the script now accepts 403 or 405 and has a separate test, TC-AUTH-11). Output: `docs/auth/evidence-run.txt`.

## 4. Code evidence (annotated excerpts)

Each excerpt is copied from the delivered source (source comments removed, spacing and long messages shortened; `//` notes inside an excerpt are ours). Paths are relative to `portal/src/main/java/com/halcyon/uniplace/` unless they start with `resources/`. "Reading" says what the code does; "Test" says which case or test shows it on the running system.

### 4.1 Authorisation

**C1. URL rules are an allow-list, and `/coordinator/reports` is not on it.** `config/SecurityConfig.java` lines 26-34
```java
.requestMatchers("/coordinator/settings/**", "/coordinator/audit/**", "/coordinator/students/**",
        "/coordinator/companies/**", "/coordinator/users/**", "/coordinator/applications/**",
        "/coordinator/offers/**", "/coordinator/outbox/**", "/coordinator/tools/**")
    .hasRole("COORDINATOR")
.requestMatchers("/recruiter/**").hasRole("RECRUITER")
.requestMatchers("/student/**").hasRole("STUDENT")
.anyRequest().authenticated())
```
Reading: nine named `/coordinator/...` prefixes are protected; any other `/coordinator/...` path (here `reports` and `reports/{name}.csv`, `web/CoordinatorController.java` lines 241-254) reaches `anyRequest().authenticated()`, which any logged-in role passes. The same list-based design means a new Coordinator page is open by default until someone adds it. Test: TC-AUTH-08, 4 failures (reports page and CSV, student and recruiter). Defect: Reports and CSV open to Students and Recruiters.

**C2. Viewing an application by ID has no ownership check.** `web/ApplicationController.java` lines 97-104
```java
@GetMapping("/applications/{id}")
@Transactional(readOnly = true)
public String view(@PathVariable Long id, Model model) {
    User user = currentUser.get();
    Application a = applications.get(id);
    fill(model, user, a);
    return "applications/view";
}
```
Reading: the controller loads the record and renders it. `ApplicationService.get()` (line 83) only looks it up and throws `NotFoundException`; it does not check the caller. The write actions (withdraw, shortlist, interview, offer) are protected inside the services, so the gap is the read path only. Test: TC-AUTH-07 failed (HTTP 200 on application 100 for `student.amal`). Defect: any user can open any application by ID.

**C3. The guard method meant for this case is never used.** `service/AccessGuard.java` lines 27-31, with the call-site map below
```java
public void assertCanView(User user, Application application) {
    if (!canView(user, application)) {
        throw new ForbiddenException();
    }
}
```
The class comment says "Every controller that loads a record by id goes through here." The call sites in `src/main` are:

| Guard method | Called from |
|---|---|
| `assertStudentOwns` | `ApplicationService` line 223 (withdraw), `InterviewService` line 115, `OfferService` lines 138 and 170 |
| `assertRecruiterOwns` | `ApplicationService` lines 187 and 209, `InterviewService` lines 58 and 97, `OfferService` line 98, `PostingController` lines 153, 175, 187 and 201, `ApplicationController` line 223 (AI questions) |
| `assertCanView` | none (`canView` is used only by `assertCanView`) |

Reading: the design (USR-05) is sound and mostly applied, but the one method that covers the read case was written and never wired in. This is the root cause behind C2, and it supports the recommendation to test every route-by-ID and not only the write actions.

### 4.2 Authentication

**C4. Lockout counts failures under the typed spelling of the username.** `config/SecurityConfig.java` lines 41-45 and `security/LoginAttemptService.java` lines 84-85 and 100-101
```java
// SecurityConfig, failure handler
String username = request.getParameter("username");
if (username != null && !(exception instanceof LockedException)) {
    attempts.failed(username);                         // raw input
}

// LoginAttemptService
public void failed(String username) {
    users.findByUsername(username).ifPresent(u -> {    // exact match only
public void succeeded(String username) {
    users.findByUsername(UserService.normalise(username)).ifPresent(u -> {
```
Reading: usernames are stored in lower case. `PortalUserDetailsService` line 28 normalises the typed name, so `STUDENT.AMAL` still authenticates against `student.amal`, but `failed()` looks for the exact string `STUDENT.AMAL`, finds no row and counts nothing. `succeeded()` does normalise, so the two paths disagree. Test: TC-AUTH-05 failed (10 wrong attempts in upper case never locked the account); TC-AUTH-04 with the exact name passes, which is why the vendor's `UserServiceTest` did not catch it. Defect: #31.

**C5. The password policy is implemented twice, and the second copy is weaker.** `service/UserService.java` lines 35-40, 63 and 75-77
```java
public static void checkPassword(String password) {
    if (password == null || password.length() < MIN_PASSWORD_LENGTH || !DIGIT.matcher(password).matches()) {
        throw new BusinessRuleException("... at least 10 characters, including at least one digit.");
    }
}
// create():          checkPassword(password);
// changePassword():
if (next == null || next.length() < MIN_PASSWORD_LENGTH) {
    throw new BusinessRuleException("The new password must have at least 10 characters.");
}
```
Reading: `create()` calls the shared rule; `changePassword()` repeats only the length half. Test: TC-AUTH-02 (create path) passes, TC-AUTH-03 (change path) failed: a 12-letter password without a digit was accepted.

**C6. The Log out button never ends the server session.** `resources/templates/fragments/layout.html` line 42, `web/AccountController.java` lines 157-165, `config/SecurityConfig.java` lines 50-54
```html
<form class="inline" th:action="@{/account/logout}" method="post"><button type="submit">Log out</button></form>
```
```java
@PostMapping("/account/logout")
public String logout(HttpServletResponse response) {
    Cookie cookie = new Cookie("JSESSIONID", "");
    cookie.setPath("/");
    cookie.setMaxAge(0);
    response.addCookie(cookie);
    return "redirect:/login?logout";
}
```
```java
.logout(logout -> logout.logoutUrl("/logout").logoutSuccessUrl("/login?logout")
        .invalidateHttpSession(true).deleteCookies("JSESSIONID"))
```
Reading: the custom endpoint asks the browser to drop the cookie but does not call `session.invalidate()` or clear the security context, so anyone who kept the old `JSESSIONID` stays logged in until the 30-minute timeout. Spring's own `/logout`, configured correctly in `SecurityConfig`, is not the one the button posts to. Test: TC-AUTH-06 failed (old session returned HTTP 200 after Log out).

### 4.3 Configuration and data exposure

**C7. CSRF is switched off for the page that stores the secrets.** `config/SecurityConfig.java` line 25
```java
.csrf(csrf -> csrf.ignoringRequestMatchers("/coordinator/settings/**"))
```
Reading: every other POST needs a token. This exclusion covers the form that saves the AI key and SMTP password and the "test AI" action, so a page on another site can submit them from a logged-in Coordinator's browser. Test: TC-AUTH-09 failed (POST without a token, HTTP 302). Defect: #41.

**C8. Debug error output is part of the delivered configuration.** `resources/application.properties` lines 19-22 and `resources/templates/error.html` lines 10-13
```properties
server.error.whitelabel.enabled=false
server.error.include-stacktrace=always
server.error.include-message=always
server.error.include-exception=true
```
```html
<p th:text="${exception}">exception</p>
<pre th:text="${trace}" style="white-space: pre-wrap; font-size: 12px">trace</pre>
```
Reading: `always` sends the stack trace to every user, and the template prints it. There is no separate production profile. Test: TC-AUTH-10 failed (`MissingServletRequestParameterException`, `org.springframework` and `at java.base` on the page). Defect: #14.

**C9. Settings values are masked in the audit log but not in the application log.** `web/SettingsController.java` lines 113-119
```java
String old = settings.set(c.getKey(), c.getValue());
boolean secret = SECRETS.contains(c.getKey());
audit.record(username, "SETTING_CHANGED", c.getKey(), secret ? mask(old) : old,
        secret ? mask(c.getValue()) : c.getValue());
log.info("Setting {} changed from '{}' to '{}' by {}", c.getKey(), old, c.getValue(), username);
```
Reading: the developer knew the values were secret (the audit call masks them) and then logged them in clear on the next line. Test: not yet run; confirm by saving a new AI key and searching the console output (defect #24).

**C10. One output is not escaped.** `resources/templates/postings/list.html` line 29, `service/CompanyService.java` lines 59-60 and 114-116
```html
<td th:utext="${p.company.name}">company</td>
```
```java
if (name == null || name.isBlank() || name.trim().length() > 120) { throw new BusinessRuleException(...); }
```
Reading: `th:utext` prints the value as HTML. The only validation on the company name is "not blank, at most 120 characters", and a recruiter sets it from `/recruiter/company`. A name such as an `<img ... onerror=...>` tag fits well inside 120 characters. Test: none yet (R7 has no case); see section 6.

**C11. Demo accounts share one hash.** `config/DataSeeder.java` lines 138 and 310
```java
passwordHash = encoder.encode(DEFAULT_PASSWORD);                       // once
User u = new User(username, passwordHash, role, name, email);          // every seeded user
```
Reading: five accounts with the same password and the same stored hash. BCrypt is salted, so this is a seeding shortcut and not a hashing flaw, but it shows the shared password to anyone who reads the database. Defect: #30. Also note `uniplace.seed.enabled=true` in `application.properties` line 25.

**C12. A refused POST ends in HTTP 405.** `config/SecurityConfig.java` line 55 and `web/HomeController.java` lines 82-86
```java
.exceptionHandling(ex -> ex.accessDeniedPage("/denied"))
```
```java
@GetMapping("/denied")
@ResponseStatus(HttpStatus.FORBIDDEN)
public String denied() { return "denied"; }
```
Reading: Spring forwards the denied request, including its POST method, to `/denied`, which only accepts GET. The user sees "Method not allowed" instead of the denied page. Test: TC-AUTH-09 control (405 where 403 was expected); the role-denied POST case is TC-AUTH-11.

### 4.4 What the code does well

Kept so the report is balanced and the recommendations do not undo it.

- Passwords are stored with `BCryptPasswordEncoder` (`SecurityConfig` line 19) and checked through the Spring authentication provider, not by custom comparison.
- The H2 console is disabled (`application.properties` line 12) and the server listens on `127.0.0.1` only (line 3).
- The nine Coordinator prefixes in C1 are restricted by role in the code, and the 10 TC-AUTH-08 cases for `users`, `settings`, `audit`, `outbox` and `tools` pass (`students`, `companies`, `applications` and `offers` are not in the automated test yet).
- Write actions on applications, interviews, offers and postings are protected by the ownership guard inside the service layer.
- Secrets are masked in the audit log, and the login error message is the same for an unknown user and a wrong password (TC-AUTH-01).

## 5. What the vendor's tests cover and miss

`SecurityTest` has 5 tests: login page is public, anonymous user goes to login, correct password logs in, wrong password refused, a student cannot open Settings or recruiter pages. `UserServiceTest` tests the create path of the password rule, lockout through the service with the exact username, hashing and unlock.
Not covered: logout, CSRF, record ownership by ID, reports, the lockout through the real login form, password change rules, error page content, log content, output escaping. Each gap matches a code finding in section 4: C6 (logout), C7 (CSRF), C2 and C3 (ownership), C1 (reports), C4 (lockout through the login form), C5 (password change), C8 (error page), C9 (log content), C10 (escaping). `SecurityTest` also calls `/coordinator/settings` and `/recruiter/postings`, which are the paths that were already protected.

## 6. Recommendations

| Priority | Recommendation | Defects |
|---|---|---|
| P1 | Deny by default (`/coordinator/**` requires Coordinator) and call the ownership check for every record loaded by ID, including `assertCanView` in `ApplicationController.view()` | application view, reports (C1, C2, C3) |
| P1 | Point the Log out form at Spring's `/logout`, or invalidate the session and security context in the custom endpoint | logout (C6) |
| P1 | Normalise the username once (`UserService.normalise`) and use it in every path, including `LoginAttemptService.failed()` | #31 (C4) |
| P1 | Call `UserService.checkPassword` from `changePassword()` and delete the second copy of the rule | password change (C5) |
| P1 | Remove the CSRF exclusion for Settings (the two forms use `th:action`, so Thymeleaf adds the token automatically) | #41 (C7) |
| P2 | Separate dev and production configuration: `include-stacktrace=never`, and log only the setting name and who changed it | #14, #24 (C8, C9) |
| P2 | Escape all output with `th:text` (and optionally reject markup in company names) | XSS (C10) |
| P3 | Hash the seeded password per user | #30 (C11) |
| P2 | Make `/denied` accept all methods (or return 403 directly) so refused POSTs show the denied page | 405 on refused POST (C12) |
| P2 | Add role-by-URL and role-by-record test matrices, and web-layer tests for every rule | all |

## 7. Observations that are not defects (kept for the report)

- The lock thresholds (5 failures, 15 minutes) and the minimum password length are constants in code; MAINT-02 asks for business thresholds to come from Settings. Mention it as a possible improvement, not as a defect, unless your team decides the requirement covers it.
- The Coordinator can unlock an account (Users page). The Requirements do not mention this; it is an extra, not a violation.
- The login error does not tell whether the username exists for wrong passwords (same `?error=bad`); it only shows "locked" for an account that exists and is locked, which is minor enumeration.
- `/offers/{id}/accept` and `/offers/{id}/decline` load the offer in `ApplicationController` (lines 236 and 248) before the service checks ownership, so a non-existent ID answers 404 and an existing foreign ID answers 403. That lets a logged-in user probe which offer IDs exist; no data is returned. Mention it only if the report needs more examples.
- `spring.jpa.open-in-view=true` and `ddl-auto=update` are development settings left in the delivered configuration; they are not security defects by themselves.

## 8. Short text for the report's security section

Authentication uses Spring Security form login with BCrypt-hashed passwords and a lockout of 5 failed attempts for 15 minutes. Authorisation is split between URL rules in `SecurityConfig` and per-record ownership checks in an `AccessGuard` class. Our testing found that this split is where the defects are: some URLs are not covered by a role rule, some controllers never call the ownership check, the CSRF protection was switched off for the page that stores the AI key and SMTP password, and the lockout and password rules are enforced through some code paths but not others. The clearest example is an ownership method, `assertCanView`, that exists in `AccessGuard` but is never called, which is why any logged-in user can open any application by its ID. Debug settings left in the delivered configuration also exposed stack traces and secrets. We recommend deny-by-default authorisation, one shared implementation of each rule, separate production configuration, and a role-by-URL test matrix to prevent the same gaps from returning.