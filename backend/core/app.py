from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import numpy as np
import os
import traceback

# Path to your saved model package (adjust if you moved the file)
MODEL_PATH = r'C:\Users\A\Downloads\memoir_master2_fract\prog\dss-debutanizer\backend\core\best_xgb_model.pkl'

# Load the model package
model_package = joblib.load(MODEL_PATH)
model = model_package['model']
scaler_X = model_package['scaler_X']
scaler_Y = model_package['scaler_Y']
feature_names = model_package['feature_names']   # list of feature names in order

app = FastAPI(title="DC4 Debutanizer Prediction API")

class SensorData(BaseModel):
    readings: list[float]   # must contain exactly len(feature_names) numbers

@app.post("/predict")
def predict(data: SensorData):
    try:
        # 1. Check input length
        if len(data.readings) != len(feature_names):
            raise HTTPException(
                status_code=400,
                detail=f"Expected {len(feature_names)} features, got {len(data.readings)}"
            )

        # 2. Convert to numpy array and reshape
        X = np.array(data.readings).reshape(1, -1)

        # 3. Scale
        X_scaled = scaler_X.transform(X)

        # 4. Predict
        pred_scaled = model.predict(X_scaled)

        # 5. Inverse transform
        pred = scaler_Y.inverse_transform(pred_scaled)

        # 6. Return
        return {
            "energy": float(pred[0, 0]),
            "purity": float(pred[0, 1])
        }
    except Exception as e:
        # Log the full error to console
        print("ERROR in predict:")
        traceback.print_exc()
        # Return a 500 error with a generic message (or the specific error in dev)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def root():
    return {"message": "XGBoost model is ready", "features": feature_names}

# To run: uvicorn app:app --reload