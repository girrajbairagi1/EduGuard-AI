import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent

# Load trained model
model = joblib.load(BASE_DIR / "models" / "dropout_model.pkl")

# Get feature importance
importance = pd.DataFrame(
    {"Feature": model.feature_names_in_, "Importance": model.feature_importances_}
)

importance = importance.sort_values(by="Importance", ascending=False)

print("\n===== FEATURE IMPORTANCE =====")
print(importance.to_string(index=False))

# Save results
importance.to_csv(BASE_DIR / "models" / "feature_importance.csv", index=False)

print("\nFeature importance saved successfully!")
