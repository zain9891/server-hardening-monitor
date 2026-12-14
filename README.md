# Automated Server Hardening & Log Monitoring Suite

An automated Ubuntu Linux security baseline and NGINX log-monitoring pipeline built with Bash, Python, systemd, NGINX, and Git.

## Architecture

- scripts/harden_and_setup.sh -> Configures UFW firewall, disables direct root SSH login, and sets up NGINX.
- /var/log/nginx/access.log -> NGINX records HTTP visitor traffic.
- scripts/analyze_logs.py -> Parses NGINX access logs into JSON summaries under reports/.
- systemd/log-monitor.timer & log-monitor.service -> Runs scripts/run_daily_report.sh daily and pushes JSON reports to GitHub.

## Quick Start

1. Harden the server and configure NGINX:
   sudo ./scripts/harden_and_setup.sh

2. Generate an on-demand traffic summary:
   python3 scripts/analyze_logs.py

3. Install and enable the daily systemd timer:
   sudo cp systemd/log-monitor.service systemd/log-monitor.timer /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now log-monitor.timer
