from sqlalchemy import Column, Integer, Float, String, DateTime, Boolean
from sqlalchemy.sql import func
from database import Base
from pydantic import BaseModel
from typing import Optional

# SQLAlchemy Models
class SensorData(Base):
    __tablename__ = "sensor_data"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    temperature = Column(Float)
    humidity = Column(Float)
    gas_level = Column(Integer)
    pm2_5 = Column(Integer)
    bsl_level = Column(Integer)
    hazard_severity = Column(String)
    hazard_type = Column(String)

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    message = Column(String)
    severity = Column(String)
    resolved = Column(Boolean, default=False)
    human_approved = Column(Boolean, default=None, nullable=True) # None = Pending, True = Approved, False = Rejected

# Pydantic Schemas
class SensorDataCreate(BaseModel):
    temperature: float
    humidity: float
    gas_level: int
    pm2_5: int

from datetime import datetime

class SensorDataResponse(SensorDataCreate):
    id: int
    timestamp: datetime
    bsl_level: int
    hazard_severity: str
    hazard_type: str
    
    class Config:
        from_attributes = True

class AlertResponse(BaseModel):
    id: int
    timestamp: datetime
    message: str
    severity: str
    resolved: bool
    human_approved: Optional[bool]
    
    class Config:
        from_attributes = True

from typing import Optional

class ChatRequest(BaseModel):
    message: str
    base64_image: Optional[str] = None

class ChatResponse(BaseModel):
    response: str

class ImageAnalyzeRequest(BaseModel):
    base64_image: str

class ImageAnalyzeResponse(BaseModel):
    analysis: str
