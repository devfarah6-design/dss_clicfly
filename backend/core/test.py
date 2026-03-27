import requests
import numpy as np

# Generate 33 dummy values (replace with real sensor readings later)
dummy_readings = np.random.randn(33).tolist()

response = requests.post(
    "http://localhost:8000/predict",
    json={"readings": dummy_readings}
)
print(response.json())