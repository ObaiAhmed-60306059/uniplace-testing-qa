# Student 4 Contribution: Engine API, Offers, Reports & Notifications

## Q4. What did you find? [R4, R5]

I discovered and reported 11 valid defects focused on the Engine API, Offers, Reports, Notifications, and performance. 

### Defects by Severity
- **Critical:** 5
- **Major:** 4
- **Minor:** 2
- **Total:** 11

### Critical Defects Named
- Match-score cache key ignores student skills (APP-04) - [#12]
- Portal accepts applications when Engine is offline (REL-01) - [#13]
- Accepting an offer doesn't withdraw other applications (OFF-03) - [#16]
- Offer response deadline is truncated to midnight (OFF-02) - [#37]
- E-mail failure blocks business operations (NOT-05) - [#20]

### Full Defect Table
| Issue | Title | Category | Severity | Requirement |
|---|---|---|---|---|
| #12 | Match-score cache key ignores student skills | Integration | Critical | APP-04 |
| #13 | Portal accepts applications even if the Engine is offline | Integration | Critical | REL-01 |
| #16 | Accepting an offer does not withdraw other applications | State | Critical | OFF-03 |
| #20 | E-mail failure blocks business operations | Integration | Critical | NOT-05 |
| #37 | Offer response deadline is truncated to midnight | Functional | Critical | OFF-02 |
| #25 | Candidate ranking uses total seats instead of available | Functional | Major | APP-09 |
| #26 | System is slow due to database overload | Performance | Major | PERF-01 |
| #29 | Expired documents are still used for eligibility | State | Major | APP-04 |
| #32 | AI Assistant ignores letter changes | AI | Major | AI-08 |
| #34 | Average days to offer is inaccurate | Functional | Minor | ADM-02 |
| #35 | AI accepts too many list items | AI | Minor | AI-06 |

**Reports closed as duplicate or invalid:** 2 (I closed the two performance issues regarding the Applications and Outbox pages loading slowly, as they did not reproduce due to proper pagination).

---

## Q5. Why do these defects exist, and what should change? [R6]

After analyzing the defects found during testing, I grouped them into three primary root causes:

### Root Cause 1: No Contract Testing between the Portal and the Engine
- **Defects:** #12 (Match-score cache), #13 (Engine offline), #29 (Expired documents)
- **Analysis:** The vendor tested the Engine endpoints in isolation using hand-crafted inputs but never verified that the Portal sends the correct data format or interprets responses correctly. This is evidenced by the Portal caching match scores based only on the Posting ID, completely ignoring the student's skills. Furthermore, the Portal fails open when the Engine is unreachable, accepting bad data instead of failing safely.
- **Recommendation (P1):** Introduce automated contract testing (e.g., using the provided `engine/openapi.yaml`) that validates every request the Portal makes to the Engine.

### Root Cause 2: Missing Database Constraints and Transactional Integrity
- **Defects:** #16 (Offer acceptance doesn't withdraw other applications), #20 (Email blocks business), #37 (Offer deadline truncated)
- **Analysis:** The application relies purely on Java code to enforce business rules. Because there are no robust database constraints, actions like accepting an offer do not cascade correctly (leaving other applications active). Additionally, time calculations (`OFF-02`) and email failures (`NOT-05`) are not handled safely within the transaction.
- **Recommendation (P1):** Add unique constraints to the database schema for active applications. Fix the transaction boundaries so that an external email failure logs an error but does not roll back the core business operation.

### Root Cause 3: Incorrect Caching and State Validation
- **Defects:** #25 (Ranking seats), #26 (Slow DB), #32 (AI letter cache), #34 (Report average), #35 (AI list items)
- **Analysis:** The development team implemented caching and state tracking incorrectly. Caches are missing key parameters (e.g., the AI cache ignores the letter content), and several endpoints attempt to load too much data into memory instead of using paginated queries, causing slow performance. Validations (like enforcing exactly 5 AI list items) are also missing.
- **Recommendation (P2):** Refactor all endpoints to use Spring Data's `Pageable` for database-level pagination. Fix cache keys to include all relevant parameters (e.g., student ID, letter hash, and remaining seats).