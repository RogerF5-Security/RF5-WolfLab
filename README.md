# RF5 WolfLab

![WolfLab: el lobo detras del muro](host/web/wolf-wall.png)

**Un SSID conocido no demuestra quien esta detras.** WolfLab convierte un ESP32-C3 SuperMini en un punto de acceso con portal cautivo y un mural estilo *Wall of Sheep* (DEFCON) que demuestra, en vivo y en entornos autorizados, por que una web sin HTTPS expone las credenciales.

Autor: Roger F5. Interfaz en espanol. Funciona localmente; la placa no ofrece acceso a Internet.

> **Uso autorizado.** Herramienta para campanas de concientizacion autorizadas y entornos controlados. Avisa a los participantes que es un ejercicio e indicales cambiar cualquier contrasena real que hayan ingresado.

## Modos del portal

El operador elige el modo por campana desde el panel (se guarda en la placa):

- **Captura de credenciales (Wall of Sheep).** El portal pide usuario y contrasena por HTTP sin cifrar. Al enviar, el mural muestra la oveja, el usuario en claro y la contrasena **enmascarada** (solo la primera letra; estilo DEFCON), y luego aparece una pagina que explica la leccion: eso viajo en texto plano y por eso se necesita TLS/SSL. El panel local del operador puede revelar la contrasena completa.
- **Concientizacion (sin contrasena).** Comportamiento clasico: el portal solo pide un codigo de campana o IMB, nunca una contrasena. El mural muestra solo alias.

En ambos modos la placa no da salida a Internet y no intercepta trafico externo: sirve su propio portal HTTP.

## Version incluida

- Panel **1.3.0**: captura de credenciales, mural con usuario + contrasena enmascarada + perfil del dispositivo, y modo concientizacion.
- Firmware **1.3.0**: portal de login con captura, pagina educativa reforzada, huella de dispositivo (MAC, randomizacion, RSSI, User-Agent, idioma) y captura oportunista de hostname (NetBIOS/mDNS).
- Carcasa **Wolf Vent v1**: base y tapa con silueta de lobo, ventilacion y fuentes parametricas.

El firmware 1.3.0 cambia el comportamiento del portal, por lo que **requiere reflashear** una placa que tenga 1.0.x/1.1.0/1.2.0. Usa `INSTALAR_FIRMWARE.cmd` (los binarios ya estan en `dist/`).

## Huella de dispositivo (perfilado pasivo)

Al conectarse y enviar el formulario, la placa tambien registra, sin pedir nada mas:

- **MAC de la estacion** y si es **aleatoria** (iOS/Android/Windows randomizan por SSID; sirve como pseudo-identificador por sesion, no como identidad persistente).
- **RSSI** (proximidad aproximada).
- **User-Agent** → tipo de equipo (**PC / celular / tablet**), **SO** y **navegador**.
- **Idioma** declarado por el navegador (`Accept-Language`).
- **Hostname del equipo** (oportunista): el dispositivo escucha los *broadcasts* que muchos equipos emiten al conectarse — **NetBIOS** (nombre de PC Windows) y **mDNS** (`hostname.local` de Apple/Android) — sin modo promiscuo. Depende de que el cliente los emita; no siempre aparece. Es el dato mas identificatorio (ej. `iPhone-de-Ana`, `DESKTOP-4F8A2C`), por eso va **solo al panel/archivo del operador, nunca al mural**.

El mural publico muestra solo una etiqueta gruesa (ej. `Celular · iOS · es-GT`). La **MAC, el User-Agent y el hostname completos** no salen del host: quedan en el archivo privado local y solo se ven en el panel del operador. La placa no intercepta trafico externo ni HTTPS.

## Retomar en otra PC

Requiere Python 3.10 o posterior disponible como `python`. Git solo se necesita para clonar; tambien puedes descargar el ZIP desde GitHub.

```powershell
git clone https://github.com/RogerF5-Security/RF5-WolfLab.git
cd RF5-WolfLab
.\DEMO.cmd
```

Para usar la placa conectada por USB, cierra la demo y abre `ABRIR_PANEL.cmd`. Los lanzadores instalan las dependencias Python si faltan. El firmware 1.2.0 requiere reflashear la placa (incluso si ya tenia 1.0.x/1.1.0) con `INSTALAR_FIRMWARE.cmd`; los binarios ya estan incluidos en `dist/`. Si prefieres compilar tu mismo, usa `COMPILAR.cmd`.

El STL listo para abrir en Bambu Studio esta en **[case/case.stl](case/case.stl)**. El codigo fuente completo y la guia de impresion estan en `case/`.

## Uso rapido en Windows

