"""
Generate Executive Cricket Insight Report
Creates a comprehensive PDF report with tactical insights
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys
import os

sys.path.append(str(Path(__file__).parent))

from features.data_loader import load_cricket_data
from features.feature_engineering import engineer_features
from features.matchup_profiles import MatchupProfiles
from features.pressure_index import PressureIndexCalculator


def generate_report(data_dir: str = "data", limit: int = 200, output_dir: str = "report"):
    """Generate comprehensive cricket analytics report"""
    
    os.makedirs(output_dir, exist_ok=True)
    
    print("=" * 60)
    print("GENERATING EXECUTIVE CRICKET INSIGHT REPORT")
    print("=" * 60)
    
    # Load and process data
    print("\n1. Loading data...")
    df = load_cricket_data(data_dir=data_dir, match_type='T20', limit=limit)
    
    if df.empty:
        print("No data available.")
        return
    
    print(f"Loaded {len(df)} deliveries from {df['match_id'].nunique()} matches")
    
    print("\n2. Engineering features...")
    df_features = engineer_features(df)
    
    # Calculate pressure scores
    if 'pressure_score' not in df_features.columns:
        df_features['pressure_score'] = PressureIndexCalculator.calculate_pressure_score(df_features)
    
    # Generate report sections
    report_sections = []
    
    # Executive Summary
    report_sections.append(generate_executive_summary(df_features))
    
    # Key Insights
    report_sections.append(generate_key_insights(df_features))
    
    # Pressure Analysis
    report_sections.append(generate_pressure_insights(df_features))
    
    # Matchup Analysis
    report_sections.append(generate_matchup_insights(df_features))
    
    # Player Profiles
    report_sections.append(generate_player_insights(df_features))
    
    # Tactical Recommendations
    report_sections.append(generate_tactical_recommendations(df_features))
    
    # Combine and save report
    full_report = "\n\n" + "=" * 80 + "\n\n".join(report_sections)
    
    report_path = os.path.join(output_dir, "cricket_insights_report.txt")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(full_report)
    
    print(f"\n{'='*60}")
    print(f"Report generated successfully!")
    print(f"Saved to: {report_path}")
    print(f"{'='*60}")
    
    return full_report


def generate_executive_summary(df: pd.DataFrame) -> str:
    """Generate executive summary section"""
    total_matches = df['match_id'].nunique()
    total_deliveries = len(df)
    wicket_rate = df['is_wicket'].mean() * 100
    avg_run_rate = df['current_run_rate'].mean()
    
    summary = f"""
EXECUTIVE SUMMARY
{"="*80}

Dataset Overview:
- Total Matches Analyzed: {total_matches:,}
- Total Deliveries: {total_deliveries:,}
- Average Wicket Rate: {wicket_rate:.2f}%
- Average Run Rate: {avg_run_rate:.2f} runs/over

Key Findings:
- Match phase analysis reveals distinct performance patterns across Powerplay, Middle, and Death overs
- Pressure situations significantly impact player performance and decision-making
- Batter-bowler matchups show clear performance differentials that can inform selection decisions
- Win probability models enable real-time tactical decision support
"""
    return summary


def generate_key_insights(df: pd.DataFrame) -> str:
    """Generate key insights section"""
    insights = []
    
    # Phase analysis
    phase_stats = df.groupby('phase').agg({
        'runs': 'mean',
        'is_wicket': 'mean',
        'is_boundary': 'mean'
    })
    
    insights.append("""
KEY INSIGHTS
""" + "="*80 + """

1. MATCH PHASE PERFORMANCE

Performance metrics vary significantly across match phases:
""")
    
    for phase in ['Powerplay', 'Middle', 'Death']:
        if phase in phase_stats.index:
            stats = phase_stats.loc[phase]
            insights.append(f"""
{phase} Overs (0-5 / 6-14 / 15-19):
- Average Runs per Ball: {stats['runs']:.3f}
- Wicket Rate: {stats['is_wicket']*100:.2f}%
- Boundary Rate: {stats['is_boundary']*100:.2f}%
""")
    
    # Top performers
    insights.append("\n2. TOP PERFORMERS\n")
    
    # Top batters by runs
    top_batters = df.groupby('batter').agg({
        'batter_runs': ['sum', 'count']
    }).reset_index()
    top_batters.columns = ['batter', 'total_runs', 'balls']
    top_batters['strike_rate'] = top_batters['total_runs'] / top_batters['balls'] * 100
    top_batters = top_batters[top_batters['balls'] >= 50].sort_values('total_runs', ascending=False).head(5)
    
    insights.append("Top 5 Run Scorers (min 50 balls):")
    for idx, row in top_batters.iterrows():
        insights.append(f"  - {row['batter']}: {int(row['total_runs'])} runs @ {row['strike_rate']:.1f} SR")
    
    return "\n".join(insights)


def generate_pressure_insights(df: pd.DataFrame) -> str:
    """Generate pressure analysis insights"""
    insights = []
    
    insights.append("""
PRESSURE INDEX ANALYSIS
""" + "="*80 + """

