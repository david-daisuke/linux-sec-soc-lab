#!/usr/bin/env python3
"""Safe traffic & attack-pattern simulator for linux-sec-soc-lab.

Only targets local/internal lab hosts (localhost, 127.0.0.1, target-web).
Uses only Python standard library modules.
"""

from __future__ import annotations

import argparse
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter

ALLOWED_HOSTS = {"localhost", "127.0.0.1", "target-web"}

TEST_CASES = [
    ("normal", "/", (200,)),
    ("normal", "/api/status", (200,)),
    ("normal", "/login", (200,)),
    ("sqli", "/api/status?id=1%20UNION%20SELECT%201,2", (403,)),
    ("sqli", "/api/status?q=test%20OR%201=1", (403,)),
    ("xss", "/api/status?name=%3Cscript%3Ealert(1)%3C/script%3E", (403,)),
    ("path_traversal", "/../../../etc/passwd", (400, 403)),
    ("path_traversal", "/api/status?file=..%2F..%2Fetc%2Fpasswd", (403,)),
    ("recon_scan", "/.env", (403,)),
    ("recon_scan", "/.git/config", (403,)),
    ("recon_scan", "/wp-admin", (403,)),
]


def send_request(url: str, user_agent: str = "soc-lab-simulator/1.0") -> int:
    req = urllib.request.Request(url, headers={"User-Agent": user_agent}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return int(resp.status)
    except urllib.error.HTTPError as exc:
        return int(exc.code)
    except urllib.error.URLError as exc:
        print(f"[ERROR] Could not reach {url}: {exc}", file=sys.stderr)
        return 0


def validate_target(target: str) -> str:
    parsed = urllib.parse.urlparse(target)
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(
            f"Refusing to target '{target}'. Allowed hosts: {sorted(ALLOWED_HOSTS)}"
        )
    return target.rstrip("/")


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulate normal and suspicious traffic against the local SOC lab.")
    parser.add_argument("--target", default="http://127.0.0.1:8080", help="Target base URL (local lab only)")
    parser.add_argument("--burst-count", type=int, default=15, help="Requests sent to /login to trigger rate limiting")
    parser.add_argument("--rounds", type=int, default=1, help="Number of traffic rounds to generate richer graphs")
    parser.add_argument("--round-delay", type=float, default=1.0, help="Seconds to wait between rounds")
    args = parser.parse_args()

    base_url = validate_target(args.target)
    print(f"=== Running SOC Lab Simulation against {base_url} (rounds={args.rounds}) ===\n")

    passed = 0
    total = len(TEST_CASES) * args.rounds
    status_counts: Counter[int] = Counter()
    burst_counts: Counter[int] = Counter()

    for round_idx in range(1, args.rounds + 1):
        if args.rounds > 1:
            print(f"\n--- Round {round_idx}/{args.rounds} ---")
        for category, path, expected in TEST_CASES:
            url = f"{base_url}{path}"
            status = send_request(url)
            status_counts[status] += 1
            ok = status in expected
            if ok:
                passed += 1
            mark = "PASS" if ok else "FAIL"
            exp_text = "/".join(str(code) for code in expected)
            if args.rounds == 1 or not ok:
                print(f"[{mark}] {category:<15} {path:<46} -> HTTP {status} (expected {exp_text})")
            time.sleep(0.05)

        if args.burst_count > 0:
            for _ in range(args.burst_count):
                status = send_request(f"{base_url}/login", user_agent="soc-lab-burst/1.0")
                burst_counts[status] += 1
                status_counts[status] += 1
            if args.rounds == 1:
                print(f"\n--- Rate Limit Burst Test ({args.burst_count} rapid requests to /login) ---")
                print(f"Burst results: {dict(sorted(burst_counts.items()))}")

        if round_idx < args.rounds:
            time.sleep(args.round_delay)

    rate_limited = burst_counts.get(429, 0) > 0
    print(f"\n[{'PASS' if rate_limited else 'WARN'}] Rate limiting (HTTP 429) triggered: {rate_limited} (burst totals: {dict(sorted(burst_counts.items()))})")

    print("\n=== Summary ===")
    print(f"Signature & normal checks passed: {passed}/{total}")
    print(f"All HTTP status codes observed:   {dict(sorted(status_counts.items()))}")
    print("Open Grafana (http://127.0.0.1:13000) -> 'SOC Lab' to inspect blocked events.")

    return 0 if (passed == total and rate_limited) else 1


if __name__ == "__main__":
    raise SystemExit(main())
