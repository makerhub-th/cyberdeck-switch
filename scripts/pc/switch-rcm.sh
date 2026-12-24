#!/bin/bash
# Send Hekate to a Switch in RCM mode. Usage: bash switch-rcm.sh /path/to/hekate_ctcaer_X.X.X.bin
# Needs: git, python3-usb. Clones fusee-launcher next to this script on first run.
set -e
BIN=$(realpath "${1:?usage: $0 hekate_ctcaer_X.X.X.bin}"); [ -f "$BIN" ] || { echo "not found: $BIN"; exit 1; }
F="$(cd "$(dirname "$0")" && pwd)/fusee-launcher"
[ -d "$F" ] || git clone https://github.com/Smeat/fusee-launcher "$F"
sed -i 's/tostring()/tobytes()/' "$F/fusee-launcher.py"   # Python 3.9+
echo "รอ Switch โหมด RCM: ปิดสนิท เสียบ jig กด Vol+ ค้าง แล้วกด Power"
for i in $(seq 120); do lsusb | grep -q 0955:7321 && break; sleep 1; done
lsusb | grep 0955:7321 || { echo "ไม่เจอ RCM ใน 2 นาที"; exit 1; }
echo "ถ้าขึ้น Operation timed out: กด Power ค้าง 12 วินาที แล้วเข้า RCM ใหม่ก่อนรันซ้ำ"
sudo python3 "$F/fusee-launcher.py" --relocator "$F/intermezzo.bin" "$BIN"
