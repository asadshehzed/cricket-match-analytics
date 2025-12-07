"""
Data Loader Module for Cricsheet JSON Format
Loads and processes ball-by-ball cricket match data
"""

import json
import os
import pandas as pd
from typing import List, Dict, Optional
from tqdm import tqdm


class CricketDataLoader:
    """Load and parse Cricsheet format JSON files"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        
    def load_match(self, filepath: str) -> Dict:
        """Load a single match JSON file"""
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def parse_match_to_dataframe(self, match_data: Dict, match_id: Optional[str] = None) -> pd.DataFrame:
        """
        Convert a match JSON to ball-by-ball DataFrame
        
        Returns:
            DataFrame with columns: match_id, innings, over, ball, batter, bowler, 
            runs, wickets, extras, etc.
        """
        rows = []
        info = match_data.get('info', {})
        
        # Extract match metadata
        match_type = info.get('match_type', '')
        gender = info.get('gender', '')
        teams = info.get('teams', [])
        dates = info.get('dates', [])
        venue = info.get('venue', info.get('city', ''))
        
        # Only process T20 matches for this project
        if 'T20' not in match_type:
            return pd.DataFrame()
        
        innings_list = match_data.get('innings', [])
        
        for innings_num, innings in enumerate(innings_list):
            team = innings.get('team', '')
            overs = innings.get('overs', [])
            
            # Track match state
            total_runs = 0
            total_wickets = 0
            balls_bowled = 0
            
            for over_data in overs:
                over_num = over_data.get('over', 0)
                deliveries = over_data.get('deliveries', [])
                
                for ball_num, delivery in enumerate(deliveries):
                    ball = ball_num + 1
                    
                    # Extract delivery information
                    batter = delivery.get('batter', '')
                    bowler = delivery.get('bowler', '')
                    non_striker = delivery.get('non_striker', '')
                    runs_data = delivery.get('runs', {})
                    
                    runs = runs_data.get('total', 0)
                    batter_runs = runs_data.get('batter', 0)
                    extras = runs_data.get('extras', 0)
                    
                    # Check for wicket
                    wickets = delivery.get('wickets', [])
                    is_wicket = 1 if wickets else 0
                    
                    if wickets:
                        wicket_info = wickets[0]
                        wicket_kind = wicket_info.get('kind', '')
                        player_out = wicket_info.get('player_out', '')
                    else:
                        wicket_kind = None
                        player_out = None
                    
                    # Update match state
                    total_runs += runs
                    total_wickets += is_wicket
                    balls_bowled += 1
                    
                    # Calculate over and ball in match context
                    total_balls = over_num * 6 + ball
                    
                    # Calculate run rate
                    current_run_rate = (total_runs / balls_bowled * 6) if balls_bowled > 0 else 0
                    
                    row = {
                        'match_id': match_id if match_id else f"match_{id(match_data)}",
                        'match_type': match_type,
                        'gender': gender,
                        'team': team,
                        'innings': innings_num + 1,
                        'over': over_num,
                        'ball': ball,
                        'total_balls': total_balls,
                        'batter': batter,
                        'bowler': bowler,
                        'non_striker': non_striker,
                        'runs': runs,
                        'batter_runs': batter_runs,
                        'extras': extras,
                        'is_wicket': is_wicket,
                        'wicket_kind': wicket_kind,
                        'player_out': player_out,
                        'total_runs': total_runs,
                        'total_wickets': total_wickets,
                        'balls_bowled': balls_bowled,
                        'current_run_rate': current_run_rate,
                        'venue': venue,
                        'dates': dates[0] if dates else None
                    }
                    
                    rows.append(row)
        
        if not rows:
            return pd.DataFrame()
        
        df = pd.DataFrame(rows)
        return df
    
    def load_all_matches(self, match_type: str = 'T20', limit: Optional[int] = None) -> pd.DataFrame:
        """
        Load all matches from data directory
        
        Args:
            match_type: Filter by match type (default: 'T20')
            limit: Maximum number of matches to load (None = all)
        
        Returns:
            Combined DataFrame of all matches
        """
        json_files = [f for f in os.listdir(self.data_dir) if f.endswith('.json')]
        
        if limit:
            json_files = json_files[:limit]
        
        all_dfs = []
        
        print(f"Loading {len(json_files)} match files...")
        for filename in tqdm(json_files, desc="Processing matches"):
            try:
                filepath = os.path.join(self.data_dir, filename)
                match_data = self.load_match(filepath)
                match_id = filename.replace('.json', '')
                
                df = self.parse_match_to_dataframe(match_data, match_id=match_id)
                
                if not df.empty:
                    all_dfs.append(df)
            except Exception as e:
                print(f"Error processing {filename}: {e}")
                continue
        
        if not all_dfs:
            return pd.DataFrame()
        
        combined_df = pd.concat(all_dfs, ignore_index=True)
        print(f"\nLoaded {len(combined_df)} deliveries from {len(all_dfs)} matches")
        
        return combined_df


def load_cricket_data(data_dir: str = "data", match_type: str = 'T20', limit: Optional[int] = None) -> pd.DataFrame:
    """
    Convenience function to load cricket data
    
    Args:
        data_dir: Directory containing JSON match files
        match_type: Match type filter
        limit: Maximum number of matches to load
    
    Returns:
        Combined DataFrame of ball-by-ball data
    """
    loader = CricketDataLoader(data_dir)
    return loader.load_all_matches(match_type=match_type, limit=limit)

