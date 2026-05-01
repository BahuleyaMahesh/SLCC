from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os

from database import engine, get_db, Base
from models import SensorDataCreate, SensorDataResponse, SensorData, Alert, AlertResponse, ChatRequest, ChatResponse
from engines.bsl_classifier import bsl_classifier
from engines.hazard_detector import hazard_detector
from engines.ai_recommendation import ai_engine
from engines.ethics_layer import ethics_layer
from engines.biosurveillance import biosurveillance
from engines.voice_assistant import multimodal_assistant

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Biosafety Compliance & Hazard Prediction System")

# Setup CORS
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def create_alert(db: Session, message: str, severity: str):
    new_alert = Alert(message=message, severity=severity)
    db.add(new_alert)
    db.commit()

@app.post("/sensor-data", response_model=SensorDataResponse)
async def receive_sensor_data(data: SensorDataCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # 1. Ethics Layer: Strip PII (simulated check)
    clean_data = ethics_layer.strip_pii(data.dict())
    
    # 2. Hazard Detection
    hazard_type, severity = hazard_detector.detect(
        clean_data["temperature"], 
        clean_data["humidity"], 
        clean_data["gas_level"], 
        clean_data["pm2_5"]
    )
    
    # 3. BSL Classification (Rules + ML)
    bsl_level, confidence = bsl_classifier.classify(
        clean_data["temperature"], 
        clean_data["humidity"], 
        clean_data["gas_level"], 
        clean_data["pm2_5"]
    )
    
    # Create DB Record
    db_sensor = SensorData(
        **clean_data,
        bsl_level=bsl_level,
        hazard_severity=severity,
        hazard_type=hazard_type
    )
    db.add(db_sensor)
    db.commit()
    db.refresh(db_sensor)

    # Trigger Alerts in background
    if severity in ["High", "Medium"]:
        background_tasks.add_task(create_alert, db, f"Hazard: {hazard_type} (BSL: {bsl_level})", severity)

    return db_sensor

@app.get("/latest-status")
async def get_latest_status(db: Session = Depends(get_db)):
    latest = db.query(SensorData).order_by(SensorData.timestamp.desc()).first()
    if not latest:
        return {"status": "waiting_for_data"}
        
    # Get Biosurveillance state
    surveillance_state = biosurveillance.evaluate_spread_risk(latest.hazard_severity)
    
    # Recalculate ethics logic for UI
    confidence = 0.90 if latest.bsl_level == 3 else 0.98 # Simulated confidence tracking
    ethical_score = ethics_layer.calculate_ethical_risk_score(confidence, latest.hazard_severity)
    rationale = ethics_layer.generate_transparency_rationale(
        latest.bsl_level, latest.hazard_type, latest.temperature, latest.gas_level, latest.pm2_5
    )

    return {
        "sensor_data": {
            "temperature": latest.temperature,
            "humidity": latest.humidity,
            "gas_level": latest.gas_level,
            "pm2_5": latest.pm2_5
        },
        "analysis": {
            "bsl_level": latest.bsl_level,
            "hazard_type": latest.hazard_type,
            "severity": latest.hazard_severity
        },
        "ethics": {
            "ethical_risk_score": ethical_score,
            "transparency_rationale": rationale,
            "data_privacy_status": "PII Stripped, Compliant"
        },
        "biosurveillance": surveillance_state
    }

@app.get("/recommendations")
async def get_recommendations(db: Session = Depends(get_db)):
    latest = db.query(SensorData).order_by(SensorData.timestamp.desc()).first()
    if not latest or latest.hazard_severity == "Low":
        return {"recommendations": "No immediate hazards detected. Maintain standard lab protocols."}
        
    recs = ai_engine.get_recommendations(
        latest.hazard_type, 
        latest.hazard_severity, 
        latest.bsl_level,
        latest.temperature,
        latest.gas_level
    )
    return {"recommendations": recs}

@app.get("/alerts", response_model=list[AlertResponse])
async def get_alerts(db: Session = Depends(get_db)):
    return db.query(Alert).order_by(Alert.timestamp.desc()).limit(10).all()

@app.post("/human-feedback/{alert_id}")
async def submit_human_feedback(alert_id: int, approved: bool, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.human_approved = approved
    alert.resolved = approved # Auto-resolve if user handles it (simulated workflow)
    db.commit()
    return {"status": "Feedback recorded successfully"}

@app.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(request: ChatRequest, db: Session = Depends(get_db)):
    latest = db.query(SensorData).order_by(SensorData.timestamp.desc()).first()
    
    # Defaults if no data
    bsl = latest.bsl_level if latest else 1
    hazard = latest.hazard_type if latest else "None"
    sev = latest.hazard_severity if latest else "Low"
    t = latest.temperature if latest else 22.0
    g = latest.gas_level if latest else 100
    p = latest.pm2_5 if latest else 20
    
    response_text = multimodal_assistant.get_response(request.message, request.base64_image, bsl, hazard, sev, t, g, p)
    return ChatResponse(response=response_text)

