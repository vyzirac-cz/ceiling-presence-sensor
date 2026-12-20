#!/usr/bin/env bash
# Build, sign (Secure Boot V2 ECDSA-P256), and optionally flash ESP32-C6 firmware.
# NEVER commit secure_boot_signing_key.pem to git!
#
# Usage:
#   ./scripts/sign_and_flash.sh keygen          # Generate local ECDSA-P256 signing key
#   ./scripts/sign_and_flash.sh sign            # Build Rust ELF -> ESP-IDF image -> sign v2
#   ./scripts/sign_and_flash.sh flash /dev/ttyACM0
#
# WARNING: Enabling Secure Boot V2 / Flash Encryption burns OTP eFuse bits on ESP32-C6
# and is IRREVERSIBLE. Test unsigned/signed boot first before burning eFuses.

set -euo pipefail
cd "$(dirname "$0")/.."

KEY_FILE="${SIGNING_KEY:-secure_boot_signing_key.pem}"
ELF="target/riscv32imac-unknown-none-elf/release/loxone-presence-sensor"
RAW_BIN="target/firmware-unsigned.bin"
SIGNED_BIN="target/firmware-signed.bin"

case "${1:-sign}" in
  keygen)
    if [[ -f "$KEY_FILE" ]]; then
      echo "Refusing to overwrite existing key: $KEY_FILE" >&2
      exit 1
    fi
    espsecure.py generate_signing_key --version 2 --scheme ecdsa256 "$KEY_FILE"
    chmod 600 "$KEY_FILE"
    echo "Generated ECDSA-P256 Secure Boot V2 key: $KEY_FILE (keep offline, never commit!)"
    ;;
  sign)
    [[ -f "$KEY_FILE" ]] || { echo "Missing $KEY_FILE — run '$0 keygen' first." >&2; exit 1; }
    cargo build --release
    espflash save-image --chip esp32c6 --partition-table partitions.csv "$ELF" "$RAW_BIN"
    espsecure.py sign_data --version 2 --keyfile "$KEY_FILE" --output "$SIGNED_BIN" "$RAW_BIN"
    espsecure.py verify_signature --version 2 --keyfile "$KEY_FILE" "$SIGNED_BIN"
    echo "Signed image ready: $SIGNED_BIN"
    ;;
  flash)
    PORT="${2:-/dev/ttyACM0}"
    [[ -f "$SIGNED_BIN" ]] || { echo "Missing $SIGNED_BIN — run '$0 sign' first." >&2; exit 1; }
    esptool.py --chip esp32c6 --port "$PORT" write_flash 0x20000 "$SIGNED_BIN"
    ;;
  *)
    echo "Usage: $0 {keygen|sign|flash [port]}" >&2
    exit 1
    ;;
esac
