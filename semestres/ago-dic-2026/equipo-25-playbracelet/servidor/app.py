"""
============================================
 Proyecto:  Brazalette de rehabilitación - Play Brazalet
 Archivo:   app.py
 Objetivo:  Implementación del servidor de detección de fatiga y dolor facial mediante IA, utilizando MediaPipe FaceLandmarker, para el proyecto Play Brazalet. Proporciona endpoints REST API para que GameMaker pueda consultar el estado del usuario y recibir alertas.
 Equipo:
    ALEJANDRO JAVIER RIVERA ROMO | 23051134 |
    LEÓN MATEO CUEVAS MIRANDA    | 22240264 | 
 Materia:   Sistemas Programables — ISC TecNM León
 Semestre:  ago-dic-2026
============================================
"""

import os
import threading
import time
import urllib.request
import cv2
from flask import Flask, jsonify
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# --- CONFIGURACIÓN DEL SERVIDOR IA ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELO_PATH = os.path.join(BASE_DIR, "face_landmarker.task")
MODELO_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "face_landmarker/face_landmarker/float16/1/face_landmarker.task"
)

# Umbrales (0.0 a 1.0) y tiempos mínimos para confirmar cada estado sin falsos positivos
UMBRAL_DOLOR = 0.10             # Mueca de dolor (ceño + nariz/ojos/labios tensos, sin sonrisa)
TIEMPO_DOLOR_SEG = 0.6          # Respuesta rápida ante molestia física

UMBRAL_OJOS = 0.58              # Cierre bilateral de párpados
TIEMPO_OJOS_SEG = 1.5           # Filtra parpadeos normales

UMBRAL_BOSTEZO = 0.60           # Apertura vertical de mandíbula
TIEMPO_BOSTEZO_SEG = 1.2        # Filtra movimientos al hablar

UMBRAL_FATIGA_VISUAL = 0.52     # Ojos entrecerrados pesados de forma sostenida
TIEMPO_FATIGA_VISUAL_SEG = 2.5  # Filtra gestos momentáneos

PAUSAR_AL_DETECTAR = True       # Bloquea en detectado = 1 hasta recibir /reanudar
MOSTRAR_VENTANA = True          # Cambiar a False para ejecutar en segundo plano sin ventana
PUERTO_SERVIDOR = 5000
# -------------------------------------

app = Flask(__name__)

lock = threading.Lock()
estado_actual = {
    "detectado": 0,         # 0 = usuario activo, 1 = pausa solicitada por IA
    "categoria": "",        # "dolor" o "fatiga"
    "expresion": "",        # "mueca_dolor", "ojos_cerrados", "bostezo" o "fatiga_visual"
    "similitud": 0.0,       # Nivel de intensidad/confianza en porcentaje (0 - 100%)
    "pausado": False,
}

# 1. Descargar modelo oficial MediaPipe FaceLandmarker (~3.7 MB) si no existe
if not os.path.exists(MODELO_PATH):
    print("Descargando modelo face_landmarker.task...")
    urllib.request.urlretrieve(MODELO_URL, MODELO_PATH)
    print("Modelo descargado correctamente.")

# 2. Inicializar FaceLandmarker con salida de 52 Blendshapes faciales
opciones = vision.FaceLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path=MODELO_PATH),
    output_face_blendshapes=True,
    num_faces=1,
    min_face_detection_confidence=0.6,
    min_face_presence_confidence=0.6,
    min_tracking_confidence=0.6,
)
detector = vision.FaceLandmarker.create_from_options(opciones)


# --- ENDPOINTS REST API PARA GAMEMAKER ---

@app.route("/valor", methods=["GET"])
def obtener_valor_simple():
    """Devuelve únicamente '0' o '1' en texto plano."""
    with lock:
        return str(estado_actual["detectado"]), 200


@app.route("/estado", methods=["GET"])
def obtener_estado_json():
    """Devuelve JSON con detectado (0/1), categoria ('dolor'/'fatiga'), expresion y confianza."""
    with lock:
        return jsonify(estado_actual), 200


