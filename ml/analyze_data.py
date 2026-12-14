import pandas as pd
from pathlib import Path

file_path = Path(__file__).parent / "dataset" / "data.csv"

df = pd.read_csv(file_path, sep=";")

print("\n===== DATASET SHAPE =====")
print(df.shape)

print("\n===== DATA TYPES =====")
print(df.dtypes)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum().sort_values(ascending=False).head(10))

print("\n===== TARGET COUNTS =====")
print(df["Target"].value_counts())

print("\n===== ACADEMIC FEATURES =====")

features = [
    "Curricular units 1st sem (approved)",
    "Curricular units 1st sem (grade)",
    "Curricular units 2nd sem (approved)",
    "Curricular units 2nd sem (grade)",
]

print(df[features].describe())

print("\n===== ANALYSIS COMPLETED =====")
