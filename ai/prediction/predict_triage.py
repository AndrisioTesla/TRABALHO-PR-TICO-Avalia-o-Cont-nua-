import joblib
import numpy as np
import os
import pandas as pd

class TriagePredictor:
    def __init__(self, model_path="ai/trained_models/triage_classifier.pkl"):
        if not os.path.exists(model_path):
            raise FileNotFoundError("Modelo não encontrado. Execute o treino primeiro.")
        self.model = joblib.load(model_path)
    
    def predict(self, features: dict) -> str:
        # Tenta usar os nomes de feature que o modelo esperava (se disponível)
        default_values = {
            "age": 50,
            "fever": 0,
            "oxygen_sat": 95,
            "systolic_bp": 120,
            "diastolic_bp": 80,
            "heart_rate": 80,
            "pain_level": 0
        }

        if hasattr(self.model, "feature_names_in_"):
            # Construir DataFrame com colunas na ordem esperada pelo modelo
            cols = list(self.model.feature_names_in_)
            row = {c: features.get(c, default_values.get(c, 0)) for c in cols}
            df = pd.DataFrame([row], columns=cols)
            return self.model.predict(df)[0]
        else:
            # Fallback para array numpy em ordem conhecida
            input_array = np.array([[
                features.get("age", default_values["age"]),
                features.get("fever", default_values["fever"]),
                features.get("oxygen_sat", default_values["oxygen_sat"]),
                features.get("systolic_bp", default_values["systolic_bp"]),
                features.get("diastolic_bp", default_values["diastolic_bp"]),
                features.get("heart_rate", default_values["heart_rate"]),
                features.get("pain_level", default_values["pain_level"])
            ]])
            return self.model.predict(input_array)[0]