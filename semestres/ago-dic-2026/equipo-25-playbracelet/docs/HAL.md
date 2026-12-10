### Mapa de Hardware (`BrazaleteHAL`)

| Componente | Pines en ESP32 | Señal / Protocolo | Dato entregado / Acción |
| :--- | :--- | :--- | :--- |
| **MPU-6050** (Giroscopio / Acelerómetro) | `SDA: GPIO 21`, `SCL: GPIO 22` | Bus I2C (`400 kHz`, addr `0x68`) | Inclinación normalizada (`-1.0` a `1.0`, `±45.0°` con zona muerta de `4.0°`) |
| **Sensor Flex 1** | `GPIO 34` (divisor `10 kΩ`) | Entrada analógica ADC (`12 bits`, `11 dB`) | Lectura cruda ADC de 12 bits (`0` a `4095`) |
| **HC-SR04 (Ultrasónico)** | `TRIG: GPIO 16`, `ECHO: GPIO 17` | Pulsos digitales (divisor `1 kΩ / 2 kΩ` con 3× `1 kΩ`) | Distancia suavizada con filtro EMA (`2.0` a `100.0 cm`) para detectar espacio reducido (`< 30.0 cm`) |
| **LED RGB** (Cátodo común) | `R: GPIO 25`, `G: GPIO 26`, `B: GPIO 27` | Salida PWM (`1000 Hz`, duty `0–1023` + `220 Ω`) | Retroalimentación visual RGB (`0–255` por canal) para estado Wi-Fi y alerta local |
| **Buzzer Pasivo** | `GPIO 2` | Salida PWM (`1000 Hz` base, duty `512`) + `Timer(0)` | Tonos no bloqueantes, melodías (`intro`, `connect`, `alerta`) y efecto láser |

### Interfaz Pública de `BrazaleteHAL`

* **`calibrar_centro(muestras=30)`:** Promedia lecturas iniciales en reposo para fijar el punto cero del ángulo de inclinación (`angulo_cero`).
* **`actualizar()`:** Verifica el temporizador interno del buzzer en cada ciclo para apagarlo sin bloquear la ejecución ni la transmisión UDP.
* **`leer_inclinacion()` / `leer_flex1()` / `leer_distancia()`:** Obtienen respectivamente el ángulo normalizado (`-1.0` a `1.0`), el valor crudo ADC (`0` a `4095`) y la distancia filtrada en centímetros (`2.0` a `100.0 cm`) listos para enviarse por UDP en formato JSON a GameMaker.
* **`set_color(r, g, b)`:** Controla el color e intensidad del LED RGB mediante PWM aceptando valores de `0` a `255` por canal.
* **`tocar_tono(frecuencia, duracion_ms)` / `tocar_melodia(melodie)` / `disparo_laser()`:** Generan señales auditivas de retroalimentación mediante ondas cuadradas PWM (de forma temporizada sin bloqueo en `tocar_tono` y mediante `Timer(0)` en `disparo_laser`).