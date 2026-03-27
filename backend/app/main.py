from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
import asyncio

from app import (
    models, schemas, auth, dependencies, prediction, optimizer,
    ingestion, websocket_manager, alerts
)
from app.database import engine, SessionLocal
from app.config import settings

# Create tables (in production use Alembic)
models.Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start background ingestion task
    asyncio.create_task(ingestion.ingestion_loop())
    yield
    # Cleanup if needed

app = FastAPI(title="DC4 Debutanizer DSS", lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # adjust for your frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------- AUTH -------------------
@app.post("/token", response_model=schemas.Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(dependencies.get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# Create initial admin user (run once)
def create_initial_admin():
    db = SessionLocal()
    if not db.query(models.User).filter(models.User.username == "admin").first():
        admin = models.User(
            username="admin",
            hashed_password=auth.get_password_hash("admin123"),  # change this
            role=models.UserRole.ADMIN
        )
        db.add(admin)
        db.commit()
        print("Admin user created: admin / admin123")
    db.close()

@app.on_event("startup")
def startup():
    create_initial_admin()

@app.get("/users/me", response_model=schemas.UserOut)
def read_users_me(current_user = Depends(dependencies.get_current_user)):
    return current_user

@app.post("/users", response_model=schemas.UserOut, dependencies=[Depends(dependencies.require_admin)])
def create_user(user: schemas.UserCreate, db: Session = Depends(dependencies.get_db)):
    hashed = auth.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed, role=user.role)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# ------------------- PREDICTION -------------------
@app.post("/predict", response_model=schemas.PredictionOut)
def predict(data: schemas.SensorReadings, current_user = Depends(dependencies.get_current_user)):
    return prediction.predict_energy_purity(data.readings)

# ------------------- OPTIMIZATION -------------------
@app.post("/optimize", response_model=schemas.OptimizeOut)
def optimize(data: schemas.OptimizeRequest, current_user = Depends(dependencies.get_current_user)):
    return optimizer.optimize(data.current_state)

# ------------------- ALERTS -------------------
@app.get("/alerts", response_model=list[schemas.AlertOut])
def get_alerts(limit: int = 50, db: Session = Depends(dependencies.get_db)):
    alerts = db.query(models.Alert).order_by(models.Alert.timestamp.desc()).limit(limit).all()
    return alerts

# ------------------- CONFIG (admin) -------------------
@app.get("/admin/config", dependencies=[Depends(dependencies.require_admin)])
def get_config(db: Session = Depends(dependencies.get_db)):
    configs = db.query(models.CompanyConfig).all()
    return {c.key: c.value for c in configs}

@app.post("/admin/config", dependencies=[Depends(dependencies.require_admin)])
def set_config(key: str, value: dict, db: Session = Depends(dependencies.get_db)):
    config = db.query(models.CompanyConfig).filter(models.CompanyConfig.key == key).first()
    if config:
        config.value = value
    else:
        config = models.CompanyConfig(key=key, value=value)
        db.add(config)
    db.commit()
    return {"message": "Config saved"}

# ------------------- WEBSOCKET -------------------
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket_manager.manager.connect(websocket)
    try:
        while True:
            # Keep connection alive; optionally receive messages from client
            data = await websocket.receive_text()
            # Could handle client messages here (e.g., acknowledge alerts)
            await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        websocket_manager.manager.disconnect(websocket)