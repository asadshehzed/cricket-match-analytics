"""
Batter vs Bowler Matchup Profiles
Creates head-to-head analysis matrices and matchup statistics
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional


class MatchupProfiles:
    """Generate batter vs bowler matchup profiles"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.matchup_matrix = None
        
    def create_matchup_matrix(self) -> pd.DataFrame:
        """Create comprehensive batter-bowler matchup matrix"""
        print("Creating matchup matrix...")
        
        matchup_stats = self.df.groupby(['batter', 'bowler']).agg({
            'ball': 'count',  # balls faced
            'batter_runs': 'sum',  # runs scored
            'is_wicket': 'sum',  # wickets
            'is_boundary': 'sum',  # boundaries
            'is_six': 'sum',  # sixes
            'is_dot_ball': 'sum',  # dot balls
            'runs': 'sum'  # total runs (including extras)
        }).reset_index()
        
        matchup_stats.columns = [
            'batter', 'bowler', 'balls', 'runs_scored', 'wickets',
            'boundaries', 'sixes', 'dot_balls', 'total_runs'
        ]
        
        # Calculate derived metrics
        matchup_stats['strike_rate'] = (
            matchup_stats['runs_scored'] / matchup_stats['balls'] * 100
        ).fillna(0)
        
        matchup_stats['average'] = (
            matchup_stats['runs_scored'] / matchup_stats['wickets']
        ).replace([np.inf, -np.inf], np.nan).fillna(matchup_stats['runs_scored'])
        
        matchup_stats['economy'] = (
            matchup_stats['total_runs'] / matchup_stats['balls'] * 6
        ).fillna(0)
        
        matchup_stats['boundary_rate'] = (
            matchup_stats['boundaries'] / matchup_stats['balls'] * 100
        ).fillna(0)
        
        matchup_stats['dot_ball_rate'] = (
            matchup_stats['dot_balls'] / matchup_stats['balls'] * 100
        ).fillna(0)
        
        matchup_stats['wicket_rate'] = (
            matchup_stats['wickets'] / matchup_stats['balls'] * 100
        ).fillna(0)
        
        self.matchup_matrix = matchup_stats
        print(f"Created matchup matrix with {len(matchup_stats)} unique matchups")
        
        return matchup_stats
    
    def get_batter_vs_bowler(self, batter: str, bowler: str) -> Optional[Dict]:
        """Get specific batter vs bowler matchup stats"""
        if self.matchup_matrix is None:
            self.create_matchup_matrix()
        
        matchup = self.matchup_matrix[
            (self.matchup_matrix['batter'] == batter) &
            (self.matchup_matrix['bowler'] == bowler)
        ]
        
        if len(matchup) == 0:
            return None
        
        return matchup.iloc[0].to_dict()
    
    def get_batter_matchups(self, batter: str, min_balls: int = 10) -> pd.DataFrame:
        """Get all matchups for a specific batter"""
        if self.matchup_matrix is None:
            self.create_matchup_matrix()
        
        batter_matchups = self.matchup_matrix[
            (self.matchup_matrix['batter'] == batter) &
            (self.matchup_matrix['balls'] >= min_balls)
        ].sort_values('strike_rate', ascending=False)
        
        return batter_matchups
    
    def get_bowler_matchups(self, bowler: str, min_balls: int = 10) -> pd.DataFrame:
        """Get all matchups for a specific bowler"""
        if self.matchup_matrix is None:
            self.create_matchup_matrix()
        
        bowler_matchups = self.matchup_matrix[
            (self.matchup_matrix['bowler'] == bowler) &
            (self.matchup_matrix['balls'] >= min_balls)
        ].sort_values('economy', ascending=True)
        
        return bowler_matchups
    
    def get_worst_matchups_for_batter(self, batter: str, min_balls: int = 10, 
                                       top_n: int = 5) -> pd.DataFrame:
        """Get worst matchups (lowest strike rate) for a batter"""
        matchups = self.get_batter_matchups(batter, min_balls)
        return matchups.head(top_n)
    
    def get_best_matchups_for_batter(self, batter: str, min_balls: int = 10,
                                      top_n: int = 5) -> pd.DataFrame:
        """Get best matchups (highest strike rate) for a batter"""
        matchups = self.get_batter_matchups(batter, min_balls)
        return matchups.tail(top_n).iloc[::-1]
    
    def get_worst_matchups_for_bowler(self, bowler: str, min_balls: int = 10,
                                       top_n: int = 5) -> pd.DataFrame:
        """Get worst matchups (highest economy) for a bowler"""
        matchups = self.get_bowler_matchups(bowler, min_balls)
        return matchups.tail(top_n).iloc[::-1]
    
    def get_best_matchups_for_bowler(self, bowler: str, min_balls: int = 10,
                                      top_n: int = 5) -> pd.DataFrame:
        """Get best matchups (lowest economy) for a bowler"""
        matchups = self.get_bowler_matchups(bowler, min_balls)
        return matchups.head(top_n)
    
    def save_matchup_matrix(self, filepath: str):
        """Save matchup matrix to CSV"""
        if self.matchup_matrix is None:
            self.create_matchup_matrix()
        
        self.matchup_matrix.to_csv(filepath, index=False)
        print(f"Matchup matrix saved to {filepath}")


def create_matchup_profiles(df: pd.DataFrame) -> MatchupProfiles:
    """Convenience function to create matchup profiles"""
    profiles = MatchupProfiles(df)
    profiles.create_matchup_matrix()
    return profiles

