import pandas as pd
import os

folder = "dataset/raw"

files = [f for f in os.listdir(folder) if f.endswith(".csv")]

if not files:
    print("No CSV file found!")
else:
    for file in files:
        path = os.path.join(folder, file)

        df = pd.read_csv(path)

        print("\nDATASET NAME:", file)
        print("\nDataset Shape:", df.shape)

        print("\nColumn Names:")
        print(df.columns.tolist())

        print("\nFirst 5 Records:")
        print(df.head())

        print("\nMissing Values:")
        print(df.isnull().sum())