@app.route("/reanudar", methods=["GET", "POST"])
def reanudar_deteccion():
    """Reanuda el monitoreo y reinicia todos los indicadores a 0."""
    with lock:
        estado_actual["pausado"] = False
        estado_actual["detectado"] = 0
        estado_actual["categoria"] = ""
        estado_actual["expresion"] = ""
        estado_actual["similitud"] = 0.0
    print("Detección reanudada desde GameMaker.")
    return jsonify({"status": "reanudado", "detectado": 0}), 200


def actualizar_temporizador(condicion_activa, inicio_actual, ahora):
    """Gestiona el cronómetro continuo de un gesto facial."""
    if condicion_activa:
        if inicio_actual is None:
            inicio_actual = ahora
        return inicio_actual, (ahora - inicio_actual)
    return None, 0.0


# 3. Bucle de cámara en el hilo principal
def bucle_camara():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("No se pudo abrir la webcam (índice 0).")

    print("Servidor IA (Fatiga y Dolor) activo. Presiona ESC en la ventana para salir.")
    inicio_dolor = None
    inicio_ojos = None
    inicio_bostezo = None
    inicio_fatiga_visual = None

    try:
        while True:
            with lock:
                esta_pausado = estado_actual["pausado"]
                cat_activa = estado_actual["categoria"]
                exp_activa = estado_actual["expresion"]

            ret, frame = cap.read()
            if not ret:
                time.sleep(0.05)
                continue

            # Si ya se disparó una alerta, esperar hasta que GameMaker llame a /reanudar
            if esta_pausado:
                inicio_dolor = None
                inicio_ojos = None
                inicio_bostezo = None
                inicio_fatiga_visual = None

                if MOSTRAR_VENTANA:
                    texto_pausa = f"PAUSADO ({cat_activa.upper()}: {exp_activa}) - Esperando /reanudar"
                    cv2.putText(
                        frame,
                        texto_pausa,
                        (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 255),
                        2,
                    )
                    cv2.imshow("Servidor IA Fatiga/Dolor - playBracelet", frame)
                    if cv2.waitKey(30) & 0xFF == 27:
                        break
                else:
                    time.sleep(0.05)
                continue

            h, w, _ = frame.shape
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            res = detector.detect(mp_img)
            ahora = time.time()

            if res.face_landmarks and res.face_blendshapes:
                bs = {b.category_name: b.score for b in res.face_blendshapes[0]}

                # --- CÁLCULO DE INDICADORES MUSCULARES ---
                sonrisa = (bs.get("mouthSmileLeft", 0.0) + bs.get("mouthSmileRight", 0.0)) / 2.0

                # 1. Indicadores de fatiga
                cierre_ojos = (bs.get("eyeBlinkLeft", 0.0) + bs.get("eyeBlinkRight", 0.0)) / 2.0
                apertura_boca = bs.get("jawOpen", 0.0)
                ojos_pesados = max(
                    0.0,
                    ((bs.get("eyeSquintLeft", 0.0) + bs.get("eyeSquintRight", 0.0)) / 2.0)
                    - (sonrisa * 0.65),
                )

                # 2. Indicador compuesto de dolor (AU4 + AU6/7 + AU9/10 + AU20, penalizando sonrisa)
                ceja_fruncida = (bs.get("browDownLeft", 0.0) + bs.get("browDownRight", 0.0)) / 2.0
                arruga_nasal = (bs.get("noseSneerLeft", 0.0) + bs.get("noseSneerRight", 0.0)) / 2.0
                tension_labios = (
                    bs.get("mouthStretchLeft", 0.0)
                    + bs.get("mouthStretchRight", 0.0)
                    + bs.get("mouthUpperUpLeft", 0.0)
                    + bs.get("mouthUpperUpRight", 0.0)
                ) / 4.0

                indice_dolor = max(
                    0.0,
                    (
                        ceja_fruncida * 0.40
                        + arruga_nasal * 0.30
                        + ojos_pesados * 0.15
                        + tension_labios * 0.15
                    )
                    - (sonrisa * 0.65),
                )

                # --- ACTUALIZAR TEMPORIZADORES ---
                inicio_dolor, dur_dolor = actualizar_temporizador(
                    indice_dolor >= UMBRAL_DOLOR, inicio_dolor, ahora
                )
                inicio_ojos, dur_ojos = actualizar_temporizador(
                    cierre_ojos >= UMBRAL_OJOS, inicio_ojos, ahora
                )
                inicio_bostezo, dur_bostezo = actualizar_temporizador(
                    apertura_boca >= UMBRAL_BOSTEZO, inicio_bostezo, ahora
                )
                inicio_fatiga_visual, dur_fatiga_vis = actualizar_temporizador(
                    ojos_pesados >= UMBRAL_FATIGA_VISUAL, inicio_fatiga_visual, ahora
                )

                # --- EVALUAR PRIORIDAD DE DETECCIÓN ---
                categoria_det = ""
                expresion_det = ""
                confianza = 0.0

                if dur_dolor >= TIEMPO_DOLOR_SEG:
                    categoria_det = "dolor"
                    expresion_det = "mueca_dolor"
                    confianza = round(min(100.0, (indice_dolor / UMBRAL_DOLOR) * 75.0), 2)
                elif dur_ojos >= TIEMPO_OJOS_SEG:
                    categoria_det = "fatiga"
                    expresion_det = "ojos_cerrados"
                    confianza = round(cierre_ojos * 100.0, 2)
                elif dur_bostezo >= TIEMPO_BOSTEZO_SEG:
                    categoria_det = "fatiga"
                    expresion_det = "bostezo"
                    confianza = round(apertura_boca * 100.0, 2)
                elif dur_fatiga_vis >= TIEMPO_FATIGA_VISUAL_SEG:
                    categoria_det = "fatiga"
                    expresion_det = "fatiga_visual"
                    confianza = round(ojos_pesados * 100.0, 2)

                # Coordenadas del rostro para dibujo
                puntos = res.face_landmarks[0]
                xs = [int(p.x * w) for p in puntos]
                ys = [int(p.y * h) for p in puntos]
                x1, y1 = max(0, min(xs)), max(0, min(ys))
                x2, y2 = min(w, max(xs)), min(h, max(ys))

                if categoria_det != "":
                    color = (0, 0, 255) if categoria_det == "dolor" else (0, 215, 255)
                    etiqueta = f"ALERTA {categoria_det.upper()}: {expresion_det} ({confianza:.0f}%)"

                    with lock:
                        estado_actual["detectado"] = 1
                        estado_actual["categoria"] = categoria_det
                        estado_actual["expresion"] = expresion_det
                        estado_actual["similitud"] = confianza
                        if PAUSAR_AL_DETECTAR:
                            estado_actual["pausado"] = True

                    print(f"Alerta [1] -> Categoria: {categoria_det} | Expresion: {expresion_det} ({confianza:.1f}%)")
                else:
                    color = (0, 255, 120)
                    etiqueta = (
                        f"Dolor:{indice_dolor*100:.0f}% | "
                        f"Ojos:{cierre_ojos*100:.0f}% | "
                        f"Bostezo:{apertura_boca*100:.0f}%"
                    )
                    with lock:
                        estado_actual["detectado"] = 0
                        estado_actual["categoria"] = ""
                        estado_actual["expresion"] = ""
                        estado_actual["similitud"] = round(
                            max(indice_dolor, cierre_ojos, apertura_boca, ojos_pesados) * 100.0,
                            2,
                        )

                if MOSTRAR_VENTANA:
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(
                        frame,
                        etiqueta,
                        (x1, max(25, y1 - 10)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        color,
                        2,
                    )
            else:
                inicio_dolor = None
                inicio_ojos = None
                inicio_bostezo = None
                inicio_fatiga_visual = None
                with lock:
                    estado_actual["detectado"] = 0
                    estado_actual["categoria"] = ""
                    estado_actual["expresion"] = ""
                    estado_actual["similitud"] = 0.0

            if MOSTRAR_VENTANA:
                cv2.imshow("Servidor IA Fatiga/Dolor - playBracelet", frame)
                if cv2.waitKey(1) & 0xFF == 27:
                    break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    hilo_flask = threading.Thread(
        target=lambda: app.run(
            host="127.0.0.1", port=PUERTO_SERVIDOR, debug=False, use_reloader=False
        ),
        daemon=True,
    )
    hilo_flask.start()
    bucle_camara()