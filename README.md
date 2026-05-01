# AI-Driven Biosafety Compliance & Hazard Prediction System

A fully integrated, production-ready lab safety monitoring system for the RVCE BT Lab. It uses ESP32 sensor hardware, a FastAPI Python backend powered by the Groq AI API, and a modern React dashboard.

## Features
- **Sensor Integration:** Real-time data from DHT22 (Temp/Hum), MQ-135 (Gas), and PMS5003 (PM2.5).
- **BSL Classification Engine:** Dynamically assigns BSL levels using rule-based and ML models.
- **Hazard Detection:** Instantly flags gas leaks, poor air quality, and thermal anomalies.
- **AI Recommendation Engine (Groq):** Provides actionable, context-aware safety recommendations.
- **Ethics & Transparency:** Displays why hazards were flagged and strips PII.
- **Biosurveillance Extension:** Simulates outbreak risks for persisting hazards.
- **Human-in-the-loop:** Dashboard allows manual review and approval/rejection of AI predictions.

## 🚀 Quick Start (Minimal Setup)

### Prerequisites
- Python 3.9+
- Node.js 18+
- Groq API Key (get one at [console.groq.com](https://console.groq.com))

### 1. Configure Environment
Rename `.env.example` to `.env` and add your Groq API Key.
```bash
cp .env.example .env
```

### 2. Run Setup Script (Windows)
We provide a single PowerShell script that installs all dependencies and starts both the Backend and Frontend servers automatically.

Open PowerShell as Administrator (if needed for execution policies) and run:
```powershell
.\setup.ps1
```
*Note: If you get an execution policy error, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.*

### 3. Access the Dashboard
- **Frontend Dashboard:** [http://localhost:5173](http://localhost:5173)
- **Backend API Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)

## 🔌 Hardware (ESP32)
1. Open `hardware/esp32_sensor_node/esp32_sensor_node.ino` in the Arduino IDE.
2. Update the `ssid`, `password`, and `serverUrl` (e.g., `http://<YOUR_PC_IP>:8000/sensor-data`).
3. Flash to your ESP32.

### Pinout
- DHT22 Data -> GPIO 4
- MQ-135 AOUT -> GPIO 34
- PMS5003 TX -> GPIO 16 (RX2)
- PMS5003 RX -> GPIO 17 (TX2)
