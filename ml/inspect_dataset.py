import pandas as pd
from pathlib import Path

# Dataset path
file_path = Path(__file__).parent / "dataset" / "data.csv"

# Load dataset (UCI CSV uses semicolon separator)
df = pd.read_csv(file_path, sep=";")

print("\n========== DATASET INFORMATION ==========")

# Total rows and columns
print("\nDataset Shape:")
print(df.shape)

# Column names
print("\nColumn Names:")
print(df.columns.tolist())

# First five records
print("\nFirst 5 Records:")
print(df.head())

# Missing values
print("\nMissing Values:")
print(df.isnull().sum().sum())

# Target distribution
print("\nStudent Outcome Distribution:")
print(df["Target"].value_counts())

print("\n========== INSPECTION COMPLETED ==========")
