# -*- coding: iso-8859-1 -*-
import cv2
import mediapipe as mp
import numpy as np
import time
import json
from flask import Flask, render_template, Response, jsonify
from flask_cors import CORS
app = Flask(__name__)
CORS(app)
# === CONFIGURACION GLOBAL ===
ESTADO_GLOBAL = {
    "ear": 0.0,
    "contador": 0,
    "alerta": False,
    "umbral": 0.15  # Esto ahora podra cambiarse desde el dashboard
}

# Configuración de MediaPipe
OJO_IZQ = [33, 160, 158, 133, 153, 144]
OJO_DER = [362, 385, 387, 263, 373, 380]

mp_malla = mp.solutions.face_mesh
malla = mp_malla.FaceMesh(max_num_faces=1, refine_landmarks=True)

# Conexión a la cámara (Truco TCP)
camera = cv2.VideoCapture('tcp://127.0.0.1:8888')

def calcular_ear(puntos, indices):
    A = np.linalg.norm(puntos[indices[1]] - puntos[indices[5]])
    B = np.linalg.norm(puntos[indices[2]] - puntos[indices[4]])
    C = np.linalg.norm(puntos[indices[0]] - puntos[indices[3]])
    return (A + B) / (2.0 * C)

def generar_frames():
    global ESTADO_GLOBAL
    while True:
        success, frame = camera.read()
        if not success:
            break
        
        # Procesamiento MediaPipe
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        resultados = malla.process(frame_rgb)
        alto, ancho, _ = frame.shape

        ear_promedio = 0
        
        if resultados.multi_face_landmarks:
            for rostro in resultados.multi_face_landmarks:
                puntos_reales = np.array([np.multiply([p.x, p.y], [ancho, alto]).astype(int) for p in rostro.landmark])
                
                ear_izq = calcular_ear(puntos_reales, OJO_IZQ)
                ear_der = calcular_ear(puntos_reales, OJO_DER)
                ear_promedio = (ear_izq + ear_der) / 2.0

                # Actualizar variable global para la API
                ESTADO_GLOBAL["ear"] = round(ear_promedio, 3)

                # Lógica de Sueño
                if ear_promedio < ESTADO_GLOBAL["umbral"]:
                    ESTADO_GLOBAL["contador"] += 1
                    cv2.putText(frame, "CERRADO", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                    
                    if ESTADO_GLOBAL["contador"] >= 15:
                        ESTADO_GLOBAL["alerta"] = True
                        cv2.putText(frame, "ALERTA", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
                else:
                    ESTADO_GLOBAL["contador"] = 0
                    ESTADO_GLOBAL["alerta"] = False

                # Dibujar ojos
                cv2.polylines(frame, [puntos_reales[OJO_IZQ]], True, (0, 255, 0), 1)
                cv2.polylines(frame, [puntos_reales[OJO_DER]], True, (0, 255, 0), 1)

        # Codificar imagen para web (JPG)
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# --- RUTAS DE LA API (Para tu Dashboard) ---

@app.route('/video_feed')
def video_feed():
    # Esta ruta devuelve el video en vivo
    return Response(generar_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/status')
def status():
    # Esta ruta devuelve JSON para que React haga graficos
    return jsonify(ESTADO_GLOBAL)

@app.route('/config/<float:nuevo_umbral>')
def config(nuevo_umbral):
    # Ruta para cambiar sensibilidad desde el celular
    ESTADO_GLOBAL["umbral"] = nuevo_umbral
    return jsonify({"status": "ok", "nuevo_umbral": nuevo_umbral})
# --- RUTA DE LA PORTADA (DASHBOARD SIMPLE) ---
@app.route('/')
def index():
    return """
    <html>
    <head>
        <title>Monitor de Fatiga IoT</title>
        <style>
            body { font-family: sans-serif; background: #222; color: white; text-align: center; }
            h1 { color: #00ff00; }
            .container { display: flex; flex-direction: column; align-items: center; }
            img { border: 5px solid #444; border-radius: 10px; max-width: 100%; }
            .data-box { margin-top: 20px; padding: 20px; background: #333; border-radius: 10px; }
            #estado { font-size: 24px; font-weight: bold; }
        </style>
        <script>
            // Script basico para actualizar datos sin recargar
            setInterval(async () => {
                const response = await fetch('/status');
                const data = await response.json();
                document.getElementById('ear').innerText = data.ear;
                document.getElementById('contador').innerText = data.contador;
                
                const estadoDiv = document.getElementById('estado');
                if(data.alerta) {
                    estadoDiv.innerText = "¡ALERTA DE SUEÑO!";
                    estadoDiv.style.color = "red";
                } else {
                    estadoDiv.innerText = "Conductor Despierto";
                    estadoDiv.style.color = "lime";
                }
            }, 500); // Actualiza cada medio segundo
        </script>
    </head>
    <body>
        <h1>Monitor de Fatiga - Raspberry Pi</h1>
        <div class="container">
            <img src="/video_feed" width="640" height="480">
            <div class="data-box">
                <div id="estado">Cargando...</div>
                <p>Nivel de Ojos (EAR): <span id="ear">0.00</span></p>
                <p>Cuadros Dormido: <span id="contador">0</span></p>
            </div>
        </div>
    </body>
    </html>
    """


if __name__ == '__main__':
    # host='0.0.0.0' permite que entres desde cualquier PC de la red
    app.run(host='0.0.0.0', port=5000, debug=False)