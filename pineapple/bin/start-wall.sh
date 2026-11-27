#!/bin/sh
# RF5 WolfLab - start the Wall of Sheep web server on the WiFi Pineapple MK7.
# Serves pineapple/wall/ (index.html + api.php) with PHP's built-in server so a
# laptop/projector can open it. Run on the Pineapple as root.
#
#   sh /root/wolflab/bin/start-wall.sh           # listens on 0.0.0.0:8080
#   WOLF_SSID="Nivel 3 Claro Abierto" sh ...      # label shown on the Wall
#   WOLF_OP_KEY="secreto" sh ...                   # enables ?key= operator view
#
# Then open from a machine on the Pineapple's network:
#   http://172.16.42.1:8080/            (public Wall, passwords masked)
#   http://172.16.42.1:8080/?key=secreto (operator view: hostname, MAC, UA)

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${WOLF_PORT:-8080}"
export WOLF_SSID WOLF_OP_KEY

command -v php >/dev/null 2>&1 || { echo "Falta php. Instala: opkg update && opkg install php8-cli php8-mod-json"; exit 1; }
mkdir -p /tmp/wolflab
echo "[*] WolfLab Wall en http://0.0.0.0:${PORT}/  (Ctrl+C para detener)"
exec php -S "0.0.0.0:${PORT}" -t "${ROOT}/wall"
