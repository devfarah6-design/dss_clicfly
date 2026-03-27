import joblib
from app.config import settings
import os
os.environ["XGB_DISABLE_GPU"] = "1"

class ModelWrapper:
    def __init__(self):
        if os.path.exists(settings.MODEL_PATH):
            self.package = joblib.load(settings.MODEL_PATH)
            self.model = self.package['model']
            self.scaler_X = self.package['scaler_X']
            self.scaler_Y = self.package['scaler_Y']
            self.feature_names = self.package['feature_names']
            self.ready = True
            print("✓ Model loaded successfully")
        else:
            self.ready = False
            print("⚠ Model file not found — using dummy predictions")

    def predict(self, readings):
        if not self.ready:
            # Dummy response until real model is provided
            return {"energy": 0.42, "purity": 95.5}
        import numpy as np
        X = np.array(readings).reshape(1, -1)
        X_scaled = self.scaler_X.transform(X)
        pred_scaled = self.model.predict(X_scaled)
        pred = self.scaler_Y.inverse_transform(pred_scaled)
        return {"energy": float(pred[0,0]), "purity": float(pred[0,1])}

model_wrapper = ModelWrapper()
