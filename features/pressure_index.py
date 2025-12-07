"""
Pressure Index Calculator
Enhanced pressure calculations for match situations
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict


class PressureIndexCalculator:
    """Calculate comprehensive pressure index for cricket matches"""
    
    @staticmethod
    def calculate_pressure_score(df: pd.DataFrame) -> pd.Series:
        """
        Calculate pressure score (0-100) for each delivery
        
        Components:
        - Required run rate vs current run rate (0-40 points)
        - Overs remaining (0-30 points)
        - Wickets remaining (0-30 points)
        - Match phase multiplier
        """
        pressure_scores = pd.Series(0.0, index=df.index)
        
        # For first innings, pressure is generally lower
        first_inn_mask = df['innings'] == 1
        second_inn_mask = df['innings'] == 2
        
        # RRR vs CRR component (only for second innings)
        rrr_component = pd.Series(0.0, index=df.index)
        rrr_component[second_inn_mask] = np.clip(
            df.loc[second_inn_mask, 'rrr_vs_crr'] * 5, 0, 40
        )
        
        # Overs remaining component (less overs = more pressure)
        overs_component = np.clip((20 - df['overs_remaining']) * 1.5, 0, 30)
        
        # Wickets remaining component (fewer wickets = more pressure)
        wickets_component = np.clip((10 - df['wickets_remaining']) * 3, 0, 30)
        
        # Base pressure score
        pressure_scores = rrr_component + overs_component + wickets_component
        
        # Phase multipliers
        pressure_scores[df['is_death'] == 1] *= 1.2
        pressure_scores[df['is_powerplay'] == 1] *= 0.9
        
        # Normalize to 0-100
        pressure_scores = np.clip(pressure_scores, 0, 100)
        
        return pressure_scores
    
    @staticmethod
    def calculate_batter_pressure_performance(df: pd.DataFrame) -> pd.DataFrame:
        """Calculate batter performance under different pressure levels"""
        df_copy = df.copy()
        
        # Bin pressure scores
        df_copy['pressure_bin'] = pd.cut(
            df_copy['pressure_score'],
            bins=[0, 25, 50, 75, 100],
            labels=['Low', 'Medium', 'High', 'Very High']
        )
        
        # Calculate performance metrics by pressure
        pressure_stats = df_copy.groupby(['batter', 'pressure_bin']).agg({
            'batter_runs': ['sum', 'count', 'mean'],
            'is_wicket': 'sum',
            'is_boundary': 'sum'
        }).reset_index()
        
        pressure_stats.columns = [
            'batter', 'pressure_bin', 'total_runs', 'balls_faced',
            'avg_runs_per_ball', 'wickets', 'boundaries'
        ]
        
        pressure_stats['strike_rate'] = (
            pressure_stats['total_runs'] / pressure_stats['balls_faced'] * 100
        )
        
        pressure_stats['dismissal_rate'] = (
            pressure_stats['wickets'] / pressure_stats['balls_faced'] * 100
        )
        
        pressure_stats['boundary_rate'] = (
            pressure_stats['boundaries'] / pressure_stats['balls_faced'] * 100
        )
        
        return pressure_stats
    
    @staticmethod
    def calculate_bowler_pressure_performance(df: pd.DataFrame) -> pd.DataFrame:
        """Calculate bowler performance under different pressure levels"""
        df_copy = df.copy()
        
        # Bin pressure scores
        df_copy['pressure_bin'] = pd.cut(
            df_copy['pressure_score'],
            bins=[0, 25, 50, 75, 100],
            labels=['Low', 'Medium', 'High', 'Very High']
        )
        
        # Calculate performance metrics by pressure
        pressure_stats = df_copy.groupby(['bowler', 'pressure_bin']).agg({
            'runs': ['sum', 'count'],
            'is_wicket': 'sum',
            'is_dot_ball': 'sum'
        }).reset_index()
        
        pressure_stats.columns = [
            'bowler', 'pressure_bin', 'runs_conceded', 'balls_bowled',
            'wickets', 'dot_balls'
        ]
        
        pressure_stats['economy'] = (
            pressure_stats['runs_conceded'] / pressure_stats['balls_bowled'] * 6
        )
        
        pressure_stats['wicket_rate'] = (
            pressure_stats['wickets'] / pressure_stats['balls_bowled'] * 100
        )
        
        pressure_stats['dot_ball_rate'] = (
            pressure_stats['dot_balls'] / pressure_stats['balls_bowled'] * 100
        )
        
        return pressure_stats
    
    @staticmethod
    def identify_pressure_players(df: pd.DataFrame, min_balls: int = 30) -> Dict:
        """
        Identify players who perform well/poorly under pressure
        
        Returns:
            Dictionary with 'finishers' (good under pressure) and 
            'chokers' (poor under pressure)
        """
        batter_perf = PressureIndexCalculator.calculate_batter_pressure_performance(df)
        
        # Filter to players with sufficient data
        batter_totals = batter_perf.groupby('batter')['balls_faced'].sum()
        valid_batters = batter_totals[batter_totals >= min_balls].index
        
        # Calculate pressure performance differential
        pressure_diffs = []
        
        for batter in valid_batters:
            batter_data = batter_perf[batter_perf['batter'] == batter]
            
            low_pressure = batter_data[batter_data['pressure_bin'] == 'Low']
            high_pressure = batter_data[batter_data['pressure_bin'].isin(['High', 'Very High'])]
            
            if len(low_pressure) > 0 and len(high_pressure) > 0:
                low_sr = low_pressure['strike_rate'].iloc[0]
                high_sr = high_pressure['strike_rate'].mean()
                
                diff = high_sr - low_sr
                pressure_diffs.append({
                    'batter': batter,
                    'low_pressure_sr': low_sr,
                    'high_pressure_sr': high_sr,
                    'pressure_differential': diff
                })
        
        pressure_df = pd.DataFrame(pressure_diffs)
        pressure_df = pressure_df.sort_values('pressure_differential', ascending=False)
        
        # Finishers: perform better under pressure
        finishers = pressure_df.head(10)
        
        # Chokers: perform worse under pressure
        chokers = pressure_df.tail(10)
        
        return {
            'finishers': finishers,
            'chokers': chokers,
            'all_players': pressure_df
        }


# Convenience function
def calculate_pressure_index(df: pd.DataFrame) -> pd.Series:
    """Calculate pressure index for dataframe"""
    return PressureIndexCalculator.calculate_pressure_score(df)

