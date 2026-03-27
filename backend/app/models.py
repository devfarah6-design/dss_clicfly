from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, Text
from sqlalchemy.dialects.postgresql import JSONB
from app.database import Base
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    OPERATOR = "operator"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(Enum(UserRole), default=UserRole.OPERATOR)

class SensorData(Base):
    __tablename__ = "sensor_data"
    timestamp = Column(DateTime, primary_key=True)
    tag = Column(String, primary_key=True)
    value = Column(Float)

class Prediction(Base):
    __tablename__ = "predictions"
    timestamp = Column(DateTime, primary_key=True)
    energy = Column(Float)
    purity = Column(Float)

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, index=True)
    tag = Column(String)
    severity = Column(String)  # info, warning, critical
    description = Column(Text)

class CompanyConfig(Base):
    __tablename__ = "company_config"
    key = Column(String, primary_key=True)
    value = Column(JSONB)