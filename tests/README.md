# UniPlace Automated Test Instructions

## 1. Prerequisites

Before running the automated tests, make sure the following are installed:

- Java 17
- Python 3
- Maven (or use the Maven Wrapper included with the Portal)
- pytest
- requests

Install the Python testing dependencies:

```bash
python -m pip install pytest requests
```

The Engine service must be running before executing the Engine API tests. Confirm that it is available by checking:

```text
http://127.0.0.1:8081/api/v1/health
```

The Portal tests should be run from the Portal project directory.

## 2. Portal white-box tests

The Portal tests use JUnit and Maven to test the application's internal business logic, validation, services and other components.

Open a terminal in the Portal directory:

```bash
cd portal
```

Run the complete Portal test suite:

**Windows:**
```powershell
.\mvnw.cmd test
```

**Linux/macOS:**
```bash
./mvnw test
```

To run one specific test class, use:

```powershell
.\mvnw.cmd test -Dtest=FeedbackCacheTest
```

Replace `FeedbackCacheTest` with the actual test class name when running another test.

Maven displays the test results in the terminal. Detailed reports are generated in:

```text
portal/target/surefire-reports/
```

## 3. Engine black-box API tests

The Engine API tests use Python, pytest and requests. They send HTTP requests to the Engine and verify its responses against the documented API behaviour.

From the repository root, run:

```bash
python -m pytest tests/api/test_engine_api.py -v
```

The `-v` option displays the name and result of each test.

The Engine must be running before executing this suite. If the tests fail because the service cannot be reached, check that the Engine is running and that its configured address and port match the test configuration.

Pytest displays the passed and failed tests in the terminal.

## 4. Engine performance test

The ranking performance test measures the response time of the Engine's `/rank` endpoint using the configured candidate workload.

From the repository root, run:

```bash
python tests/performance/rank_timing.py
```

The script reports the measured response times. Compare the 95th-percentile result with the PERF-02 target of less than 500 ms for 200 candidates.

Record the test environment, workload, measured result and date of execution.

## 5. Recording test results

For each test run:

1. Record the command used.
2. Record the number of tests passed and failed.
3. Save the terminal output or generated test report.
4. Link failed tests to the relevant GitHub Issue when they demonstrate a confirmed defect.
5. Update `docs/test-cases.md` with the actual result and status.

A test that fails because a known defect is present should be recorded as a failed test with its corresponding issue reference. Do not describe a test as passed unless its expected behaviour was verified.

## 6. Test levels

| Test suite | Level | Tool |
|---|---|---|
| Portal automated tests | White-box | JUnit / Maven |
| Engine API tests | Black-box | Python / pytest / requests |
| Ranking performance test | Non-functional | Python performance script |

These suites provide the automated testing instructions for the Portal and Engine. Manual UI and fault-injection tests should be recorded separately in `docs/test-cases.md`.
