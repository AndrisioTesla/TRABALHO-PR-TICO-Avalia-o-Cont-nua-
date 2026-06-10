import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from ai.training.preprocess import generate_synthetic_data
import os

def train_if_needed():
    model_path = "ai/trained_models/triage_classifier.pkl"
    if os.path.exists(model_path):
        print("🤖 Modelo de IA já existe. Skipping treino.")
        return
    
    print("🧠 Treinando modelo de IA...")
    try:
        df = pd.read_csv("ai/dataset/patient_symptoms.csv")
    except FileNotFoundError:
        df = generate_synthetic_data(3000)
    
    X = df.drop("priority", axis=1)
    y = df["priority"]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    print(classification_report(y_test, y_pred))
    
    os.makedirs("ai/trained_models", exist_ok=True)
    joblib.dump(model, model_path)
    print("✅ Modelo salvo com sucesso!")