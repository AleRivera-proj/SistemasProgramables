# PlayBracelet

![Estado](https://img.shields.io/badge/estado-terminado-green)
![Semestre](https://img.shields.io/badge/semestre-ago--dic--2026-blue)
![Materia](https://img.shields.io/badge/materia-Sistemas%20Programables-orange)

> **Semestre:** ago-dic-2026
> **Materia:** Sistemas Programables — ISC TecNM León
> **Integrantes:**

| Nombre | Matrícula | Rol | GitHub |
|--------|-----------|-----|--------|
| Alejandro Javier Rivera Romo | L23051134 | 🔧 Firmware ESP32, Servidor udp y Hardware | @AleRivera-proj |
| Leon Mateo Cuevas Miranda | L22240264 | 🧠 IA, Playtesting y Firebase |  |

---

## 📌 Descripción General

**PlayBracelet** es un ecosistema de videojuegos interactivos controlados mediante un brazalete inalámbrico, creado para ayudar a personas con afecciones o movilidad reducida en las articulaciones del brazo a estimular su movimiento activo. El proyecto resuelve la monotonía y la falta de constancia en las rutinas tradicionales de ejercicio articular, las cuales suelen resultar repetitivas y desmotivadoras para el usuario. A diferencia de los métodos convencionales o controles comerciales estándar, transforma el movimiento del brazo en mecánicas de juego dinámicas donde todos los parámetros —rangos de inclinación, niveles de flexión, distancia y retroalimentación visual o sonora— son completamente configurables según las capacidades físicas de cada persona.

### Esto se logra mediante:

- **¿A quién ayuda?**
  A personas que presentan dolor, rigidez, procesos de recuperación o limitaciones en las articulaciones del brazo (muñeca, codo y hombro) y necesitan ejercitar su movilidad de forma segura y progresiva.
- **¿Qué problema resuelve?**
  El abandono y la baja adherencia a las actividades de movilidad articular causados por el aburrimiento de los ejercicios repetitivos y la falta de estímulos inmediatos que reflejen el progreso del usuario.
- **¿Qué lo hace diferente?**
  - **Enfoque 100 % lúdico:** Sustituye las repeticiones mecánicas por videojuegos dinámicos que requieren movimientos reales del brazo para avanzar.
  - **Personalización total:** Todos los umbrales de sensores (giroscopio, flexión y proximidad), tiempos de respuesta y alertas (LED RGB y sonido) se ajustan al rango de movimiento cómodo y seguro de cada persona, evitando esfuerzos excesivos.
  - **Retroalimentación multisensorial en tiempo real:** Combina respuesta visual en pantalla con señales luminosas y auditivas directamente en el brazalete para reforzar cada logro durante la partida.
  - **Seguridad a prueba de situaciones de riesgo:**
  Incorpora un sensor ultrasónico configurable que mide la cercanía a paredes u obstáculos alrededor del brazo; si el espacio es muy reducido, alerta al jugador mediante el brazalete y en pantalla para que busque un área más amplia y ejercite sus articulaciones sin riesgo de golpes.

---

## 🏗️ Arquitectura del Sistema

![Arquitectura del sistema](hardware/diagrama_arquitectura(2).png)

## Protocolo de Comunicación UDP

A diferencia de una arquitectura basada en broker (como MQTT/Mosquitto), **playBracelet** emplea comunicación **UDP unidireccional punto a punto** sobre Wi-Fi local. Esta decisión elimina la latencia de intermediarios y permite transmitir el estado completo del brazalete hacia GameMaker a **20 FPS (cada 50 ms)** mediante paquetes **JSON** ligeros a través del puerto **6510**.

### Canales y Claves JSON

| Canal / Puerto | Dirección | Clave JSON | Tipo / Rango | Descripción |
| :--- | :--- | :--- | :--- | :--- |
| **Telemetría (`UDP 6510`)** | ESP32 → GameMaker | `inclinacion` | `float` (`-1.0` a `1.0`) | Ángulo normalizado del MPU-6050 (`±45°`, con zona muerta de `4°`) |
| **Telemetría (`UDP 6510`)** | ESP32 → GameMaker | `flex1` | `int` (`0` a `4095`) | Lectura cruda ADC de 12 bits del sensor de flexión (`GPIO 34`) |
| **Telemetría (`UDP 6510`)** | ESP32 → GameMaker | `lugar_apretado` | `int` (`0` o `1`) | Alerta de seguridad (`1` cuando un obstáculo está por debajo de `umbral_espacio_cm`, `30.0 cm` por defecto) |
| **Telemetría (`UDP 6510`)** | ESP32 → GameMaker | `distancia` | `float` (`2.0` a `100.0`) | Distancia en centímetros suavizada (EMA) medida por el ultrasónico HC-SR04 |

### Estructura del Paquete

**Paquete de sensores (ESP32 → GameMaker, Puerto `6510`):**
```json
{
  "inclinacion": -0.342,
  "flex1": 1450,
  "lugar_apretado": 0,
  "distancia": 54.2
}
```
---

## 🛠️ Hardware

| # | Componente | Tipo | Cantidad | Costo aprox. MXN |
|---|-----------|------|----------|-----------------|
| 1 | **ESP32 DevKit (30 pines)** | Microcontrolador | 1 | $120 |
| 2 | **MPU-6050 (GY-521)** — Giroscopio y acelerómetro | Sensor | 1 | $65 |
| 3 | **HC-SR04** — Sensor ultrasónico de proximidad | Sensor | 1 | $40 |
| 4 | **LED RGB (cátodo común)** | Actuador | 1 | $10 |
| 5 | **Buzzer pasivo (módulo de 3 pines)** | Actuador | 1 | $20 |
| 6 | **Sensor de flexión resistivo (Flex Sensor 2.2")** | Sensor / Componente estrella (No convencional) | 1 | $250 |
| 7 | **Alimentación y pasivos** (batería/power bank, interruptor `S1`, resistencias de `220 Ω`, `1 kΩ`, `2 kΩ` y `10 kΩ`) | Complementos | 1 kit | $110 |
| **Total** | | | | **~$615 MXN (< $800 MXN)** |

> **Justificación de diseño (uso de 2 actuadores en lugar de 3):**
> Aunque el planteamiento general contempla hasta tres actuadores físicos, **PlayBracelet** integra intencionalmente **2 actuadores locales** (**LED RGB** y **Buzzer pasivo**) por tres razones técnicas y ergonómicas:
> 1. **Retroalimentación principal en el videojuego:** A diferencia de un sistema embebido aislado sin pantalla, la mayor parte de los eventos, instrucciones, métricas de progreso y alertas visuales/sonoras se reflejan en tiempo real dentro de **GameMaker Studio** en la PC, por lo que añadir un tercer actuador en el brazalete resultaría redundante.
> 2. **Ergonomía y ligereza en rehabilitación:** Al tratarse de un dispositivo portátil pensado para personas con dolor o movilidad reducida en el brazo, reducir el peso, el volumen y el consumo energético de la batería es prioritario para no fatigar la articulación.
> 3. **Rol específico de seguridad inmediata:** Los dos actuadores integrados se reservan exclusivamente para estados locales que el usuario debe percibir sin apartar la vista del juego (estado de conexión Wi-Fi/calibración mediante códigos de color y alerta sonora inmediata cuando el sensor ultrasónico detecta un obstáculo cercano).
---
### Diagrama de conexiones
---
![Diagrama de conexiones](hardware/playBracelet_esquemático.png)

---

## 💻 Software y Firmware

### Requisitos previos

El sistema embebido funciona con módulos nativos de **MicroPython** (más el driver `MPU6050`) sin necesidad de broker MQTT, mientras que en la PC operan de forma paralela el **servidor local de IA en Python** (cuyas dependencias se encuentran en `requirements.txt`) y los videojuegos en **GameMaker Studio (GML)**.

- **Firmware en placa:** MicroPython cargado en el ESP32 (gestionado desde Thonny IDE).
- **Servidor local de IA (PC):** Python 3.x con las librerías de `requirements.txt` (`opencv-contrib-python`, `mediapipe`, `flask`) y acceso a la webcam de la computadora.
- **Entorno de videojuegos (PC):** GameMaker Studio (con permiso de entrada UDP en el puerto `6510` en el Firewall de Windows).

### Cómo ejecutar el sistema completo

**1. Instalar dependencias y cargar firmware en el ESP32:**
Abrir Thonny → conectar el ESP32 → instalar la librería `MPU6050` en la placa (desde *Herramientas → Gestionar paquetes* o subiendo el módulo `.py` correspondiente) → actualizar `ssid`, `password` y `pc_ip` en `config.py` → guardar `config.py`, `hal.py` y `main.py` dentro del microcontrolador y reiniciarlo.

**2. Iniciar el servidor local de Inteligencia Artificial (PC):**
Abrir una terminal en la carpeta del servidor Python → instalar las dependencias con `pip install -r requirements.txt` → ejecutar el script del servidor (`python servidor_ia.py`). La primera ejecución descargará automáticamente el modelo `face_landmarker.task` y habilitará la API REST en `http://127.0.0.1:5000`.

**3. Iniciar los videojuegos en GameMaker Studio:**
Abrir el proyecto en GameMaker → ejecutar el juego (`F5`). El controlador `obj_control_esp32` recibirá la telemetría UDP del brazalete a 20 FPS, mientras `obj_control_ia` monitoreará el estado de fatiga y dolor del jugador cada `0.5 s`.

### Cómo ejecutar el sistema completo

**1. Instalar dependencias y cargar firmware en el ESP32:**
Abrir Thonny → conectar el ESP32 → instalar la librería del **MPU-6050** en la placa (desde *Herramientas → Gestionar paquetes* o subiendo el módulo `.py` correspondiente) → actualizar `ssid`, `password` y `pc_ip` en `config.py` → guardar `config.py`, `hal.py` y `main.py` dentro del microcontrolador y reiniciarlo.

**2. Iniciar los videojuegos en GameMaker Studio:**
Abrir el proyecto en GameMaker → ejecutar el juego (`F5`). El objeto controlador comenzará a recibir los paquetes UDP del brazalete de forma automática a 20 FPS.

### Librerías y Módulos ESP32 (MicroPython — corren en la placa)

| Librería / Módulo | Origen | Uso |
|---------|---------|-----|
| `MPU6050` (driver IMU) | Externa (instalada en ESP32) | Lectura y comunicación I2C con el acelerómetro y giroscopio MPU-6050 |
| `hal.py` (`BrazaleteHAL`) | Módulo local | Capa de abstracción de hardware: calibración en reposo, filtros EMA, normalización de sensores y control local de LED RGB y buzzer |
| `config.py` (`ajustes`) | Módulo local | Almacena credenciales Wi-Fi (`ssid`, `password`), dirección IP de la PC (`pc_ip`) y puerto UDP (`pc_port`) |
| `machine` (`Pin`, `I2C`, `ADC`, `PWM`, `Timer`, `time_pulse_us`) | Nativa de MicroPython | Control de GPIO, bus I2C, lectura analógica (Flex 1), medición de pulso echo del HC-SR04 (sin driver externo) y señales PWM |
| `math` | Nativa de MicroPython | Cálculo trigonométrico (`atan2`) para obtener el ángulo de inclinación del brazo |
| `time` | Nativa de MicroPython | Pulsos de disparo en microsegundos (`sleep_us`), tiempos de calibración (`sleep_ms`) y cadencia del bucle (20 FPS) |
| `network` | Nativa de MicroPython | Conexión Wi-Fi en modo estación (`WLAN.STA_IF`) y reconexión automática ante pérdida de señal |
| `socket` | Nativa de MicroPython | Envío de paquetes UDP de telemetría hacia GameMaker (puerto `6510`) |
| `ujson` | Nativa de MicroPython | Serialización de lecturas de sensores y alertas en formato JSON |
| `gc` | Nativa de MicroPython | Recolección periódica de basura para liberar memoria RAM durante partidas prolongadas |

### Librerías del Servidor Local de IA (`requirements.txt` — corren en Python)

| Librería / Módulo | Origen | Uso |
|---------|---------|-----|
| `opencv-contrib-python` | `requirements.txt` | Captura de video en tiempo real desde la webcam (`cv2.VideoCapture`), conversión de color BGR→RGB y ventana de diagnóstico |
| `mediapipe` | `requirements.txt` | Ejecución del modelo `FaceLandmarker` para extraer los 478 puntos faciales y 52 *Blendshapes* musculares |
| `flask` | `requirements.txt` | Exposición de los *endpoints* HTTP REST (`/estado`, `/valor`, `/reanudar`) en `127.0.0.1:5000` para GameMaker |
| `threading`, `time`, `os`, `urllib.request` | Nativas de Python | Ejecución paralela del servidor web y la cámara, temporizadores de gestos y descarga automática del modelo `.task` |

### Módulos en PC (GameMaker Studio — corren en GML)

| Módulo / Funcionalidad | Tipo | Uso |
|---------|---------|-----|
| Networking (`UDP Sockets`) | Nativo GML | Recepción asíncrona de telemetría desde el brazalete en el puerto `6510` (`Async - Networking`) |
| Buffers y JSON (`json_parse`) | Nativo GML | Lectura de paquetes entrantes en memoria (`buffer_read`) y conversión de estructuras JSON |
| Cliente REST (`Async - HTTP`) | Nativo GML | Consulta periódica al servidor local de IA (`http://127.0.0.1:5000/estado` y `/reanudar`) y sincronización de récords en Firebase (`http_get` / `http_post_string`) |

## 🧠 Inteligencia Artificial

- **Modelo:** MediaPipe `FaceLandmarker` (`face_landmarker.task` con extracción de 52 *Blendshapes* faciales) ejecutado en un microservicio local Flask (`http://127.0.0.1:5000`) con captura de video mediante OpenCV.
- **Qué detecta:** Signos de **dolor físico / molestia articular** (`mueca_dolor`) y **fatiga / somnolencia** (`ojos_cerrados`, `bostezo` y `fatiga_visual`) en tiempo real a través de la webcam de la computadora, sin requerir imágenes de entrenamiento ni calibración previa por usuario.
- **Cómo toma decisiones:** Evalúa de forma continua la intensidad y duración de los gestos faciales (filtrando parpadeos normales y penalizando la sonrisa para evitar falsos positivos). Cuando un indicador supera su umbral de tiempo e intensidad, el servidor cambia el estado a `"detectado": 1` y bloquea nuevas alertas; GameMaker (`obj_control_ia`) consulta `/estado` cada `0.5 s` de forma asíncrona, pausa la lógica del minijuego, despliega un mensaje personalizado (permitiendo reducir un `20 %` el rango de esfuerzo requerido si detectó dolor) y envía una petición a `/reanudar` cuando el jugador decide continuar.
- **Confianza mínima aceptada:**
  - **Dolor (`mueca_dolor`):** Índice compuesto (ceño fruncido, arruga nasal y tensión ocular/labial) $\ge 45\ \%$ durante $\ge 0.6\text{ s}$.
  - **Cierre de párpados (`ojos_cerrados`):** Cierre bilateral $\ge 58\ \%$ durante $\ge 1.5\text{ s}$.
  - **Bostezo (`bostezo`):** Apertura de mandíbula (`jawOpen`) $\ge 60\ \%$ durante $\ge 1.2\text{ s}$.
  - **Fatiga visual (`fatiga_visual`):** Ojos entrecerrados sin sonrisa $\ge 52\ \%$ durante $\ge 2.5\text{ s}$.

### Endpoints de la API Local (Flask → GameMaker)

| Endpoint | Método | Respuesta | Uso |
| :--- | :--- | :--- | :--- |
| `/estado` | `GET` | JSON (`detectado`, `categoria`, `expresion`, `similitud`, `pausado`) | Consultado por GameMaker cada `0.5 s` para detectar alertas y diferenciar entre fatiga o dolor |
| `/valor` | `GET` | Texto plano (`"0"` o `"1"`) | Lectura rápida del estado binario de detección |
| `/reanudar` | `GET` / `POST` | JSON (`{"status": "reanudado", "detectado": 0}`) | Reinicia las banderas del servidor cuando el jugador confirma continuar desde el juego |

## 🎥 Demostración

**Video demostrativo (YouTube):** [▶️ Link](https://www.youtube.com/watch?v=3H9OAaqBBSU)

### Fotos del prototipo final

| Vista frontal | Vista interna | Sistema en operación |
|--------------|---------------|----------------------|
| ![frontal](media/prototipoPuesto.png) | ![interna](media/prototipoInterno.png) | ![operacion](media/prototipoEncendido.png) |

---

## 📋 HAL — Hardware Abstraction Layer

| # | Componente | Pin ESP32 | Canal / Disparador | Unidad | Rango válido |
|---|-----------|-----------|------------------------|--------|-------------|
| 1 | **MPU-6050** (Giroscopio / Acelerómetro) | `SDA: GPIO 21`, `SCL: GPIO 22` (I2C, `400 kHz`) | `UDP :6510` → `"inclinacion"` | Normalizado (adimensional) | `-1.0` a `1.0` (`±45.0°` respecto al centro calibrado, zona muerta `4.0°`) |
| 2 | **Flex Sensor 1** (Sensor de flexión) | `GPIO 34` (ADC 12 bits, `11 dB` + divisor `10 kΩ`) | `UDP :6510` → `"flex1"` | Crudo ADC (12 bits) | `0` a `4095` |
| 3 | **HC-SR04** (Sensor ultrasónico) | `TRIG: GPIO 16`, `ECHO: GPIO 17` (divisor `1 kΩ / 2 kΩ` con 3× `1 kΩ`) | `UDP :6510` → `"distancia"` / `"lugar_apretado"` | Centímetros (`cm`) / Estado lógico | `2.0` a `100.0 cm` (suavizado EMA) / `0` o `1` (alerta `< 30.0 cm`) |
| 4 | **LED RGB** (Cátodo común) | `R: GPIO 25`, `G: GPIO 26`, `B: GPIO 27` (PWM `1 kHz` + `220 Ω`) | Local en ESP32 (rojo: conectando/error, verde: Wi-Fi OK, azul: activo, magenta: `lugar_apretado`) | Intensidad RGB (8 bits/canal) | `[0–255, 0–255, 0–255]` (`0–1023` duty PWM) |
| 5 | **Buzzer Pasivo** (3 pines, modo 2 pines) | `GPIO 2` (PWM, pin `S` + `100–220 Ω`) | Local en ESP32 (melodías: `intro`, `connect`, `alerta`; tonos no bloqueantes) | Frecuencia (`Hz`) y tiempo (`ms`) | `0` a `5000 Hz` (duty `512`) / melodías internas |

> **Nota de integración con IA y GameMaker:** La cámara web utilizada para detectar fatiga y dolor se gestiona directamente en la PC mediante el servidor local de IA (`Flask` + `MediaPipe`), por lo que no forma parte de la capa HAL del ESP32. Asimismo, cuando la IA detecta molestia física y el jugador elige reducir el esfuerzo requerido (`-20 %`), el ajuste de sensibilidad (`inc_rango_util`) se realiza en GameMaker sin modificar `hal.py`.

---

## 🔥 Esquema Firebase (Cloud Firestore)

A diferencia de las lecturas de sensores (que viajan exclusivamente por red local UDP a 20 FPS para mantener baja latencia), **playBracelet** utiliza **Cloud Firestore** como capa de persistencia en la nube para almacenar y consultar las puntuaciones máximas de cada minijuego directamente desde **GameMaker Studio** mediante su **API REST sobre HTTPS**.

```text
(default) [Cloud Firestore]
 └── 📁 Records (Colección)
      └── 📄 Games (Documento)
           ├── Game 1: 0   (integer — Puntuación máxima del Minijuego 1)
           └── Game 2: 0   (integer — Puntuación máxima del Minijuego 2)
```
### Arquitectura de Sincronización (`GameMaker → Firestore REST API`)

Debido a que GameMaker Studio no cuenta con un SDK nativo de Firebase, la comunicación se resuelve de forma **asíncrona y no bloqueante** (eventos `http_get` / `http_request` capturados en `Async - HTTP`) apuntando directamente al recurso del documento:

* **Endpoint base del documento:**
  ```text
  [https://firestore.googleapis.com/v1/projects/](https://firestore.googleapis.com/v1/projects/){PROJECT_ID}/databases/(default)/documents/Records/Games
  ```

* **1. Consulta de récords (`GET`):**
  Al arrancar el juego o entrar al menú de selección, GameMaker realiza una petición `GET` sobre `Records/Games`. Firestore responde con un objeto JSON estructurado bajo la clave `"fields"`, de donde se extraen los valores enteros (`integerValue`) de `Game 1` y `Game 2` para mostrarlos en pantalla y guardarlos como referencia en memoria.

* **2. Actualización condicional de récord (`PATCH` + `updateMask`):**
  Al finalizar una partida, GameMaker compara la puntuación obtenida contra el récord vigente en memoria. Únicamente si la nueva marca supera el valor guardado, envía una petición `PATCH` incluyendo el parámetro de consulta `?updateMask.fieldPaths=Game%201` (o `Game%202`). El uso de `updateMask` garantiza que Firestore actualice solo el campo del minijuego recién jugado sin borrar ni sobrescribir el récord del otro juego, además de minimizar el consumo de escrituras diarias.

* **3. Operación tolerante a fallos sin internet:**
  Todas las peticiones hacia Firebase se ejecutan en segundo plano. Si la computadora pierde conexión a internet (`status < 0` en `Async - HTTP`), los videojuegos, la recepción UDP del brazalete y el servidor local de IA continúan funcionando sin interrupciones.
---

## ⚠️ Retos técnicos encontrados

_(Llenar al finalizar el proyecto — esta sección alimenta las conclusiones del reporte)_

1. Conectar el dispositivo a Game Maker. Al haber utilizado otro método diferente al MQTT broker, tuvimos que investigar desde cero cómo funcionaban los servidores UDP
2. Crear la IA detectora de rostros, fué complicado encontrar un modo de evitar falsos positivos y que reaccione rápidamente a los gestos del usuario
3. Adaptar el dispositivo para usarse como brazalete, tuvimos que hacer el dispositivo lo más compacto y ligero posible, teniendo muchas propuestas diferentes hasta llegar al que está hecho ahora mismo

---

*Sistemas Programables · ISC TecNM León · ago-dic-2026*