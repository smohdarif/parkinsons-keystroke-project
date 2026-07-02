import pandas as pd
df = pd.read_csv('data/processed/master_dataset.csv')
print("Labels in dataset:")
print(df['label'].value_counts())
print("\nUnique labels:")
print(df['label'].unique())