The Pressure Index quantifies match situations on a 0-100 scale, considering:
- Required run rate vs current run rate
- Overs remaining
- Wickets in hand
- Match phase
""")
    
    # Pressure distribution
    if 'pressure_score' in df.columns:
        avg_pressure = df['pressure_score'].mean()
        high_pressure_rate = (df['pressure_score'] > 75).mean() * 100
        
        insights.append(f"""
Average Pressure Score: {avg_pressure:.1f}/100
High Pressure Situations (>75): {high_pressure_rate:.1f}% of deliveries

Performance Under Pressure:
""")
        
        # Performance by pressure level
        df['pressure_bin'] = pd.cut(
            df['pressure_score'],
            bins=[0, 25, 50, 75, 100],
            labels=['Low', 'Medium', 'High', 'Very High']
        )
        
        pressure_perf = df.groupby('pressure_bin').agg({
            'runs': 'mean',
            'is_wicket': 'mean',
            'is_boundary': 'mean'
        })
        
        for bin_name in ['Low', 'Medium', 'High', 'Very High']:
            if bin_name in pressure_perf.index:
                stats = pressure_perf.loc[bin_name]
                insights.append(f"""
{bin_name} Pressure:
- Avg Runs/Ball: {stats['runs']:.3f}
- Wicket Rate: {stats['is_wicket']*100:.2f}%
- Boundary Rate: {stats['is_boundary']*100:.2f}%
""")
    
    return "\n".join(insights)


def generate_matchup_insights(df: pd.DataFrame) -> str:
    """Generate matchup analysis insights"""
    insights = []
    
    insights.append("""
BATTER VS BOWLER MATCHUP ANALYSIS
""" + "="*80 + """

Head-to-head matchup analysis reveals significant performance differentials:
""")
    
    matchups = MatchupProfiles(df)
    matchup_matrix = matchups.create_matchup_matrix()
    
    # Find interesting matchups
    interesting = matchup_matrix[
        (matchup_matrix['balls'] >= 20) &
        (matchup_matrix['strike_rate'] < 100)
    ].sort_values('strike_rate').head(5)
    
    if len(interesting) > 0:
        insights.append("\nWorst Matchups for Batters (Low Strike Rate):")
        for idx, row in interesting.iterrows():
            insights.append(
                f"  - {row['batter']} vs {row['bowler']}: "
                f"{row['strike_rate']:.1f} SR ({int(row['balls'])} balls, {int(row['wickets'])} wickets)"
            )
    
    return "\n".join(insights)


def generate_player_insights(df: pd.DataFrame) -> str:
    """Generate player performance insights"""
    insights = []
    
    insights.append("""
PLAYER PERFORMANCE PROFILES
{'='*80}

Key Player Statistics:
""")
    
    # Identify pressure performers
    if 'pressure_score' in df.columns:
        pressure_analysis = PressureIndexCalculator.identify_pressure_players(df, min_balls=30)
        
        if 'finishers' in pressure_analysis and len(pressure_analysis['finishers']) > 0:
            insights.append("\nTop Finishers (Perform Better Under Pressure):")
            for idx, row in pressure_analysis['finishers'].head(5).iterrows():
                insights.append(
                    f"  - {row['batter']}: "
                    f"High Pressure SR: {row['high_pressure_sr']:.1f}, "
                    f"Low Pressure SR: {row['low_pressure_sr']:.1f}"
                )
    
    return "\n".join(insights)


def generate_tactical_recommendations(df: pd.DataFrame) -> str:
    """Generate tactical recommendations"""
    recommendations = []
    
    recommendations.append("""
TACTICAL RECOMMENDATIONS
""" + "="*80 + """

Based on the comprehensive analysis, the following tactical recommendations are proposed:

1. MATCH PHASE STRATEGY
   - Powerplay (0-5): Focus on maximizing boundaries while minimizing risk
   - Middle Overs (6-14): Build partnerships, rotate strike, set platform
   - Death Overs (15-19): Utilize finishers with proven high-pressure performance

2. SELECTION DECISIONS
   - Use batter-bowler matchup data to inform team selection
   - Identify and deploy death-over specialists based on pressure performance
   - Avoid batting matchups with historically poor strike rates

3. IN-GAME TACTICS
   - Monitor pressure index in real-time to inform batting/bowling changes
   - Use expected wickets model to assess wicket-taking opportunities
   - Leverage win probability model for strategic decisions in chases

4. PLAYER DEVELOPMENT
   - Develop pressure handling skills through targeted training
   - Analyze worst matchups to identify areas for improvement
   - Track performance trends across different match phases

5. DATA-DRIVEN INSIGHTS
   - Regular analysis of matchup matrices can reveal tactical advantages
   - Pressure performance metrics help identify clutch players
   - Win probability tracking enables better in-game decision making
""")
    
    return "\n".join(recommendations)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate Cricket Analytics Report')
    parser.add_argument('--data-dir', type=str, default='data', help='Data directory')
    parser.add_argument('--limit', type=int, default=200, help='Limit number of matches')
    parser.add_argument('--output-dir', type=str, default='report', help='Output directory')
    
    args = parser.parse_args()
    
    generate_report(data_dir=args.data_dir, limit=args.limit, output_dir=args.output_dir)

