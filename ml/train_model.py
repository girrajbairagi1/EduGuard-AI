import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

BASE_DIR = Path(__file__).parent

# Load prepared datasets
train_data = pd.read_csv(BASE_DIR / "dataset" / "train.csv")
test_data = pd.read_csv(BASE_DIR / "dataset" / "test.csv")

X_train = train_data.drop(columns=["Target"])
y_train = train_data["Target"]

X_test = test_data.drop(columns=["Target"])
y_test = test_data["Target"]

# Create model
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=12,
    min_samples_split=5,
    random_state=42,
    class_weight="balanced",
)

# Train model
print("Training model...")

model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

# Evaluation
print("\n===== MODEL EVALUATION =====")

accuracy = accuracy_score(y_test, y_pred)

print("Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Save trained model
model_path = BASE_DIR / "models" / "dropout_model.pkl"

joblib.dump(model, model_path)

print("\nModel saved successfully!")
print("Location:", model_path)
