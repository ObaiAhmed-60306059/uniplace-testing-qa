# Defect Reports - Moeez Moazzam

## Issue 1: Re-applying after a rejected application is blocked (APP-03)
- **Steps:** Start with `--reset`, log in as `student.amal` (`Uniplace!2026`), submit to an open posting, have the recruiter set state to `REJECTED`, then try submitting again as `student.amal`.
- **Expected:** Allowed because the prior application was `REJECTED` and the posting is open.
- **Actual:** Blocked with an active application error.
- **Severity / Priority:** Major / P1

## Issue 2: Student can withdraw an accepted application (APP-08, APP-06)
- **Steps:** Issue an offer as recruiter, accept it as student (`ACCEPTED`), then withdraw via UI or `POST /applications/{id}/withdraw`.
- **Expected:** Rejected because `ACCEPTED` is final.
- **Actual:** State changes to `WITHDRAWN`.
- **Severity / Priority:** Critical / P1

## Issue 3: AI prompt includes student personal data (AI-03)
- **Steps:** Configure AI key in Settings as `coordinator`, request AI feedback on a motivation letter as `student.amal`, and inspect the prompt in `PromptBuilder`.
- **Expected:** Only posting details, skills, and letter text are sent.
- **Actual:** Student name, student number, and GPA are included.
- **Severity / Priority:** Critical / P1