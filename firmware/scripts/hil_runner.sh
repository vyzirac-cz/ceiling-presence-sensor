#!/usr/bin/env bash
# Factory 30s HIL self-test runner via probe-rs over ESP32-C6 USB Serial/JTAG (Spec Phase 2.2)
set -euo pipefail

SERIAL="${1:-unknown}"
LOG_DIR="${2:-hil_logs}"
ELF="${ELF:-target/riscv32imac-unknown-none-elf/release/loxone-presence-sensor}"
TIMEOUT_S="${TIMEOUT_S:-30}"

mkdir -p "$LOG_DIR"
TS="$(date -u +%Y%m%dT%H%M%SZ)"
LOG_FILE="${LOG_DIR}/hil_${SERIAL}_${TS}.log"

if ! command -v probe-rs >/dev/null 2>&1; then
  echo "[BLOCKED] probe-rs not installed. Install with: cargo install probe-rs-tools" >&2
  exit 2
fi

if [[ ! -f "$ELF" ]]; then
  echo "[BLOCKED] Firmware ELF not found: $ELF (build first with cargo build --release)" >&2
  exit 2
fi

echo "[*] Running ${TIMEOUT_S}s HIL self-test for serial=${SERIAL} -> ${LOG_FILE}"
set +e
timeout "${TIMEOUT_S}" probe-rs run --chip esp32c6 "$ELF" | tee "$LOG_FILE"
RC=${PIPESTATUS[0]}
set -e

if [[ $RC -eq 0 ]] && grep -q "HIL_RESULT=PASS" "$LOG_FILE"; then
  echo "[PASS] serial=${SERIAL} (${LOG_FILE})"
  exit 0
else
  echo "[FAIL] serial=${SERIAL} rc=${RC} (${LOG_FILE})"
  exit 1
fi
