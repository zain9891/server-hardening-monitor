# Automated Server Hardening & Log Monitoring Suite

An automated Linux security baseline and log-reporting pipeline built with Bash, Python, systemd, NGINX, and Git.

## Features
- **Idempotent Server Hardening:** Configures UFW firewall rules, disables root SSH login, and deploys NGINX safely across repeated runs.
- **Log Analytics:** Parses NGINX access logs into structured JSON summaries (status codes, top IPs, top requested endpoints).
- **Automated Reporting:** Scheduled via `systemd` timers to generate and push daily health reports to Git.
