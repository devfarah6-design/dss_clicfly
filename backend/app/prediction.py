from app.model_loader import model_wrapper

def predict_energy_purity(readings):
    return model_wrapper.predict(readings)