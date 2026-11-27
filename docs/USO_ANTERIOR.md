# RF5 WolfLab C3 - panel 1.0.3 / firmware 1.0.2

> Actualizacion del panel: nuevo boton Preparar otra demo. Usa el firmware 1.0.2 existente; no requiere recompilar ni flashear. Cierra la consola anterior del panel, vuelve a abrir ABRIR_PANEL.cmd y recarga el navegador con Ctrl+F5. La imagen ESP32-C3 incluida conserva sus hashes verificados.

Portal autónomo de concientización inalámbrica y mural anónimo con temática de
lobo y ovejas. Cambiá el SSID desde el panel USB, guardalo y después usá la placa
con un cargador o power bank. No requiere módulos adicionales.

## Inicio rápido en Windows

1. Extraé el ZIP completo en `C:\Users\R0G3R\Documents\Tools\ESP32`.
2. Abrí **`DEMO.cmd`** para revisar el panel y mural con datos ficticios, sin radio.
3. Cerrá el panel, monitores serie y sesiones Web Serial que usen la placa.
4. Ejecutá **`INSTALAR_FIRMWARE.cmd`**. Identifica el chip ESP32-C3, confirma
   al menos 4 MB de flash y guarda un respaldo completo con SHA-256 antes de escribir.
   Si falla la identificación o el respaldo, se detiene sin iniciar la escritura.
5. Abrí **`ABRIR_PANEL.cmd`**: <http://127.0.0.1:8765/>.
6. Elegí plantilla o cambiá SSID, campaña, ubicación y duración. Pulsá
   **Guardar y activar**. La configuración queda en la NVS, sin recompilar.
7. Conectá tu teléfono al SSID elegido. Si no aparece el portal, abrí
   <http://192.168.4.1/>. Probá con un alias y `TEST-001`.
8. Abrí **Abrir mural**, mové la pestaña al proyector y usá F11.

Requiere Python 3.10 o posterior disponible como `python`. El panel USB instala
`pyserial` si falta y el instalador instala `esptool` si falta. Esa preparación
inicial requiere Internet; la campaña funciona sin Internet. La demo solo usa
la biblioteca estándar de Python. No hace falta PlatformIO para instalar los
binarios incluidos; sí para recompilar.

Si hay más de una placa:

```powershell
.\INSTALAR_FIRMWARE.cmd --port COM6
.\ABRIR_PANEL.cmd --port COM6
```

El VID/PID Espressif no confirma por sí solo el modelo. El instalador fuerza
`--chip esp32c3`, por lo que esptool rechaza otra familia antes de escribir.
Consultá `VALIDACION.json` para distinguir las pruebas ejecutadas de las pendientes.

## SSID y escenarios

- Nombre Wi-Fi: 1 a 32 **bytes UTF-8**. El panel muestra el contador real.
- Título, campaña y ubicación: hasta 64 bytes UTF-8 cada uno.
- Duración: 1 a 240 minutos; canal: 1 a 11 en 2,4 GHz.
- Tres plantillas editables en `scenarios.json`.
- Guardar un escenario reinicia el AP y desconecta a sus estaciones actuales.
- Los registros conservan el escenario de su recepción aunque después lo cambies.
- Al dar energía, arranca con el último escenario válido. Predeterminado:
  `WiFi Gratis`, 15 minutos, canal 6, identificador de campaña.
- Al vencer el tiempo, se pausa. Reiniciar inicia otra ejecución con la misma configuración.
- BOOT durante 3 segundos, **con el firmware ya ejecutándose**, detiene la radio.
- LED GPIO8 activo bajo: destello breve cada 2 segundos cuando el AP está activo.
  El pin/polaridad debe comprobarse en tu variante. Mantener BOOT al encender
  puede entrar en modo de programación.

## Formulario y privacidad

