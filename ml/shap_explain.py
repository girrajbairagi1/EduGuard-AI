
import joblib
import pandas as pd
import shap

from pathlib import Path

BASE_DIR = Path(__file__).parent

# Load model and test dataset
model = joblib.load(
    BASE_DIR / "models" / "dropout_model.pkl"
)

test_data = pd.read_csv(
    BASE_DIR / "dataset" / "test.csv"
)

X_test = test_data.drop(columns=["Target"])

# Explain a small sample
sample = X_test.sample(
    n=min(100, len(X_test)),
    random_state=42
)

print("Calculating SHAP values...")

explainer = shap.TreeExplainer(model)

shap_values = explainer.shap_values(sample)

print("\nSHAP calculation completed!")

print("Number of explained records:", len(sample))
print("Model classes:", model.classes_)

# Generate summary plot
shap.summary_plot(
    shap_values,
    sample,
    class_names=model.classes_,
    show=False
)

import matplotlib.pyplot as plt

plt.tight_layout()

output_path = BASE_DIR / "models" / "shap_summary.png"

plt.savefig(output_path, dpi=150, bbox_inches="tight")
plt.close()

print("\nSHAP summary saved at:", output_path)

