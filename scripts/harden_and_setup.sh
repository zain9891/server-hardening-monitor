#!/usr/bin/env bash
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: Please run as root or with sudo (e.g., sudo ./scripts/harden_and_setup.sh)"
  exit 1
fi

echo "[1/4] Updating package index and installing UFW + NGINX..."
apt-get update -y
DEBIAN_FRONTEND=noninteractive apt-get install -y ufw nginx

echo "[2/4] Configuring UFW firewall rules idempotently..."
ufw allow OpenSSH >/dev/null
ufw allow 'Nginx Full' >/dev/null

if ! ufw status | grep -q "Status: active"; then
  ufw --force enable
fi

echo "[3/4] Disabling direct root SSH login..."
SSHD_CONFIG="/etc/ssh/sshd_config"
cp -n "$SSHD_CONFIG" "${SSHD_CONFIG}.bak"

TARGET_SSH_FILE="$SSHD_CONFIG"
if grep -rq "^PermitRootLogin" /etc/ssh/sshd_config.d/ 2>/dev/null; then
  TARGET_SSH_FILE=$(grep -rl "^PermitRootLogin" /etc/ssh/sshd_config.d/ | head -n 1)
fi

if grep -qE "^#?PermitRootLogin" "$TARGET_SSH_FILE"; then
  sed -i -E "s/^#?PermitRootLogin.*/PermitRootLogin no/" "$TARGET_SSH_FILE"
else
  echo "PermitRootLogin no" >> "$TARGET_SSH_FILE"
fi

sshd -t
systemctl reload ssh || systemctl reload sshd

echo "[4/4] Enabling and starting NGINX..."
systemctl enable --now nginx

echo "Server hardening and NGINX setup complete."
