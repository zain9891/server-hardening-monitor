#!/usr/bin/env python3
"""Parse NGINX access logs and output a structured JSON traffic summary."""

import json
import os
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path(os.environ.get("NGINX_LOG_PATH", "/var/log/nginx/access.log"))
REPORT_DIR = Path(__file__).resolve().parent.parent / "reports"

LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>[^"]+)" '
    r'(?P<status>\d{3}) (?P<bytes>\S+)'
)


def parse_logs(log_path: Path) -> dict:
    total_requests = 0
    unparsed_lines = 0
    total_bytes = 0
    ip_counts = Counter()
    path_counts = Counter()
    status_counts = Counter()
    method_counts = Counter()

    if not log_path.exists():
        raise FileNotFoundError(f"NGINX access log not found at {log_path}")

    with log_path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            match = LOG_PATTERN.match(line)
            if not match:
                unparsed_lines += 1
                continue

            total_requests += 1
            data = match.groupdict()
            ip_counts[data["ip"]] += 1
            path_counts[data["path"]] += 1
            status_counts[data["status"]] += 1
            method_counts[data["method"]] += 1

            if data["bytes"].isdigit():
                total_bytes += int(data["bytes"])

    error_4xx = sum(count for code, count in status_counts.items() if code.startswith("4"))
    error_5xx = sum(count for code, count in status_counts.items() if code.startswith("5"))

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "log_source": str(log_path),
        "summary": {
            "total_requests": total_requests,
            "total_bytes_sent": total_bytes,
            "unique_ips": len(ip_counts),
            "client_errors_4xx": error_4xx,
            "server_errors_5xx": error_5xx,
            "unparsed_lines": unparsed_lines,
        },
        "http_methods": dict(method_counts),
        "status_codes": dict(sorted(status_counts.items())),
        "top_5_ips": [{"ip": ip, "requests": count} for ip, count in ip_counts.most_common(5)],
        "top_5_paths": [{"path": path, "requests": count} for path, count in path_counts.most_common(5)],
    }


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report = parse_logs(LOG_FILE)

    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    daily_file = REPORT_DIR / f"traffic-summary-{date_str}.json"
    latest_file = REPORT_DIR / "latest-summary.json"

    payload = json.dumps(report, indent=2)
    daily_file.write_text(payload + "\n", encoding="utf-8")
    latest_file.write_text(payload + "\n", encoding="utf-8")

    print(f"Report written to {daily_file} and {latest_file}")


if __name__ == "__main__":
    main()
