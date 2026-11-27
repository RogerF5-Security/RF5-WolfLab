#!/bin/sh
# RF5 WolfLab - start the passive cleartext-HTTP credential sniffer.
# AUTHORIZED, controlled environments only. Run on the Pineapple as root.
#
#   sh /root/wolflab/bin/start-sniffer.sh [iface]   # default iface: br-lan
#
# Requires tcpdump and python3: opkg update && opkg install tcpdump python3-light
# Pick the interface that faces the CLIENTS (br-lan on many MK7 setups; confirm
# with `ifconfig` / `ip a` and `tcpdump -D`).

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IFACE="${1:-br-lan}"

command -v tcpdump >/dev/null 2>&1 || { echo "Falta tcpdump: opkg install tcpdump"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "Falta python3: opkg install python3-light"; exit 1; }
mkdir -p /tmp/wolflab
echo "[*] WolfLab sniffer en ${IFACE} (solo HTTP sin cifrar). Ctrl+C para detener."
exec python3 "${ROOT}/sniffer/wolf-sniff.py" -i "${IFACE}"
