# Wolf Vent v1 - ESP32-C3 SuperMini

Carcasa minimalista en forma de cabeza de lobo, formada por base y tapa desmontable. Los ojos son aperturas de ventilacion. Tambien tiene rejillas en la base y en los laterales, paso amplio para USB-C y ventana de acceso a BOOT/RESET.

## Archivos

- `case.stl`: base y tapa dispuestas lado a lado para imprimir (dos solidos).
- `case_base.stl` y `case_tapa.stl`: las mismas piezas por separado.
- `wolf_case.scad`: fuente parametrica para exportacion CAD continua con OpenSCAD.
- `generate_case.py`: generador de los STL incluidos, usando NumPy y Matplotlib, con validacion de aristas y volumen.
- `mesh_validation.json`: comprobaciones de malla y medidas.
- `case_preview.png` y `case_exploded.png`: vistas del diseno.

## Medidas y ajuste

| Medida | Valor |
| --- | --- |
| Placa nominal | 22.52 x 18 mm; grosor supuesto 1.6 mm. |
| Carcasa exterior | 34 x 44 x 16.6 mm ensamblada. |
| Base / tapa en placa de impresion | 82 x 44 mm; altura maxima 15 mm. |
| Pared principal / piso / cubierta | Aproximadamente 1.6 mm. |
| Labio de tapa | 1.2 mm de pared, 2.4 mm de altura. |
| Holgura nominal del labio | 0.30 mm por lado; la malla la aproxima a pasos de 0.2 mm. |
| Holgura de guias respecto a PCB nominal | 0.4 mm por lado. |
| Espacio inferior bajo la PCB | 6.4 mm sobre el piso, pensado para terminales cortos. |
| Entrada USB | 14 mm de ancho, abierta hasta la tapa. |

Se uso como referencia la hoja de la SuperMini: https://dl.artronshop.co.th/ESP32-C3%20SuperMini%20datasheet.pdf. Existen clones con distinta geometria, espesor y posicion de componentes. No se midio tu placa: verifica las dimensiones, el recorrido del conector/cable y la posicion de los botones antes de dar por definitivo el encaje. Pines muy largos, headers acodados o accesorios pueden requerir ajustes. No fuerces el PCB ni la tapa.

## Bambu Lab A1

Se interpreto tu boquilla de 4 mm como **0.4 mm**, medida incluida de serie en la A1. Si realmente cambiaste a otro diametro, usa el perfil correspondiente.

Configuracion inicial propuesta para probar el diseno:

- Escala **100%** y unidades **milimetros**. No aceptar conversion a pulgadas.
- Perfil de impresora A1 con boquilla de **0.4 mm**.
- Altura de capa **0.20 mm**; **4 perimetros**; relleno **15%**.
- Imprimir ambas piezas en la orientacion del STL: piso de la base y cara exterior de la tapa sobre la cama.
- Diseno previsto para **sin soportes**. Revisa los puentes de 2 mm de las rejillas en la vista laminada antes de imprimir.
- Usa el perfil de material que corresponda a tu filamento. Una primera prueba en PLA permite comprobar holguras; la temperatura real de uso debe evaluarse antes de elegir el material definitivo.

No se envio ninguna orden a la impresora y no se genero G-code. El tiempo y consumo deben obtenerse del laminador con tu material y perfil.

## Montaje

1. Con la placa sin alimentar, coloca el PCB en las guias de la base, con USB hacia la abertura del hocico.
2. Comprueba que descansa sobre los cuatro apoyos y que no hay interferencia con terminales, soldaduras o el conector.
3. Presenta la tapa con el labio hacia adentro. El ajuste es por friccion, sin tornillos ni pegamento; puede necesitar cambiar `fit_gap` segun tu impresion.
4. Comprueba acceso a BOOT/RESET y al cable antes de alimentar.
5. Manten libres las entradas de aire y la zona de la antena. El plastico no debe inmovilizar ni presionar componentes.

## Alcance de la validacion

Las dos piezas tienen mallas cerradas, normales coherentes, volumen positivo y un solo componente conectado cada una. La comprobacion compara el volumen del STL con la geometria de fabricacion. El archivo conjunto tiene dos piezas separadas.

**Pendiente: prueba fisica de encaje, prueba de cierre de tapa, laminado e impresion real, y medicion termica.** Las ranuras proporcionan un camino de aire; no se ha medido una reduccion de temperatura ni se garantiza una temperatura concreta.

La vista explosionada se calcula desde los STL reales y separa la tapa para mostrar el interior; esa separacion no representa el montaje final.

Referencia A1: https://cdn1.bambulab.com/documentation/quick-start-a75adcb1d5d5e/Quick%20Start%20Guide%20for%20A1.pdf
