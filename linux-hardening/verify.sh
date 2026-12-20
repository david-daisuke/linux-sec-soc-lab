#!/usr/bin/env bash
# Read-only verification script for Linux hardening baseline.

set -euo pipefail

PASS=0
WARN=0

check_pass() {
  echo "[PASS] $1"
  PASS=$((PASS + 1))
}

check_warn() {
  echo "[WARN] $1"
  WARN=$((WARN + 1))
}

echo "=== Linux Hardening Verification ==="

# SSH root login & password auth
if command -v sshd >/dev/null 2>&1; then
  SSHD_CFG="$(sshd -T 2>/dev/null || true)"
  if echo "${SSHD_CFG}" | grep -qi "^permitrootlogin no"; then
    check_pass "SSH PermitRootLogin is disabled"
  else
    check_warn "SSH PermitRootLogin is not set to 'no'"
  fi
  if echo "${SSHD_CFG}" | grep -qi "^passwordauthentication no"; then
    check_pass "SSH PasswordAuthentication is disabled"
  else
    check_warn "SSH PasswordAuthentication is not set to 'no'"
  fi
else
  check_warn "sshd command not found (skipped SSH checks)"
fi

# UFW status
if command -v ufw >/dev/null 2>&1; then
  if ufw status 2>/dev/null | grep -qi "Status: active"; then
    check_pass "UFW firewall is active"
  else
    check_warn "UFW firewall is inactive"
  fi
else
  check_warn "ufw command not found (skipped firewall check)"
fi

# fail2ban status
if command -v fail2ban-client >/dev/null 2>&1; then
  if fail2ban-client status sshd >/dev/null 2>&1; then
    check_pass "fail2ban sshd jail is active"
  else
    check_warn "fail2ban sshd jail is not active"
  fi
else
  check_warn "fail2ban-client not found (skipped fail2ban check)"
fi

# auditd status
if command -v auditctl >/dev/null 2>&1; then
  if auditctl -l 2>/dev/null | grep -q "identity_changes"; then
    check_pass "auditd identity_changes rule is loaded"
  else
    check_warn "auditd identity_changes rule is missing"
  fi
else
  check_warn "auditctl not found (skipped auditd check)"
fi

echo "=== Summary: ${PASS} PASS, ${WARN} WARN ==="
