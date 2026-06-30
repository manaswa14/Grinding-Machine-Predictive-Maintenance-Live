import joblib
import pandas as pd
from src.data_loader import load_data

# Load trained model
model = joblib.load("models/machine_health_model.pkl")


import joblib
import pandas as pd

# Load trained model
model = joblib.load("models/machine_health_model.pkl")


def predict_health(voltage, current, frequency, kw, kva, pf):

    sample = pd.DataFrame({
        "Voltage": [voltage],
        "Current": [current],
        "Frequency": [frequency],
        "kW": [kw],
        "kVA": [kva],
        "PowerFactor": [pf]
    })

    # Prediction
    prediction = model.predict(sample)[0]

    # Prediction Confidence
    probabilities = model.predict_proba(sample)[0]
    confidence = max(probabilities) * 100

    # Asset Health Index
    if prediction == "Healthy":
        ahi = confidence

        recommendation = (
            "Machine operating normally. "
            "Continue regular monitoring."
        )

        alert_level = "green"

    elif prediction == "Early Wear":

        ahi = confidence * 0.7

        recommendation = (
            "Bearing wear detected. "
            "Inspect lubrication and schedule maintenance."
        )

        alert_level = "yellow"

    else:

        ahi = 100 - confidence

        recommendation = (
            "Possible bearing failure. "
            "Immediate inspection recommended."
        )

        alert_level = "red"

    return {

        "prediction": prediction,

        "confidence": confidence,

        "ahi": ahi,

        "recommendation": recommendation,

        "alert_level": alert_level

    }


# Load dataset

