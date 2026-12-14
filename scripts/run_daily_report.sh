#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="/home/zainul/server-hardening-monitor"
cd "$REPO_DIR"

echo "[1/3] Running NGINX log analyzer..."
/usr/bin/python3 "$REPO_DIR/scripts/analyze_logs.py"

echo "[2/3] Checking for updated reports..."
git add reports/

if git diff --cached --quiet; then
  echo "No new report changes to commit."
  exit 0
fi

REPORT_DATE=$(date -u +"%Y-%m-%d")
git commit -m "chore(report): daily nginx traffic summary for ${REPORT_DATE}"

echo "[3/3] Pushing report to GitHub..."
git push origin main
echo "Daily health report pushed successfully."
