"""
Data Exploration Notebook
Initial exploration of cricket match data
"""

import pandas as pd
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from features.data_loader import load_cricket_data
from features.feature_engineering import engineer_features

# Load sample data
print("Loading cricket data...")
df = load_cricket_data(data_dir="../data", match_type='T20', limit=50)

print(f"\nData shape: {df.shape}")
print(f"\nColumns: {df.columns.tolist()}")
print(f"\nFirst few rows:")
print(df.head())

print(f"\nMatch types: {df['match_type'].value_counts()}")
print(f"\nNumber of matches: {df['match_id'].nunique()}")
print(f"\nNumber of unique players: {df['batter'].nunique()} batters, {df['bowler'].nunique()} bowlers")

# Engineer features
print("\nEngineering features...")
df_features = engineer_features(df)

print(f"\nFeature engineering complete. New shape: {df_features.shape}")
print(f"\nNew columns added: {len(df_features.columns) - len(df.columns)}")

# Save sample processed data
df_features.to_csv("../data/processed_sample.csv", index=False)
print("\nSample processed data saved to data/processed_sample.csv")

