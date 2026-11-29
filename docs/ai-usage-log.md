# AI usage log

One entry per meaningful use.

| Date | Member | Tool and model | Purpose | Prompt summary | Kept | Modified (how) | Rejected (why) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 28/11 | [Your Name] | Claude | Static code analysis to find defects in Engine, Offers, Reports, Notifications | Analyzed source code to identify requirement violations and generate test cases. | Defect descriptions, YAML defect template, pytest test suite, root cause analysis | Rewrote all steps to be user-facing (removed code references). Changed severity labels from Critical/Major/Minor to High/Medium/Low to match Lab 6 template. | Rejected suggestions that were enhancements rather than actual requirement violations. |
| 28/11 | [Your Name] | Claude | Generate automated test scripts | Asked AI to write pytest scripts for the Engine API based on found defects. | `test_engine_api.py`, `rank_timing.py` | Added inline comments to explain why each test is expected to fail. | Rejected tests that required complex database state setup. |
| 29/11 | Khaled | Claude (Sonnet 5.5) | Choose issues to take | Asked which open issues fit my role | Shortlist: #15, #21, #30 (and #23 optional) | [e.g. confirmed with teammates and reproduced each before assigning] | Issues outside my module (AI, Matching, Performance) |

## Reflection

AI was most helpful for rapidly identifying patterns in the source code (e.g., the caching key bug, the fail-open behavior in `EngineClient`). However, the AI initially referenced specific file names and line numbers in the "Steps to reproduce," which would confuse a non-technical reader. We rewrote all defect descriptions to be user-facing. The AI also suggested several defects that turned out to be enhancements (e.g., adding dark mode), which we correctly rejected as per the Rubric.