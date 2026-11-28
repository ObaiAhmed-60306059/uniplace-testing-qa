# Automated tests

This directory contains the black-box and non-functional tests for the Engine and Portal.

## How to run the suites

### 1. Engine API Tests (Black-box)
Requires the Engine to be running on port 8081.
```bash
cd tests/api
pip install pytest requests
pytest test_engine_api.py -v