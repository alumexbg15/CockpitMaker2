# 🎛️ CockpitMaker 2 (v2.0.0)

Herramienta de escritorio creada para **facilitar el diseño, la configuración y ayudar en el desarrollo de pequeños proyectos de electrónica y Button Boxes USB HID** con Arduino y ESP32-S3, sin necesidad de escribir código desde cero.

> Creado por **Alumexbg15**

## ⬇️ Descarga e instalación fácil para Windows (Todo-en-uno, sin instalar Python)

Elige la opción que prefieras (ambas incluyen Python, librerías, `arduino-cli`, perfiles y pinouts):

1. **Instalador clásico de Windows (Recomendado — crea acceso directo en el Escritorio y Menú Inicio):**  
   👉 **[Descargar CockpitMaker2_Setup_v2.0.0.exe](https://github.com/alumexbg15/CockpitMaker2/releases/download/v2.0.0/CockpitMaker2_Setup_v2.0.0.exe)**  
   *(También está incluido dentro de la carpeta [`Ejecutable/`](Ejecutable/) si descargas el repositorio como ZIP).*

2. **Versión portátil (sin instalar, solo doble clic):**  
   👉 **[Descargar CockpitMaker2.exe (v2.0.0)](https://github.com/alumexbg15/CockpitMaker2/releases/download/v2.0.0/CockpitMaker2.exe)**

> Todos los archivos están disponibles en la pestaña **[Releases](https://github.com/alumexbg15/CockpitMaker2/releases/tag/v2.0.0)** a la derecha de GitHub.

---

## 🎯 ¿Para qué sirve?

**CockpitMaker 2** simplifica todo el flujo de creación de botoneras y pequeños proyectos de hardware USB HID:
1. **Diseñas tu circuito visualmente** asignando cada pin a botones, interruptores, potenciómetros (ejes), encoders, LEDs WS2812, servos o ventiladores PWM.
2. **Consultas el pinout de soldadura con zoom** para cablear y soldar tu placa sin errores.
3. **Generas y grabas el firmware automáticamente** en 1 clic sin pelear con librerías ni código.
4. **Calibras tus ejes en tiempo real** y guardas los topes directamente en la **EEPROM de la placa** para que Windows los reconozca de `0%` a `100%` en cualquier aplicación o simulador.

---

## 📸 Capturas de pantalla

| Diseñador de Circuito | Plantilla de Soldadura con Zoom |
| :---: | :---: |
| ![Diseñador](docs/screenshots/circuit.png) | ![Soldadura](docs/screenshots/pinout.png) |

| Programador Unificado de Firmware | Panel de Luces (Botón → LED WS2812) |
| :---: | :---: |
| ![Firmware](docs/screenshots/firmware.png) | ![Panel de Luces](docs/screenshots/lights.png) |

### Calibración de Ejes en Tiempo Real (EEPROM)
![Calibración](docs/screenshots/calibration.png)

---

## ✨ Características principales

- **Diseñador de Circuito visual**: asigna pin a pin botones, interruptores, ejes analógicos (potenciómetros), encoders rotativos, tiras LED WS2812, servos, pantallas y ventiladores PWM.
- **Plantilla de Soldadura con Pinouts interactivos**:
  - Guía dinámica generada según tus pines activos.
  - **Visor de Pinouts con Zoom y Paneo** (rueda del ratón, arrastrar y ventana ampliada) para las 4 placas soportadas.
- **Programador de Firmware integrado**: genera, compila y sube el firmware USB HID directamente a la placa sin abrir Arduino IDE.
- **Calibración Hardware en EEPROM**:
  - Calibra el recorrido real de tus ejes (`Auto-Rango`, `📍Mín / 📍Máx` o por grados `Pot° → Útil°`, p.ej. `300° → 90°`) + inversión de eje.
  - Guarda los límites en la **EEPROM de la placa**: Windows (`joy.cpl`) detecta el `0%–100%` real incluso con CockpitMaker 2 cerrado.
- **Panel de Luces**: sincroniza LEDs WS2812 con botones físicos.
- **Interfaz adaptable**: barra lateral retráctil a iconos grandes (`82 px`) u ocultable (`☰`).

---

## 🔧 Placas soportadas (USB HID nativo)

- **Arduino Leonardo R3** (ATmega32U4)
- **Arduino Pro Micro** (ATmega32U4 5V 16MHz)
- **ESP32-S3 DevKitC-1** (USB-OTG HID)
- **ESP32-S3 SuperMini** (USB-OTG HID)

---

## 🧰 Lista de materiales recomendada (BOM)

- **Microcontroladores**: Arduino Pro Micro (ATmega32U4), Arduino Leonardo R3, ESP32-S3 SuperMini o ESP32-S3 DevKitC-1.
- **Ejes analógicos**: Potenciómetros lineales **WH148 5 kΩ (B5K, eje 15 mm, 300°)** con perillas.
- **Controles digitales**: Interruptores toggle (ON-OFF), pulsadores momentáneos y encoders rotativos incrementales.
- **Iluminación y pantallas**: Tiras/LEDs **WS2812 / WS2812B** (+ R 330 Ω), LEDs 5 mm (+ R 220 Ω), pantalla TFT redonda **GC9A01A 1.28" (3.3V)**, displays **TM1637**.
- **Cableado y montaje**: Cable flexible 26–28 AWG, cables Dupont, estaño con flux (0.6–0.8 mm), funda termorretráctil y cable USB de datos.

---

## 🚀 Ejecutar o compilar desde código fuente

```powershell
pip install -r requirements.txt
python cockpitmaker2_app.py
```
Para compilar el ejecutable portátil (colocando antes `arduino-cli.exe` en `bin/`):
```powershell
python build_cockpitmaker2.py
```

---

## 📄 Licencia (Uso Personal — Prohibido el Uso Comercial)

Este proyecto se distribuye bajo licencia **[Creative Commons BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es)** (ver [LICENSE](LICENSE)):

- ✅ **Permitido:** descargar, usar gratuitamente, estudiar, modificar y compartir mejoras para proyectos personales o educativos, citando a **Alumexbg15** y manteniendo la misma licencia.
- 🚫 **Prohibido comercializar:** no se permite vender, revender, incluir en productos/kits comerciales ni monetizar este software, sus firmwares o derivados sin autorización expresa por escrito de **Alumexbg15**.
