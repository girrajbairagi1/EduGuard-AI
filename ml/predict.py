
import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent

# Load trained model
model = joblib.load(BASE_DIR / "models" / "dropout_model.pkl")

# Input features (same 15 features used during training)
student_data = {
    "Course": 9238,
    "Application mode": 1,
    "Previous qualification": 1,
    "Previous qualification (grade)": 120,
    "Admission grade": 130,
    "Daytime/evening attendance\t": 1,
    "Debtor": 0,
    "Tuition fees up to date": 1,
    "Scholarship holder": 0,
    "Age at enrollment": 20,
    "Curricular units 1st sem (enrolled)": 6,
    "Curricular units 1st sem (evaluations)": 6,
    "Curricular units 1st sem (approved)": 5,
    "Curricular units 1st sem (grade)": 12,
    "Curricular units 1st sem (without evaluations)": 0
}

# Convert input into DataFrame
student_df = pd.DataFrame([student_data])

# Predict
prediction = model.predict(student_df)[0]
probabilities = model.predict_proba(student_df)[0]

print("\n===== EDUGUARD AI PREDICTION =====")
print("Predicted Outcome:", prediction)

print("\nPrediction Probabilities:")
for class_name, probability in zip(model.classes_, probabilities):
    print(f"{class_name}: {probability * 100:.2f}%")
