import pandas as pd
import numpy as np
import os

def generate_synthetic_data(n=2000):
    np.random.seed(42)
    data = []
    for _ in range(n):
        age = np.random.randint(0, 100)
        fever = np.random.choice([0, 1, 2], p=[0.5, 0.3, 0.2])
        oxygen_sat = np.random.randint(70, 100)
        systolic_bp = np.random.randint(80, 200)
        diastolic_bp = np.random.randint(50, 120)
        heart_rate = np.random.randint(50, 150)
        pain_level = np.random.randint(0, 11)
        
        if oxygen_sat < 90 or systolic_bp > 180 or heart_rate > 130 or pain_level >= 8:
            priority = "Emergência"
        elif oxygen_sat < 94 or fever >= 2 or heart_rate > 110 or pain_level >= 5:
            priority = "Urgente"
        else:
            priority = "Normal"
        
        data.append([age, fever, oxygen_sat, systolic_bp, diastolic_bp, heart_rate, pain_level, priority])
    
    columns = ["age", "fever", "oxygen_sat", "systolic_bp", "diastolic_bp", "heart_rate", "pain_level", "priority"]
    df = pd.DataFrame(data, columns=columns)
    os.makedirs("ai/dataset", exist_ok=True)
    df.to_csv("ai/dataset/patient_symptoms.csv", index=False)
    return df