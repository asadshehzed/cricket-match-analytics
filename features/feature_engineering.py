"""
Ball-by-Ball Feature Engineering Module
Creates comprehensive features for cricket analytics models
"""

import pandas as pd
import numpy as np
from typing import Optional


class CricketFeatureEngineer:
    """Engineer features from ball-by-ball cricket data"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.features_df = None
    
    def engineer_all_features(self) -> pd.DataFrame:
        """Apply all feature engineering steps"""
        print("Engineering match state features...")
        self._add_match_state_features()
        
        print("Engineering pressure features...")
        self._add_pressure_features()
        
        print("Engineering player form features...")
        self._add_player_form_features()
        
        print("Engineering contextual features...")
        self._add_contextual_features()
        
        print("Engineering matchup features...")
        self._add_matchup_features()
        
        print(f"Feature engineering complete. Shape: {self.features_df.shape}")
        return self.features_df
    
    def _add_match_state_features(self):
        """Add basic match state variables"""
        df = self.df.copy()
        
        # Match phase (Powerplay: 0-5, Middle: 6-14, Death: 15+)
        df['phase'] = df['over'].apply(lambda x: 
            'Powerplay' if x < 6 else ('Middle' if x < 15 else 'Death'))
        
        df['is_powerplay'] = (df['over'] < 6).astype(int)
        df['is_middle'] = ((df['over'] >= 6) & (df['over'] < 15)).astype(int)
        df['is_death'] = (df['over'] >= 15).astype(int)
        
        # Overs and balls remaining (assuming T20 = 20 overs)
        df['overs_remaining'] = 20 - df['over'] - (df['ball'] / 6)
        df['balls_remaining'] = (20 * 6) - df['total_balls']
        
        # Wickets remaining
        df['wickets_remaining'] = 10 - df['total_wickets']
        
        # Run rate metrics
        df['runs_per_over'] = df['current_run_rate']
        
        self.features_df = df
    
    def _add_pressure_features(self):
        """Add contextual pressure variables"""
        df = self.features_df.copy()
        
        # Group by match and innings to calculate required run rate
        df['required_run_rate'] = np.nan
        df['runs_needed'] = np.nan
        
        for (match_id, innings), group in df.groupby(['match_id', 'innings']):
            if len(group) == 0:
                continue
            
            # For first innings, pressure is lower (no target)
            if group.iloc[0]['innings'] == 1:
                df.loc[group.index, 'required_run_rate'] = 0
                df.loc[group.index, 'runs_needed'] = 0
                continue
            
            # For second innings, calculate required run rate
            # Need to get target from first innings
            first_innings = df[(df['match_id'] == match_id) & (df['innings'] == 1)]
            if len(first_innings) > 0:
                target = first_innings['total_runs'].max() + 1
                
                for idx in group.index:
                    current_runs = df.loc[idx, 'total_runs']
                    balls_left = df.loc[idx, 'balls_remaining']
                    runs_needed = target - current_runs
                    
                    df.loc[idx, 'runs_needed'] = runs_needed
                    df.loc[idx, 'required_run_rate'] = (runs_needed / balls_left * 6) if balls_left > 0 else 999
        
        # Pressure index components
        df['runs_needed_last_12'] = df['runs_needed']  # Simplified, can be improved
        df['rrr_vs_crr'] = df['required_run_rate'] - df['current_run_rate']
        df['rrr_vs_crr'] = df['rrr_vs_crr'].fillna(0)
        
        # Wickets in last 2 overs (simplified)
        df['wickets_last_2_overs'] = 0
        for (match_id, innings), group in df.groupby(['match_id', 'innings']):
            for idx in group.index:
                over_num = df.loc[idx, 'over']
                recent = group[(group['over'] >= max(0, over_num - 2)) & (group['over'] <= over_num)]
                df.loc[idx, 'wickets_last_2_overs'] = recent['is_wicket'].sum() - df.loc[idx, 'is_wicket']
        
        # Pressure score (0-100)
        # Normalize various components
        df['pressure_score'] = 0
        
        # RRR vs CRR component (0-40 points)
        rrr_component = np.clip(df['rrr_vs_crr'] * 5, 0, 40)
        
        # Overs remaining component (0-30 points) - less overs = more pressure
        overs_component = np.clip((20 - df['overs_remaining']) * 1.5, 0, 30)
        
        # Wickets remaining component (0-30 points) - fewer wickets = more pressure
        wickets_component = np.clip((10 - df['wickets_remaining']) * 3, 0, 30)
        
        df['pressure_score'] = rrr_component + overs_component + wickets_component
        df['pressure_score'] = np.clip(df['pressure_score'], 0, 100)
        
        # Phase multiplier (Death overs = more pressure)
        df.loc[df['is_death'] == 1, 'pressure_score'] *= 1.2
        df['pressure_score'] = np.clip(df['pressure_score'], 0, 100)
        
        self.features_df = df
    
    def _add_player_form_features(self):
        """Add rolling form metrics for batters and bowlers"""
        df = self.features_df.copy()
        
        # Sort by match, innings, over, ball for proper rolling calculations
        df = df.sort_values(['match_id', 'innings', 'over', 'ball']).reset_index(drop=True)
        
        # Batter rolling strike rate (last 30 balls)
        df['batter_balls_faced'] = 1  # Each row is a ball faced
        df['batter_runs_scored'] = df['batter_runs']
        
        # Group by batter to calculate rolling stats
        df['batter_strike_rate_30'] = np.nan
        df['batter_avg_30'] = np.nan
        
        for batter, group in df.groupby('batter'):
            if len(group) < 30:
                continue
            
            # Calculate rolling strike rate
            rolling_runs = group['batter_runs_scored'].rolling(window=30, min_periods=1).sum()
            rolling_balls = group['batter_balls_faced'].rolling(window=30, min_periods=1).sum()
            strike_rate = (rolling_runs / rolling_balls * 100).fillna(0)
            
            df.loc[group.index, 'batter_strike_rate_30'] = strike_rate.values
        
        # Bowler rolling economy (last 30 balls)
        df['bowler_runs_conceded'] = df['runs']
        df['bowler_balls_bowled'] = 1
        
        df['bowler_economy_30'] = np.nan
        df['bowler_dot_ball_pct_30'] = np.nan
        df['bowler_wickets_30'] = np.nan
        
        for bowler, group in df.groupby('bowler'):
            if len(group) < 30:
                continue
            
            # Rolling economy
            rolling_runs = group['bowler_runs_conceded'].rolling(window=30, min_periods=1).sum()
            rolling_balls = group['bowler_balls_bowled'].rolling(window=30, min_periods=1).sum()
            economy = (rolling_runs / rolling_balls * 6).fillna(0)
            
            df.loc[group.index, 'bowler_economy_30'] = economy.values
            
            # Rolling dot ball percentage
            rolling_dots = (group['runs'] == 0).rolling(window=30, min_periods=1).sum()
            dot_pct = (rolling_dots / 30 * 100).fillna(0)
            
            df.loc[group.index, 'bowler_dot_ball_pct_30'] = dot_pct.values
            
            # Rolling wickets
            rolling_wickets = group['is_wicket'].rolling(window=30, min_periods=1).sum()
            df.loc[group.index, 'bowler_wickets_30'] = rolling_wickets.values
        
        self.features_df = df
    
    def _add_contextual_features(self):
        """Add additional contextual features"""
        df = self.features_df.copy()
        
        # Ball number in over
        df['ball_in_over'] = df['ball']
        
        # Is it the first/last ball of over?
        df['is_first_ball'] = (df['ball'] == 1).astype(int)
        df['is_last_ball'] = (df['ball'] == 6).astype(int)
        
        # Boundary indicators
        df['is_boundary'] = (df['runs'] >= 4).astype(int)
        df['is_six'] = (df['runs'] == 6).astype(int)
        df['is_four'] = ((df['runs'] == 4) & (df['runs'] != 6)).astype(int)
        
        # Dot ball
        df['is_dot_ball'] = (df['runs'] == 0).astype(int)
        
        # Fill NaN values in form features with 0 or mean
        form_cols = ['batter_strike_rate_30', 'bowler_economy_30', 
                     'bowler_dot_ball_pct_30', 'bowler_wickets_30']
        
        for col in form_cols:
            if col in df.columns:
                df[col] = df[col].fillna(df[col].median() if df[col].notna().sum() > 0 else 0)
        
        self.features_df = df
    
    def _add_matchup_features(self):
        """Add batter-bowler matchup features"""
        df = self.features_df.copy()
        
        # Create matchup key
        df['matchup'] = df['batter'] + '_vs_' + df['bowler']
        
        # Historical matchup stats (will be calculated in a separate pass)
        # For now, add placeholder columns
        df['matchup_balls'] = 0
        df['matchup_runs'] = 0
        df['matchup_wickets'] = 0
        df['matchup_strike_rate'] = 0
        df['matchup_avg'] = 0
        
        # Calculate historical matchup stats
        matchup_stats = df.groupby('matchup').agg({
            'batter_runs': ['count', 'sum'],
            'is_wicket': 'sum'
        }).reset_index()
        
        matchup_stats.columns = ['matchup', 'matchup_balls_total', 
                                  'matchup_runs_total', 'matchup_wickets_total']
        
        matchup_stats['matchup_strike_rate_total'] = (
            matchup_stats['matchup_runs_total'] / matchup_stats['matchup_balls_total'] * 100
        )
        matchup_stats['matchup_avg_total'] = (
            matchup_stats['matchup_runs_total'] / matchup_stats['matchup_wickets_total']
        ).replace([np.inf, -np.inf], 0).fillna(0)
        
        # Merge back (this is simplified - ideally we'd use expanding window)
        df = df.merge(matchup_stats[['matchup', 'matchup_strike_rate_total', 
                                     'matchup_avg_total']], 
                     on='matchup', how='left')
        
        df['matchup_strike_rate'] = df['matchup_strike_rate_total'].fillna(0)
        df['matchup_avg'] = df['matchup_avg_total'].fillna(0)
        
        self.features_df = df
    
    def get_features(self) -> pd.DataFrame:
        """Return the engineered features DataFrame"""
        if self.features_df is None:
            self.engineer_all_features()
        return self.features_df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convenience function to engineer all features
    
    Args:
        df: Raw ball-by-ball DataFrame
    
    Returns:
        DataFrame with all engineered features
    """
    engineer = CricketFeatureEngineer(df)
    return engineer.engineer_all_features()