1. Cierra la consola anterior del panel.
2. Abre `ABRIR_PANEL.cmd` dentro de esta carpeta. Si hay varias placas: `ABRIR_PANEL.cmd --port COM6`.
3. Abre http://127.0.0.1:8765/ y configura SSID, campana, ubicacion y duracion.
4. Abre **Abrir mural** y pulsa F11 para presentarlo.
5. Conecta un telefono a la red de la placa; si el portal no abre solo, visita http://192.168.4.1/.
6. Usa **Preparar otra demo** para repetir con el mismo telefono. Reinicia el AP y las sesiones, conserva registros y escenario, y desconecta momentaneamente a todas las estaciones.

`DEMO.cmd` permite revisar el panel con datos ficticios y sin radio. El indicador DEMO se muestra explicitamente.

Para una placa nueva usa `INSTALAR_FIRMWARE.cmd`. El instalador identifica ESP32-C3, confirma 4 MB y exige respaldo completo con SHA-256 antes de escribir. No uses otros modelos de placa.

## Que se observa

| Dato | Significado |
| --- | --- |
| Asociaciones Wi-Fi | Conexiones y reconexiones de dispositivos; no personas unicas. |
| Sesiones del portal | Aperturas del portal, incluidas posibles aperturas automaticas. |
| Credenciales capturadas | En modo login: usuario y contrasena enviados al portal HTTP. Declarados por el visitante, no verificados. |
| Perfil del dispositivo | MAC (y si es aleatoria), RSSI, tipo de equipo / SO / navegador (del User-Agent), idioma y hostname (NetBIOS/mDNS, oportunista). |
| Mural | Alias Oveja; en modo login tambien usuario en claro, contrasena **enmascarada** y etiqueta gruesa del dispositivo (sin MAC, UA ni hostname). |
| Archivo privado | Usuario, contrasena, MAC, User-Agent, idioma, hostname, escenario y marca temporal de cada envio, solo para el operador local. |

El firmware 1.2.0 captura lo que el visitante escribe en su propio portal HTTP (usuario, contrasena, campos del formulario) y la huella de red/navegador de su propia conexion al portal (MAC, RSSI, User-Agent, idioma). **No** intercepta trafico externo ni HTTPS, no da salida a Internet, no registra historial de navegacion ajeno. La MAC suele estar randomizada y el User-Agent no revela el modelo exacto; sirven para perfilar el equipo, no para identificar a una persona.

El mural publico **nunca** muestra la contrasena completa: solo la primera letra y el resto enmascarado. La contrasena completa queda en el archivo privado local (SQLite en `private/`, permisos restringidos, retencion configurable) y solo se revela desde el panel del operador en localhost. Usa el modo login unicamente en campanas autorizadas; en el modo concientizacion el portal no pide contrasenas.

## Carcasa para imprimir

![Carcasa: vista explosionada calculada desde los STL](case/case_exploded.png)

Abre `case/case.stl` en Bambu Studio: contiene base y tapa separadas, ya orientadas para imprimir. Consulta [la guia de impresion](case/README.md).

## Estructura

| Ruta | Contenido |
| --- | --- |
| `host/` | Panel USB, servidor local y recursos del mural. |
| `src/` | Firmware Arduino del ESP32-C3. |
| `dist/` | Binarios 1.0.2 y manifest SHA-256. |
| `case/` | STL, fuentes, vistas y validacion geometrica. |
| `pineapple/` | Edición WiFi Pineapple Mark VII (Evil Portal + sniffer HTTP + Wall). Ver [pineapple/README.md](pineapple/README.md). |
| `tests/` | Pruebas de API, privacidad y protocolo serie. |
| `tools/` | Instalador seguro y preparacion de firmware. |
| `private/` | SQLite local; excluida de Git y del paquete publico. |
| `backups/` | Respaldos de flash y migracion; excluidos de Git y del paquete publico. |

Las dependencias cacheadas de compilacion, cuando estan disponibles, quedan en `.local-tools/`, tambien excluidas de Git. `COMPILAR.cmd` las reutiliza; de otro modo requiere PlatformIO Core instalado.

## Desarrollo y verificacion

```powershell
python -m unittest discover -s tests -v
node --check host/web/app.js
node --check host/web/wall.js
```

Para regenerar los STL, instala las dependencias de desarrollo y ejecuta `python case/generate_case.py`. `wolf_case.scad` permite exportar una geometria CAD continua con OpenSCAD. Los STL incluidos usan una malla de fabricacion de 0.2 mm. La guia detalla los limites de validacion.

Antes de publicar el repositorio revisa `git status`: nunca incluyas `private`, `backups`, exportaciones, caches o datos de empleados. El paquete distribuible los excluye.
