"""
Win Probability Model
Calculates the probability of batting team winning at each ball
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
import xgboost as xgb
import joblib
import os
from typing import Optional
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from features.data_loader import load_cricket_data
from features.feature_engineering import engineer_features


class WinProbabilityModel:
    """Win Probability Model for T20 cricket"""
    
    def __init__(self):
        self.model = None
        self.feature_cols = None
        
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for win probability prediction"""
        # Only use second innings data (where win/loss is determined)
        df_second = df[df['innings'] == 2].copy()
        
        if len(df_second) == 0:
            return pd.DataFrame(), pd.Series()
        
        # Calculate target from first innings
        targets = {}
        for match_id in df_second['match_id'].unique():
            first_inn = df[(df['match_id'] == match_id) & (df['innings'] == 1)]
            if len(first_inn) > 0:
                targets[match_id] = first_inn['total_runs'].max() + 1
        
        # Add target to second innings
        df_second['target'] = df_second['match_id'].map(targets)
        df_second['target'] = df_second['target'].fillna(0)
        
        # Calculate if team is winning at each ball
        df_second['runs_ahead'] = df_second['total_runs'] - df_second['target']
        df_second['is_winning'] = (df_second['runs_ahead'] >= 0).astype(int)
        
        # Feature columns
        feature_cols = [
            'over', 'ball', 'overs_remaining', 'balls_remaining',
            'total_runs', 'total_wickets', 'wickets_remaining',
            'current_run_rate', 'required_run_rate',
            'target', 'runs_needed', 'rrr_vs_crr',
            'pressure_score',
            'is_powerplay', 'is_middle', 'is_death',
            'batter_strike_rate_30', 'bowler_economy_30',
            'bowler_wickets_30'
        ]
        
        available_cols = [col for col in feature_cols if col in df_second.columns]
        
        X = df_second[available_cols].copy()
        X = X.fillna(0)
        X = X.replace([np.inf, -np.inf], 0)
        
        # Target: actual match outcome
        # Need to determine final outcome
        final_outcomes = {}
        for match_id, group in df_second.groupby('match_id'):
            final_row = group.iloc[-1]
            final_outcomes[match_id] = 1 if final_row['runs_ahead'] >= 0 else 0
        
        df_second['match_won'] = df_second['match_id'].map(final_outcomes)
        y = df_second['match_won']
        
        self.feature_cols = available_cols
        return X, y
    
    def train(self, X: pd.DataFrame, y: pd.Series, model_type: str = 'xgboost'):
        """Train win probability model"""
        print(f"\nTraining {model_type} Win Probability model...")
        print(f"Training samples: {len(X)}")
        print(f"Win rate: {y.mean():.4f}")
        
        if model_type == 'xgboost':
            self.model = xgb.XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                eval_metric='logloss'
            )
        elif model_type == 'random_forest':
            self.model = RandomForestClassifier(
                n_estimators=200,
                max_depth=10,
                random_state=42,
                class_weight='balanced'
            )
        else:  # gradient_boosting
            self.model = GradientBoostingClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                random_state=42
            )
        
        self.model.fit(X, y)
        print("Model training complete!")
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict win probability"""
        if self.model is None:
            raise ValueError("Model not trained.")
        return self.model.predict_proba(X)[:, 1]
    
    def save(self, filepath: str):
        """Save model"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'feature_cols': self.feature_cols
        }, filepath)
        print(f"Model saved to {filepath}")
    
    def load(self, filepath: str):
        """Load model"""
        data = joblib.load(filepath)
        self.model = data['model']
        self.feature_cols = data['feature_cols']
        print(f"Model loaded from {filepath}")


def train_win_probability_model(data_dir: str = "data", limit: Optional[int] = None):
    """Main training function for win probability"""
    print("=" * 60)
    print("WIN PROBABILITY MODEL TRAINING")
    print("=" * 60)
    
    # Load and engineer features
    print("\n1. Loading and engineering features...")
    df = load_cricket_data(data_dir=data_dir, match_type='T20', limit=limit)
    
    if df.empty:
        print("No data loaded.")
        return
    
    df_features = engineer_features(df)
    
    # Prepare features
    print("\n2. Preparing features...")
    model = WinProbabilityModel()
    X, y = model.prepare_features(df_features)
    
    if X.empty:
        print("No second innings data available.")
        return
    
    print(f"Feature matrix shape: {X.shape}")
    print(f"Win rate: {y.mean():.4f}")
    
    # Split data
    print("\n3. Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train model
    print("\n4. Training model...")
    model.train(X_train, y_train, model_type='xgboost')
    
    # Evaluate
    from sklearn.metrics import roc_auc_score, classification_report
    y_pred_proba = model.predict_proba(X_test)
    auc = roc_auc_score(y_test, y_pred_proba)
    
    print(f"\nModel Performance:")
    print(f"AUC-ROC: {auc:.4f}")
    
    # Save model
    model_dir = "models/saved_models"
    os.makedirs(model_dir, exist_ok=True)
    model_path = f"{model_dir}/win_probability_model.pkl"
    model.save(model_path)
    
    print(f"\n{'='*60}")
    print("TRAINING COMPLETE!")
    print(f"{'='*60}")
    
    return model


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train Win Probability Model')
    parser.add_argument('--data-dir', type=str, default='data', help='Data directory')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of matches')
    
    args = parser.parse_args()
    
    train_win_probability_model(data_dir=args.data_dir, limit=args.limit)

