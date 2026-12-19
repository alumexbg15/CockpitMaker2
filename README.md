# 🎛️ CockpitMaker 2 (v2.0.0)

Aplicación de escritorio independiente para **diseñar, soldar, programar y calibrar Button Boxes USB HID universales** (compatibles con cualquier simulador o juego de PC: MSFS, DCS, X-Plane, SimplePlanes, Euro Truck, Assetto Corsa, etc.).

> Creado por **Alumexbg15**

## ⬇️ Descarga directa para Windows (Sin instalar Python)

👉 **[Descargar CockpitMaker2.exe (v2.0.0)](https://github.com/alumexbg15/CockpitMaker2/releases/download/v2.0.0/CockpitMaker2.exe)**

> Es un **ejecutable portátil todo-en-uno**: descárgalo y haz doble clic para usarlo. También puedes verlo en la pestaña **[Releases](https://github.com/alumexbg15/CockpitMaker2/releases/tag/v2.0.0)** a la derecha de GitHub.

---

## 📸 Capturas de pantalla

> *(Guarda tus capturas en `docs/screenshots/` con estos nombres y aparecerán automáticamente aquí)*

| Inicio | Diseñador de Circuito |
| :---: | :---: |
| ![Inicio](docs/screenshots/home.png) | ![Diseñador](docs/screenshots/circuit.png) |

| Plantilla de Soldadura con Zoom | Calibración de Ejes (EEPROM) |
| :---: | :---: |
| ![Soldadura](docs/screenshots/pinout.png) | ![Calibración](docs/screenshots/calibration.png) |

---

## ✨ Características principales

- **Diseñador de Circuito visual**: asigna pin a pin botones, interruptores, ejes analógicos (potenciómetros), encoders rotativos, tiras LED WS2812, servos, pantallas y ventiladores PWM.
- **Plantilla de Soldadura con Pinouts interactivos**:
  - Guía dinámica generada según tus pines activos.
  - **Visor de Pinouts con Zoom y Paneo** (rueda del ratón, arrastrar y ventana ampliada) para las 4 placas soportadas.
- **Programador de Firmware integrado**: genera, compila y sube el firmware USB HID directamente a la placa sin abrir Arduino IDE.
- **Calibración Hardware en EEPROM**:
  - Calibra el recorrido real de tus ejes (`Auto-Rango`, `📍Mín / 📍Máx` o por grados `Pot° → Útil°`, p.ej. `300° → 90°`) + inversión de eje.
  - Guarda los límites en la **EEPROM de la placa**: Windows (`joy.cpl`) y cualquier juego ven el `0%–100%` real incluso con CockpitMaker 2 cerrado.
- **Panel de Luces**: sincroniza LEDs WS2812 con botones físicos.
- **Interfaz adaptable**: barra lateral retráctil a iconos grandes (`82 px`) u ocultable (`☰`).

---

## 🔧 Placas soportadas (USB HID nativo)

- **Arduino Leonardo R3** (ATmega32U4)
- **Arduino Pro Micro** (ATmega32U4 5V 16MHz)
- **ESP32-S3 DevKitC-1** (USB-OTG HID)
- **ESP32-S3 SuperMini** (USB-OTG HID)

---

## 🧰 Lista de materiales (BOM)

- **Microcontroladores**: Arduino Pro Micro (ATmega32U4), Arduino Leonardo R3, ESP32-S3 SuperMini o ESP32-S3 DevKitC-1.
- **Ejes analógicos**: Potenciómetros lineales **WH148 5 kΩ (B5K, eje 15 mm, 300°)** con perillas.
- **Controles digitales**: Interruptores toggle (ON-OFF), pulsadores momentáneos y encoders rotativos incrementales.
- **Iluminación y pantallas**: Tiras/LEDs **WS2812 / WS2812B** (+ R 330 Ω), LEDs 5 mm (+ R 220 Ω), pantalla TFT redonda **GC9A01A 1.28" (3.3V)**, displays **TM1637**.
- **Cableado y montaje**: Cable flexible 26–28 AWG, cables Dupont, estaño con flux (0.6–0.8 mm), funda termorretráctil y cable USB de datos.

---

## 🚀 Descarga e instalación

### Opción 1 — Ejecutable portátil (Recomendado)
1. Ve a la pestaña **[Releases](../../releases)** de este repositorio.
2. Descarga `CockpitMaker2.exe` y ejecútalo directamente (no requiere instalar Python).

### Opción 2 — Ejecutar o compilar desde código fuente
```powershell
pip install -r requirements.txt
python cockpitmaker2_app.py
```
Para compilar el ejecutable portátil (colocando antes `arduino-cli.exe` en `bin/`):
```powershell
python build_cockpitmaker2.py
```

---

## 📄 Licencia

Distribuido bajo licencia **MIT**. Consulta [LICENSE](LICENSE) para más detalles.