El formulario pide nombre o alias opcional y un identificador. Predeterminado:
**código de campaña**; opcional: **IMB / ID de empleado** con reconocimiento del
operador sobre su tratamiento. No solicita contraseñas, MFA ni datos bancarios.

El portal del C3 usa **HTTP sobre una red abierta**. No garantiza confidencialidad
frente a terceros cercanos. El modo IMB no agrega cifrado. Para demostraciones
usá códigos ficticios o asignados al ejercicio; los IMB son datos personales de
identificación aunque no sean credenciales.

El mural solo recibe alias y métricas. Los nombres/identificadores se consultan
por USB desde la PC del operador; el portal del AP no ofrece API de participantes
ni administración. La página posterior al envío explica el ejercicio y recomienda
desconectar y olvidar la red. El dispositivo no ofrece salida a Internet, NAT ni
conexión como cliente a la red corporativa. No intercepta HTTPS arbitrario.

| Métrica | Significado | Límite de interpretación |
|---|---|---|
| Asociaciones | Eventos de conexión al AP | Incluye reconexiones y posibles conexiones automáticas |
| Sesiones del portal | Sesiones de página servida | Puede incluir solicitudes automáticas del sistema |
| Formularios | Envíos válidos por sesión | No verifica identidad ni empleados únicos |
| Conectados ahora | Estaciones asociadas | No equivale a personas |

La identidad es **declarada**, no validada. Un tercero puede escribir datos ajenos.
Verificá la correspondencia antes de un seguimiento individual. La plantilla de
comunicación está en `docs/CIRCULAR-MODELO.md`; el programa no envía mensajes.

## Datos y tiempos

- Placa: anillo de **128 formularios en RAM**; al llenarse reemplaza el más antiguo.
- **Reiniciar o quitar energía pierde esos formularios.** Solo persiste configuración.
- Con USB conectado, el panel consulta cada 2,5 segundos y archiva en
  `private/campaign.sqlite3`; la demo usa `private/demo.sqlite3` por separado.
- Retención predeterminada: 7 días, aplicada al abrir o consultar el panel.
  Ajustable con `--retention-days 1` hasta `30`. Las exportaciones no se borran automáticamente.
- La base de la PC no está cifrada por esta aplicación. Usá una carpeta y un
  perfil corporativo protegidos. Los respaldos completos pueden contener datos
  del firmware anterior: conservarlos en privado.
- Borrar exige escribir `BORRAR` y elimina los registros lógicos de RAM y del
  archivo del panel. No promete borrado forense de exportaciones, copias o medios.
- La placa registra ID de arranque y milisegundos desde encendido. La fecha UTC
  del archivo indica la **primera lectura de la PC**, no una hora exacta del envío.
- CSV neutraliza prefijos de fórmulas; JSON preserva el texto declarado como entrada no confiable.

## Pantalla remota

Lo más simple es usar USB y un monitor/proyector de la PC del operador. Para
otro navegador en una red de presentación de confianza:

```powershell
python host\wolflab.py --port COM6 --listen 0.0.0.0
```

La consola muestra una URL de mural con clave aleatoria, válida durante esa
ejecución. Sustituí `<IP-DE-ESTA-PC>` por su IP real. El panel de configuración y
las exportaciones siguen restringidos a conexiones locales. El mural HTTP no se
debe publicar en Internet; la aplicación no modifica el firewall.

El C3 alimentado solo por batería no puede actualizar una pantalla fuera de su
cobertura sin un equipo intermediario. Conservá energía hasta recuperar los
formularios por USB. Verificá que al reconectar USB tu placa/host no se reinicien.

## Capacidad y verificación física

Máximo configurado: **4 estaciones simultáneas**. Adecuado para demostraciones
pequeñas y recorridos; no se asume capacidad de AP empresarial. La apertura
automática del portal depende del sistema operativo del cliente.

`docs/PRUEBA-EN-PLACA.md` enumera los pasos de aceptación física pendientes.
Una compilación correcta y una demo funcional no validan radio, LED, botones ni
alimentación de una placa real.

