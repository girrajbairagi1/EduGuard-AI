import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

# Load dataset
BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "dataset" / "data.csv"

df = pd.read_csv(DATA_PATH, sep=";")

# Features available before or after first semester
features = [
    "Course",
    "Application mode",
    "Previous qualification",
    "Previous qualification (grade)",
    "Admission grade",
    "Daytime/evening attendance\t",
    "Debtor",
    "Tuition fees up to date",
    "Scholarship holder",
    "Age at enrollment",
    "Curricular units 1st sem (enrolled)",
    "Curricular units 1st sem (evaluations)",
    "Curricular units 1st sem (approved)",
    "Curricular units 1st sem (grade)",
    "Curricular units 1st sem (without evaluations)",
]

X = df[features]
y = df["Target"]

# Split: 80% training, 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

# Save split datasets
train_data = X_train.copy()
train_data["Target"] = y_train

test_data = X_test.copy()
test_data["Target"] = y_test

train_data.to_csv(BASE_DIR / "dataset" / "train.csv", index=False)
test_data.to_csv(BASE_DIR / "dataset" / "test.csv", index=False)

print("===== DATA PREPARATION COMPLETED =====")
print("Total records:", len(df))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nTraining target distribution:")
print(y_train.value_counts())

print("\nTesting target distribution:")
print(y_test.value_counts())

print("\nFiles saved successfully!")
