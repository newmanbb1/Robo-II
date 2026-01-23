# 🛡️ FatigueGuard AI - Sistema de Monitoreo de Fatiga

![Status](https://img.shields.io/badge/Status-Prototipo_Funcional-green?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python)
![React](https://img.shields.io/badge/Frontend-React_Vite-cyan?style=for-the-badge&logo=react)
![Hardware](https://img.shields.io/badge/Hardware-Raspberry_Pi_4-red?style=for-the-badge&logo=raspberrypi)

**FatigueGuard AI** es un sistema IoT de visión artificial diseñado para detectar microsueños y fatiga en conductores en tiempo real. Utiliza **Edge Computing** (procesamiento local en Raspberry Pi) para analizar la apertura ocular mediante Inteligencia Artificial (MediaPipe), transmitiendo alertas y video a un Dashboard moderno accesible vía WiFi.

---

## 📸 Descripción del Proyecto

Este proyecto fue desarrollado para la asignatura de **Robótica II** de la **Universidad Real y Pontificia de San Francisco Xavier de Chuquisaca**.

El sistema resuelve el problema de la detección de somnolencia utilizando hardware de bajo costo, superando las limitaciones de los sistemas operativos modernos (Raspberry Pi OS Bookworm) mediante una arquitectura híbrida Cliente-Servidor.

### Características Clave
* **Detección Facial 3D:** Malla facial de 468 puntos (Google MediaPipe).
* **Privacidad Total:** Todo el procesamiento es local, no requiere internet ni nube.
* **Arquitectura Distribuida:** Backend (Flask) desacoplado del Frontend (React).
* **Bypass de Drivers:** Solución innovadora mediante "Puente TCP" para transmisión de video sin latencia en sistemas de 64 bits.

---

## 🛠️ Tecnologías y Hardware

### Hardware Requerido
* **Placa:** Raspberry Pi 4 Model B (4GB+ recomendado).
* **Cámara:** Raspberry Pi Camera Module (v2/v3) conectada a puerto CSI.
* **Almacenamiento:** MicroSD Clase 10 con Raspberry Pi OS (64-bit).

### Stack de Software
* **Backend:** Python 3.11, Flask, OpenCV, MediaPipe, NumPy.
* **Frontend:** React JS + Vite, Chart.js (Gráficas en tiempo real).
* **Video Streaming:** `rpicam-vid` (libcamera) sobre socket TCP.

---

## ⚙️ Instalación y Configuración

Sigue estos pasos para desplegar el proyecto en una Raspberry Pi con OS "Bookworm".

### 1. Clonar el Repositorio
```bash
git clone [https://github.com/newmanbb1/Robo-II.git](https://github.com/newmanbb1/Robo-II.git)
cd Robo-II
```
### 2. Configuración del Backend (Python)
Debido a que MediaPipe requiere Python 3.11 y Bookworm trae 3.13, se recomienda usar Miniforge/Conda.
```bash

# 1. Instalar dependencias del sistema
sudo apt update && sudo apt install -y python3-opencv libcamera-apps

# 2. Entrar a la carpeta del backend (ajusta la ruta según tu estructura)
cd backend

# 3. Crear entorno virtual con Python 3.11
mamba create -n monitor_fatiga python=3.11
mamba activate monitor_fatiga

# 4. Instalar librerías
pip install flask flask-cors opencv-python mediapipe numpy
```
### 3. Configuración del Frontend (React)
```bash
cd frontend
npm install
```
### ▶️ Guía de Ejecución

Para un rendimiento óptimo, el sistema se ejecuta en dos terminales simultáneas:

### Terminal 1: Servidor de Cámara (Hardware)
Inicia la captura de video y la transmite al puerto local 8888.

```bash
rpicam-vid -t 0 --inline --listen -o tcp://0.0.0.0:8888 --width 480 --height 360 --framerate 20 -n
```
### Terminal 2: Inteligencia Artificial (Backend)
Procesa el video, detecta fatiga y sirve la API.
```bash
# Asegúrate de activar el entorno
mamba activate monitor_fatiga

# Ejecuta el servidor
python app.py

El servidor backend correrá en http://0.0.0.0:5000
```
### Terminal 3 (o PC): Dashboard (Frontend)
Inicia la interfaz gráfica.
```bash
npm run dev
```
### 🧠 Arquitectura del Sistema
```bash
graph LR
    A[Cámara CSI] -->|Raw Video| B(rpicam-vid TCP Stream)
    B -->|Port 8888| C{Python Backend}
    C -->|MediaPipe| D[Cálculo EAR]
    D -->|JSON + MJPEG| E[Servidor Flask]
    E -->|WiFi| F[React Dashboard]
```

### 📂 Estructura del Repositorio
```bash
Robo-II/
├── backend/
│   ├── app.py             # Código principal (Flask + IA)
│   ├── requirements.txt   # Dependencias
│   └── ...
├── frontend/
│   ├── src/
│   │   ├── App.jsx        # Lógica del Dashboard
│   │   ├── App.css        # Estilos Cyberpunk
│   │   └── ...
│   └── package.json
└── README.md
```
👥 Autor
Jhon Erick Ramirez Leaños

Universidad: Universidad Real y Pontificia de San Francisco Xavier de Chuquisaca

Carrera: Ingeniería en Ciencias de la Computación

Materia: Robótica II
