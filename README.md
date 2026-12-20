# Visor Térmico UVC — Mileseey TR256i

Aplicación de escritorio ligera para Windows escrita en Python que permite visualizar la cámara térmica **Mileseey TR256i** (y otros módulos UVC de 256×192 con formato de fotograma dividido) sin instalar controladores propietarios.

## Características

- **Paletas de color en vivo:** inicia en **INFERNO (Magma)** y permite cambiar entre **HOT (Fuego)**, **BONE (Escala de grises)** y **JET (Arcoíris)**.
- **Inspección de contrastes relativos:** marcadores automáticos en pantalla para el punto más brillante (**MAX**, rojo) y el más oscuro (**MIN**, azul).
- **Punto de referencia manual:** clic izquierdo en cualquier zona del video para fijar la mira **FIX** (verde).
- **Ventana adaptable:** la imagen térmica se reescala automáticamente al cambiar el tamaño de la ventana.
- **Captura rápida:** botón **Guardar Captura** para exportar el fotograma actual como `Captura_Inspeccion_Termica.png`.
- **Selector de cámara:** botón **Cambiar Cámara** para alternar entre los índices de video `0` y `1` en Windows.

## Descarga y uso rápido (`.exe`)

1. Ve a la pestaña [Releases](../../releases) del repositorio y descarga `thermvisor.exe` desde la sección **Assets** de la versión `v1.0.0`.
2. Conecta la cámara térmica por USB y verifica que el acceso a la cámara esté habilitado en **Configuración > Privacidad y seguridad > Cámara** (incluyendo aplicaciones de escritorio).
3. Ejecuta `thermvisor.exe`. Si Windows SmartScreen muestra un aviso la primera vez (por no contar con firma digital comercial), selecciona **Más información > Ejecutar de todas formas**.
4. Si la ventana abre en negro o muestra tu cámara web integrada, pulsa **Cambiar Cámara**.

## Ejecutar desde el código fuente

Requiere Python 3 en Windows y las siguientes dependencias:

```powershell
pip install opencv-python numpy pillow
```

Inicia la aplicación:

```powershell
python thermvisor.py
```

## Compilar ejecutable portátil

```powershell
pip install pyinstaller
pyinstaller --onefile --noconsole thermvisor.py
```

El binario independiente se genera dentro de la carpeta `dist/`.

## Compatibilidad y alcance

- Pensado para cámaras térmicas reconocidas por Windows como dispositivo UVC que entregan un fotograma vertical dividido (imagen visual en la mitad superior y datos en la mitad inferior), como la **Mileseey TR256i** y módulos equivalentes de 256×192.
- En cámaras UVC que entregan únicamente la imagen visual sin franja inferior, conviene ajustar o quitar el recorte de la mitad superior en `actualizar_video`.
- El visor está enfocado en inspección visual de contrastes relativos y no muestra lecturas absolutas en grados.
