import asyncio
import numpy as np
from datetime import datetime
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import models, prediction, alerts
import random

async def generate_sensor_readings():
    """Simulate sensor readings – replace with OPC‑UA/MQTT."""
    # 33 features, normally distributed around 0
    return np.random.randn(33).tolist()

async def ingestion_loop():
    while True:
        db = SessionLocal()
        try:
            # Simulate reading
            readings = await generate_sensor_readings()

            # Predict
            pred = prediction.predict_energy_purity(readings)

            # Store prediction
            pred_row = models.Prediction(
                timestamp=datetime.utcnow(),
                energy=pred['energy'],
                purity=pred['purity']
            )
            db.add(pred_row)

            # Store sensor data (each tag individually)
            # For now, we just store the entire vector as a single JSON
            # In production, store each tag separately for proper analysis.
            # We'll keep it simple for now.
            # You can add separate rows for each tag if needed.

            # Detect anomalies (simple check)
            # This function would need to query recent data for each tag
            # For demonstration, we'll skip or add a dummy alert.
            if random.random() < 0.05:  # 5% chance
                alert = models.Alert(
                    timestamp=datetime.utcnow(),
                    tag="simulated",
                    severity="warning",
                    description="Simulated alert from ingestion."
                )
                db.add(alert)

            db.commit()

            # Broadcast via WebSocket
            from app.websocket_manager import manager
            await manager.broadcast({
                "type": "new_prediction",
                "timestamp": datetime.utcnow().isoformat(),
                "energy": pred['energy'],
                "purity": pred['purity']
            })

        except Exception as e:
            print(f"Ingestion error: {e}")
            db.rollback()
        finally:
            db.close()
        await asyncio.sleep(30)  # every 30 seconds