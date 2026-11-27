#!/bin/sh
# RF5 WolfLab - on-device setup for the WiFi Pineapple Mark VII.
# Run this ON the Pineapple after copying the whole `pineapple/` folder to
# /root/wolflab/ (see README). It links the Evil Portal into /root/portals/ and
# prepares the shared store.
#
#   scp -r pineapple root@172.16.42.1:/root/wolflab   # from your laptop
#   ssh root@172.16.42.1 'sh /root/wolflab/bin/deploy.sh'

set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORTALS="/root/portals"

echo "[*] WolfLab root: ${ROOT}"
mkdir -p /tmp/wolflab
mkdir -p "${PORTALS}"

# Copy (not symlink) the portal so the Evil Portal module sees a real folder.
rm -rf "${PORTALS}/WolfLab"
cp -r "${ROOT}/portals/WolfLab" "${PORTALS}/WolfLab"
# Remove any stray enable/disable markers that block activation.
rm -f "${PORTALS}/WolfLab/enable" "${PORTALS}/WolfLab/disable"

chmod +x "${ROOT}/bin/"*.sh 2>/dev/null || true

echo "[OK] Portal copiado a ${PORTALS}/WolfLab"
echo
echo "Siguiente:"
echo "  1) Abri el modulo Evil Portal en la UI de la Pineapple y activa 'WolfLab'."
echo "  2) Levanta PineAP / un AP abierto con el SSID del ejercicio."
echo "  3) sh ${ROOT}/bin/start-wall.sh        # mural en :8080"
echo "  4) (opcional) sh ${ROOT}/bin/start-sniffer.sh br-lan   # sniff HTTP real"
echo
echo "Verifica en la placa el API del modulo (clase base Portal / handleAuthorization)."
echo "Si el portal no activa, usa el flujo capture.php (no depende del modulo)."
