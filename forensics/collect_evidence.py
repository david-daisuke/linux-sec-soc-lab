#!/usr/bin/env python3
"""Collect and summarize attack evidence from Nginx JSON access logs.

Reads /var/log/nginx/soc-access.log (read-only) and writes a forensic
evidence bundle into /reports/attack-evidence/.
Uses only Python standard library modules.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path("/var/log/nginx/soc-access.log")
OUT_DIR = Path("/reports/attack-evidence")


def main() -> int:
    if not LOG_FILE.is_file():
        print(f"[ERROR] Log file not found: {LOG_FILE}")
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    events: list[dict] = []
    attack_events: list[dict] = []

    status_counts: Counter[str] = Counter()
    tag_counts: Counter[str] = Counter()
    ip_counts: Counter[str] = Counter()
    uri_counts: Counter[str] = Counter()

    with LOG_FILE.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue

            events.append(rec)
            status = str(rec.get("status", ""))
            tag = str(rec.get("attack_tag", "normal"))
            ip = str(rec.get("remote_addr", "unknown"))
            uri = str(rec.get("uri", ""))

            status_counts[status] += 1
            if tag != "normal" or status in {"400", "403", "404", "429"}:
                attack_events.append(rec)
                tag_counts[tag if tag != "normal" else f"http_{status}"] += 1
                ip_counts[ip] += 1
                uri_counts[uri] += 1

    # 1. Save attack-only JSONL evidence log
    jsonl_path = OUT_DIR / "attack-events.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as f:
        for rec in attack_events:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # 2. Save timeline CSV (Excel-friendly)
    csv_path = OUT_DIR / "timeline.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "remote_addr", "method", "uri", "query", "status", "attack_tag", "user_agent"])
        for rec in attack_events:
            writer.writerow([
                rec.get("time", ""),
                rec.get("remote_addr", ""),
                rec.get("method", ""),
                rec.get("uri", ""),
                rec.get("query", ""),
                rec.get("status", ""),
                rec.get("attack_tag", ""),
                rec.get("user_agent", ""),
            ])

    # 3. Save human-readable summary report
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        "=== SOC Lab Forensic Evidence Summary ===",
        f"Generated at:        {now_str}",
        f"Source log:          {LOG_FILE}",
        f"Total log entries:   {len(events)}",
        f"Suspicious/blocked:  {len(attack_events)}",
        "",
        "--- HTTP Status Distribution (All) ---",
    ]
    for code, count in sorted(status_counts.items()):
        lines.append(f"  HTTP {code}: {count}")

    lines.append("")
    lines.append("--- Attack / Block Categories ---")
    for cat, count in tag_counts.most_common():
        lines.append(f"  {cat:<18} {count}")

    lines.append("")
    lines.append("--- Source IPs (Suspicious/Blocked) ---")
    for ip, count in ip_counts.most_common(10):
        lines.append(f"  {ip:<18} {count}")

    lines.append("")
    lines.append("--- Top Targeted URIs ---")
    for uri, count in uri_counts.most_common(10):
        lines.append(f"  {count:>4}x  {uri}")

    lines.append("")
    lines.append("--- Output Files ---")
    lines.append(f"  Summary report:  {OUT_DIR / 'attack-summary.txt'}")
    lines.append(f"  Raw evidence:    {jsonl_path}")
    lines.append(f"  Timeline CSV:    {csv_path}")

    summary_text = "\n".join(lines) + "\n"
    summary_path = OUT_DIR / "attack-summary.txt"
    summary_path.write_text(summary_text, encoding="utf-8")

    print(summary_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
