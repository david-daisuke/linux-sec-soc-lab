#!/usr/bin/env bash
# Baseline Linux server hardening script (Ubuntu/Debian).
# Defaults to dry-run mode for safety. Use --apply as root to make changes.

set -euo pipefail

MODE="dry-run"
if [[ "${1:-}" == "--apply" ]]; then
  MODE="apply"
elif [[ -n "${1:-}" && "${1:-}" != "--dry-run" ]]; then
  echo "Usage: $0 [--dry-run|--apply]" >&2
  exit 1
fi

run_cmd() {
  if [[ "$MODE" == "dry-run" ]]; then
    echo "[DRY-RUN] $*"
  else
    echo "[APPLY]   $*"
    eval "$@"
  fi
}

if [[ "$MODE" == "apply" && "${EUID:-$(id -u)}" -ne 0 ]]; then
  echo "Error: --apply requires root privileges." >&2
  exit 1
fi

echo "=== Linux Hardening Baseline (mode: ${MODE}) ==="

# 1. Harden SSH daemon via drop-in config
SSHD_DROPIN="/etc/ssh/sshd_config.d/99-hardening.conf"
if [[ "$MODE" == "dry-run" ]]; then
  echo "[DRY-RUN] Would write hardened SSH settings to ${SSHD_DROPIN}"
else
  cat <<'EOF' > "${SSHD_DROPIN}"
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
X11Forwarding no
AllowTcpForwarding no
ClientAliveInterval 300
ClientAliveCountMax 2
EOF
  sshd -t
  systemctl reload ssh || systemctl reload sshd
fi

# 2. Configure UFW default-deny firewall
run_cmd "ufw default deny incoming"
run_cmd "ufw default allow outgoing"
run_cmd "ufw allow 22/tcp comment 'SSH'"
run_cmd "ufw allow 80/tcp comment 'HTTP'"
run_cmd "ufw allow 443/tcp comment 'HTTPS'"
run_cmd "ufw --force enable"

# 3. Enable fail2ban SSH jail
F2B_JAIL="/etc/fail2ban/jail.d/sshd-local.conf"
if [[ "$MODE" == "dry-run" ]]; then
  echo "[DRY-RUN] Would configure fail2ban SSH jail at ${F2B_JAIL}"
else
  cat <<'EOF' > "${F2B_JAIL}"
[sshd]
enabled = true
maxretry = 5
findtime = 10m
bantime = 1h
EOF
  systemctl enable --now fail2ban
  fail2ban-client reload || true
fi

# 4. Enable auditd basic security rules
AUDIT_RULES="/etc/audit/rules.d/99-soc-baseline.rules"
if [[ "$MODE" == "dry-run" ]]; then
  echo "[DRY-RUN] Would write auditd baseline rules to ${AUDIT_RULES}"
else
  cat <<'EOF' > "${AUDIT_RULES}"
-w /etc/passwd -p wa -k identity_changes
-w /etc/shadow -p wa -k identity_changes
-w /etc/ssh/sshd_config -p wa -k sshd_config_changes
-w /etc/sudoers -p wa -k sudoers_changes
EOF
  systemctl enable --now auditd
  augenrules --load || true
fi

echo "=== Completed (${MODE}) ==="