## Compilar, identificar y restaurar

Perfil: ESP32-C3 DevKitM, DIO a 40 MHz, 4 MB; Arduino ESP32 2.0.17; USB Serial/JTAG.
Las bibliotecas Arduino utilizadas vienen con el framework. Instalá PlatformIO Core:

```powershell
python -m pip install platformio==6.1.19
$env:PLATFORMIO_SETTING_ENABLE_TELEMETRY = 'no'
python -m platformio run -j 2
python tools\package_firmware.py
```

Identificar sin escribir:

```powershell
python tools\device.py inspect --port COM6
```

Los segmentos de `dist/` preservan NVS y se verifican por SHA-256 antes de instalar.
Restaurar un respaldo propio, con su archivo `.sha256`:

```powershell
python tools\device.py restore --port COM6 --backup "backups\ESP32C3-FECHA.bin"
```

Si el puerto responde acceso denegado, cerrá monitores y sesiones Web Serial,
comprobá el puerto y reconectá la placa. El instalador no cambia permisos ni
desactiva controles del equipo. El error no identifica por sí solo su causa.

## Desarrollo y carcasa

```powershell
python -m unittest discover -s tests -v
node --check host\web\app.js
node --check host\web\wall.js
```

`tests/browser_check.py` usa Playwright contra una demo local en el puerto 8765.
`case/wolf_case.scad` es una base conceptual paramétrica con orejas, tapa y
ventilación. **Medí PCB, componentes, USB y botones antes de exportar STL**.
Las dimensiones incluidas no corresponden a una medición de tu placa. Evitá
filamento conductivo y metal cerca de la antena. No se incluye un STL certificado.

Referencias técnicas: [portal cautivo de Espressif](https://github.com/espressif/esp-idf/tree/master/examples/protocols/http_server/captive_portal),
[Wi-Fi Arduino ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/wifi.html).
Inspiración: [Wall of Sheep](https://www.phvillage.io/pages/wall-of-sheep/).
RF5 WolfLab no está afiliado a DEF CON ni a Wall of Sheep.

## Repetir una PoC con el mismo telefono

El portal conserva una sesion mediante una cookie durante un maximo de 15 minutos. Si esa sesion ya envio el formulario, muestra la leccion y la referencia anterior para evitar duplicados accidentales.

Pulsa **Preparar otra demo** en el panel. El firmware 1.0.2 reinicia el AP, limpia las sesiones y reinicia el tiempo de campana. Esto desconecta a todos los telefonos durante unos segundos. Conserva los registros, la numeracion de ovejas, los contadores y el escenario guardado. Reconecta el telefono y abre http://192.168.4.1/ para completar otro formulario.

Cada nuevo envio agrega otro formulario; esos contadores no identifican personas unicas. Este boton no borra evidencias ni requiere reinstalar firmware. Mientras no reinicies el panel actualizado, puedes usar Activar (incluso con el AP activo), que ejecuta el mismo reinicio en firmware 1.0.2.

## Calor y carcasa

Wi-Fi activo consume energia y la placa puede calentarse; sin una medicion no se puede determinar si su temperatura es excesiva. Para favorecer la disipacion, manten ventiladas ambas caras y deja espacio entre la placa y las paredes de la carcasa. En el case del lobo conviene disponer aberturas en la base y la parte superior o trasera. Manten libre la zona de la antena y evita metal cercano.

Pausa la radio desde el panel entre demostraciones. Otra medida posible es reducir la potencia de transmision para escenarios cercanos, con menor alcance; no se ha aplicado ese cambio ni se ha medido una reduccion de temperatura en esta actualizacion.

Referencias: [consumo del ESP32-C3](https://documentation.espressif.com/esp32-c3_datasheet_en.html), [potencia de transmision](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32c3/api-reference/network/esp_wifi.html#_CPPv425esp_wifi_set_max_tx_poweri), [antena y carcasa](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html).
