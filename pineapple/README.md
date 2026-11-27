# RF5 WolfLab · Edición WiFi Pineapple Mark VII

Wall of Sheep estilo DEFCON para la **WiFi Pineapple Mark VII**. A diferencia del
ESP32 (AP aislado, sin Internet), la Piña enruta tráfico real, así que suma:

- **Captura por portal cautivo** (Evil Portal): usuario + contraseña por HTTP.
- **Captura pasiva real** (sniffer): credenciales en claro del tráfico HTTP que
  los clientes envían a sitios reales mientras navegan con Internet de la Piña.
- **MAC + hostname reales** directo de los leases de `dnsmasq` (sin el sniffing
  NetBIOS/mDNS que el ESP32 necesita).
- **Wall of Sheep** proyectable, en vivo, con contraseñas enmascaradas.

> ⚠️ **Uso autorizado únicamente**, en entornos controlados y con los
> participantes informados. Indicá que es un ejercicio y que cambien cualquier
> contraseña real ingresada. Esto **no** descifra HTTPS/TLS — esa es la lección.

> 🧪 **Estado: construido, NO probado en la Piña** (se prueba con el hardware).
> El front-end del mural se verificó con datos simulados. El API del módulo Evil
> Portal y las herramientas del dispositivo (php/tcpdump) se verifican en placa.

## Estructura

| Ruta | Qué es |
| --- | --- |
| `lib/sheep.php` | Librería compartida: leases → MAC/hostname, máscara, parseo UA, store JSONL. |
| `portals/WolfLab/` | Evil Portal: `index.php` (login), `capture.php` (captura+educativa), `WolfLab.php` (handler opcional del módulo), `helper.php`, `WolfLab.ep`, `assets/`. |
| `wall/` | Wall of Sheep: `index.html`, `wall.js`, `style.css`, `api.php` (datos, password enmascarado). |
| `sniffer/` | `wolf-sniff.py` (sniffer HTTP con tcpdump) y `wolf-sheep.cap` (caplet bettercap). |
| `bin/` | `deploy.sh`, `start-wall.sh`, `start-sniffer.sh`. |

Store compartido: `/tmp/wolflab/sheep.jsonl` (tmpfs, se borra al reiniciar; movelo
a `/root/` si querés persistencia). El password completo, MAC, hostname y
User-Agent **solo** viven ahí; el mural público nunca los sirve en claro.

## Despliegue (resumen para mañana)

```sh
# 1) Desde tu laptop, copiá el paquete a la Piña
scp -r pineapple root@172.16.42.1:/root/wolflab

# 2) En la Piña, preparación
ssh root@172.16.42.1
sh /root/wolflab/bin/deploy.sh

# 3) Dependencias (si faltan)
opkg update
opkg install php8-cli php8-mod-json tcpdump python3-light

# 4) Activá el portal
#    UI de la Pineapple → módulo Evil Portal → activar "WolfLab"
#    Levantá PineAP / AP abierto con el SSID del ejercicio.

# 5) Mural (proyectá esto)
WOLF_SSID="Nivel 3 Claro Abierto" sh /root/wolflab/bin/start-wall.sh
#    Abrí http://172.16.42.1:8080/   (laptop en la red de la Piña)

# 6) (opcional, captura real) sniffer de HTTP en claro
sh /root/wolflab/bin/start-sniffer.sh br-lan
```

### Vista operador (privada)
El mural público enmascara contraseñas y no muestra MAC/hostname/UA. Para la vista
completa en TU pantalla:

```sh
WOLF_OP_KEY="unsecreto" sh /root/wolflab/bin/start-wall.sh
# http://172.16.42.1:8080/?key=unsecreto   → agrega hostname, MAC, UA
```

## Dos caminos de captura por portal

1. **`capture.php` (recomendado, robusto):** el `index.php` postea a `capture.php`,
   que registra y muestra la página educativa. **No depende** del API del módulo
   Evil Portal. Úsalo si querés el clásico "login → mural" sin dar Internet.
2. **`WolfLab.php` (módulo, con Internet):** para que el módulo autorice al cliente
   y le dé salida a Internet tras loguearse (y así el sniffer vea su navegación).
   Requiere verificar en la placa la clase base `Portal` y `handleAuthorization`
   de tu versión del módulo, y apuntar el form de `index.php` al módulo. Si no
   activa, volvé al camino 1.

## El punto fuerte DEFCON: HTTP vs HTTPS en vivo

El sniffer solo ve **HTTP sin cifrar**. Ese contraste es la mejor demo:

1. Con un equipo conectado y con Internet, abrí un sitio **HTTP** de laboratorio
   (o uno legacy sin TLS) y logueate → aparece en el mural como `SNIFFED · HTTP`.
2. Repetí el login en un sitio **HTTPS** → el sniffer **no ve nada**.
3. Mensaje: "lo único que te protegió fue TLS".

> Realidad 2026: casi todo es HTTPS/HSTS, así que el sniffer capturará **poco** de
> tráfico ajeno real. Por eso el **Evil Portal** (captura garantizada) + un **sitio
> HTTP de laboratorio propio** dan una demo que siempre funciona. No dependas de
> que una víctima entre casualmente a un sitio HTTP legacy.

## Limpiar entre demos

```sh
rm -f /tmp/wolflab/sheep.jsonl /tmp/wolflab/seq
```

## A verificar en la placa (mañana)

- [ ] Versión del módulo Evil Portal y formato de portal (clase base / método de autorización).
- [ ] `php` disponible (`opkg install php8-cli php8-mod-json`) para el mural y el portal.
- [ ] `tcpdump` + `python3` para el sniffer; interfaz correcta de clientes (`tcpdump -D`, `ip a`).
- [ ] Formato de `/tmp/dhcp.leases` (columna MAC/IP/hostname) con un cliente conectado.
- [ ] Captura real del sniffer sobre un login HTTP de prueba.
