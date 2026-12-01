# AI usage log

One entry per meaningful use.

| Date | Member | Tool and model | Purpose | Prompt summary | Kept | Modified (how) | Rejected (why) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 28/11 | Obai Ahmed | ChatGPT | Generating automated test code | Asked the AI to write the initial boilerplate for the pytest scripts that would test the Engine API endpoints (e.g., how to structure a POST request with `requests`). | Kept the basic `requests` code structure. | Heavily modified: I wrote the specific assertions myself based on the defects I found. The AI only provided the syntax. | Rejected AI suggestions to test endpoints I wasn't assigned to (like Auth). |
| 28/11 | Obai Ahmed | ChatGPT | Python performance script boilerplate | Asked for a basic Python script to measure API latency over multiple iterations. | Kept the `time.perf_counter()` loop structure. | Modified the JSON payload to match the exact `/rank` OpenAPI specification. | Rejected the AI's suggestion to use `unittest` because `pytest` is simpler for this task. |

## Reflection

AI was helpful as a coding assistant—specifically for remembering the syntax of Python's `requests` library and setting up the timing loop in the performance script. 

However, I found the defects myself through manual exploratory testing (using the Portal UI) and reviewing the Requirements document. I then translated my manual findings into automated assertions. The AI did not find the bugs; it only helped me write the Python code to automate the proof that the bugs exist.