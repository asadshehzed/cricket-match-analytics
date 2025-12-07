"""
Expected Wickets (xW) Model Training
Predicts the probability of a wicket on each delivery
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve, classification_report, confusion_matrix
from typing import Optional
import xgboost as xgb
try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
import joblib
import os
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from features.data_loader import load_cricket_data
from features.feature_engineering import engineer_features


class ExpectedWicketsModel:
    """Expected Wickets Model using XGBoost and LightGBM"""
    
    def __init__(self):
        self.model = None
        self.feature_importance = None
        self.feature_cols = None
        
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Select and prepare features for training"""
        # Select feature columns
        feature_cols = [
            # Match state
            'over', 'ball', 'total_balls', 'overs_remaining', 'balls_remaining',
            'total_wickets', 'wickets_remaining',
            
            # Run rate metrics
            'current_run_rate', 'required_run_rate', 'runs_needed',
            'rrr_vs_crr',
            
            # Phase indicators
            'is_powerplay', 'is_middle', 'is_death',
            
            # Pressure metrics
            'pressure_score', 'runs_needed_last_12', 'wickets_last_2_overs',
            
            # Player form
            'batter_strike_rate_30', 'bowler_economy_30',
            'bowler_dot_ball_pct_30', 'bowler_wickets_30',
            
            # Contextual
            'ball_in_over', 'is_first_ball', 'is_last_ball',
            'is_boundary', 'is_dot_ball',
            
            # Matchup
            'matchup_strike_rate', 'matchup_avg'
        ]
        
        # Filter to columns that exist
        available_cols = [col for col in feature_cols if col in df.columns]
        
        # Create feature matrix
        X = df[available_cols].copy()
        
        # Fill NaN values
        X = X.fillna(0)
        
        # Replace inf values
        X = X.replace([np.inf, -np.inf], 0)
        
        self.feature_cols = available_cols
        return X
    
    def train(self, X: pd.DataFrame, y: pd.Series, model_type: str = 'xgboost'):
        """
        Train the Expected Wickets model
        
        Args:
            X: Feature matrix
            y: Target (is_wicket: 0 or 1)
            model_type: 'xgboost', 'lightgbm', or 'logistic'
        """
        print(f"\nTraining {model_type} model...")
        print(f"Training samples: {len(X)}")
        print(f"Wicket rate: {y.mean():.4f}")
        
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
        elif model_type == 'lightgbm':
            self.model = lgb.LGBMClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                verbose=-1
            )
        else:  # logistic
            self.model = LogisticRegression(
                max_iter=1000,
                random_state=42,
                class_weight='balanced'
            )
        
        self.model.fit(X, y)
        
        # Get feature importance
        if hasattr(self.model, 'feature_importances_'):
            self.feature_importance = pd.DataFrame({
                'feature': self.feature_cols,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
        
        print("Model training complete!")
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict wicket probability"""
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        return self.model.predict_proba(X)[:, 1]
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict wicket (binary)"""
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        return self.model.predict(X)
    
    def evaluate(self, X: pd.DataFrame, y: pd.Series) -> dict:
        """Evaluate model performance"""
        y_pred_proba = self.predict_proba(X)
        y_pred = self.predict(X)
        
        auc = roc_auc_score(y, y_pred_proba)
        
        print(f"\nModel Evaluation:")
        print(f"AUC-ROC: {auc:.4f}")
        print("\nClassification Report:")
        print(classification_report(y, y_pred))
        
        return {
            'auc': auc,
            'classification_report': classification_report(y, y_pred, output_dict=True),
            'confusion_matrix': confusion_matrix(y, y_pred).tolist()
        }
    
    def save(self, filepath: str):
        """Save model and metadata"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'feature_cols': self.feature_cols,
            'feature_importance': self.feature_importance
        }, filepath)
        print(f"Model saved to {filepath}")
    
    def load(self, filepath: str):
        """Load model and metadata"""
        data = joblib.load(filepath)
        self.model = data['model']
        self.feature_cols = data['feature_cols']
        self.feature_importance = data.get('feature_importance', None)
        print(f"Model loaded from {filepath}")


def train_xw_model(data_dir: str = "data", limit: Optional[int] = None):
    """Main training function"""
    print("=" * 60)
    print("EXPECTED WICKETS (xW) MODEL TRAINING")
    print("=" * 60)
    
    # Load data
    print("\n1. Loading cricket data...")
    df = load_cricket_data(data_dir=data_dir, match_type='T20', limit=limit)
    
    if df.empty:
        print("No data loaded. Please check data directory.")
        return
    
    print(f"Loaded {len(df)} deliveries")
    
    # Engineer features
    print("\n2. Engineering features...")
    df_features = engineer_features(df)
    
    # Prepare features and target
    print("\n3. Preparing features...")
    model = ExpectedWicketsModel()
    X = model.prepare_features(df_features)
    y = df_features['is_wicket'].copy()
    
    # Filter out rows with missing target
    valid_mask = ~y.isna()
    X = X[valid_mask]
    y = y[valid_mask]
    
    print(f"Feature matrix shape: {X.shape}")
    print(f"Wicket rate: {y.mean():.4f}")
    
    # Split data
    print("\n4. Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Train set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Train multiple models
    models = {}
    
    model_types = ['logistic', 'xgboost']
    if LIGHTGBM_AVAILABLE:
        model_types.append('lightgbm')
    else:
        print("\n[WARNING] LightGBM not available, skipping LightGBM model")
    
    for model_type in model_types:
        print(f"\n{'='*60}")
        print(f"Training {model_type.upper()} model")
        print(f"{'='*60}")
        
        try:
            xw_model = ExpectedWicketsModel()
            xw_model.feature_cols = model.feature_cols
            xw_model.train(X_train, y_train, model_type=model_type)
            
            # Evaluate
            results = xw_model.evaluate(X_test, y_test)
            
            # Save model
            model_dir = "models/saved_models"
            os.makedirs(model_dir, exist_ok=True)
            model_path = f"{model_dir}/xw_model_{model_type}.pkl"
            xw_model.save(model_path)
            
            models[model_type] = {
                'model': xw_model,
                'results': results,
                'feature_importance': xw_model.feature_importance
            }
        except Exception as e:
            print(f"[ERROR] Failed to train {model_type} model: {e}")
            continue
    
    # Print feature importance from best model (XGBoost)
    if 'xgboost' in models:
        print(f"\n{'='*60}")
        print("TOP 15 FEATURE IMPORTANCE (XGBoost)")
        print(f"{'='*60}")
        print(models['xgboost']['feature_importance'].head(15).to_string(index=False))
    
    print(f"\n{'='*60}")
    print("TRAINING COMPLETE!")
    print(f"{'='*60}")
    
    return models


if __name__ == "__main__":
    import argparse
    from typing import Optional
    
    parser = argparse.ArgumentParser(description='Train Expected Wickets Model')
    parser.add_argument('--data-dir', type=str, default='data', help='Data directory')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of matches')
    
    args = parser.parse_args()
    
    train_xw_model(data_dir=args.data_dir, limit=args.limit)

