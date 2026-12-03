"""
Author: Obai Ahmed

Performance Test Script
Measures response time of the /rank endpoint for varying numbers
of candidates and reports min/median/max execution times.

Related testing technique:
Performance Testing
"""

import argparse
import statistics
import time
import requests
import json


def run(base, n, iters=10):
    candidates = [
        {
            "applicationId": i + 1,
            "score": (i * 7) % 100,
            "gpa": (i % 40) / 10.0,
            "submittedAt": f"2026-01-{(i % 28) + 1:02d}T09:00:00+03:00"
        }
        for i in range(n)
    ]

    body = {"seats": 5, "candidates": candidates}
    times = []

    for _ in range(iters):
        t0 = time.perf_counter()

        r = requests.post(
            f"{base}/rank",
            json=body,
            timeout=60
        )

        elapsed = (time.perf_counter() - t0) * 1000

        if r.status_code != 200:
            print(f"ERROR: HTTP {r.status_code}")
            print(f"Response: {r.text}")
            return None

        times.append(elapsed / 1000)

    return times


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8081/api/v1")
    ap.add_argument("--candidates", type=int, default=200)
    a = ap.parse_args()
    ts = run(a.base, a.candidates)
    if ts:
        sorted_ts = sorted(ts)
        p95_index = int(len(sorted_ts) * 0.95)
        print(json.dumps({
            "candidates": a.candidates,
            "min_ms": round(min(ts) * 1000, 1),
            "median_ms": round(statistics.median(ts) * 1000, 1),
            "p95_ms": round(sorted_ts[p95_index] * 1000, 1),
            "max_ms": round(max(ts) * 1000, 1),
        }))
