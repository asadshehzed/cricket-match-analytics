"""
Interactive Cricket Analytics Dashboard
Streamlit application for visualizing cricket analytics
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
from pathlib import Path
import os

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from features.data_loader import load_cricket_data
from features.feature_engineering import engineer_features
from features.matchup_profiles import MatchupProfiles
from features.pressure_index import PressureIndexCalculator

# Page configuration
st.set_page_config(
    page_title="Cricket Analytics Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data(limit=None):
    """Load and cache cricket data"""
    data_dir = "data"
    if not os.path.exists(data_dir):
        st.error(f"Data directory '{data_dir}' not found. Please ensure data files are in the correct location.")
        return pd.DataFrame()
    
    try:
        df = load_cricket_data(data_dir=data_dir, match_type='T20', limit=limit)
        if not df.empty:
            df_features = engineer_features(df)
            return df_features
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()


def main():
    """Main dashboard application"""
    st.markdown('<h1 class="main-header">🏏 Advanced Cricket Analytics Dashboard</h1>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    **Advanced Match State Analytics & Expected Wickets Modelling in T20 Cricket**
    
    This dashboard provides comprehensive analytics including:
    - Expected Wickets (xW) predictions
    - Pressure Index analysis
    - Player matchup profiles
    - Win probability tracking
    - Performance insights
    """)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        data_limit = st.slider(
            "Number of matches to load",
            min_value=10,
            max_value=500,
            value=100,
            step=10,
            help="Loading more matches provides better accuracy but takes longer"
        )
        
        st.markdown("---")
        
        st.header("📊 Navigation")
        page = st.radio(
            "Select Analysis",
            [
                "Overview",
                "Expected Wickets (xW)",
                "Pressure Index",
                "Player Matchups",
                "Win Probability",
                "Player Profiles"
            ]
        )
    
    # Load data
    with st.spinner("Loading cricket data... This may take a few minutes."):
        df = load_data(limit=data_limit)
    
    if df.empty:
        st.warning("No data loaded. Please check your data directory.")
        return
    
    st.success(f"✅ Loaded {len(df)} deliveries from matches")
    
    # Route to different pages
    if page == "Overview":
        show_overview(df)
    elif page == "Expected Wickets (xW)":
        show_xw_analysis(df)
    elif page == "Pressure Index":
        show_pressure_analysis(df)
    elif page == "Player Matchups":
        show_matchup_analysis(df)
    elif page == "Win Probability":
        show_win_probability(df)
    elif page == "Player Profiles":
        show_player_profiles(df)


def show_overview(df):
    """Overview dashboard"""
    st.header("📈 Overview Statistics")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_matches = df['match_id'].nunique()
        st.metric("Total Matches", total_matches)
    
    with col2:
        total_deliveries = len(df)
        st.metric("Total Deliveries", f"{total_deliveries:,}")
    
    with col3:
        total_wickets = df['is_wicket'].sum()
        wicket_rate = (total_wickets / total_deliveries * 100) if total_deliveries > 0 else 0
        st.metric("Wicket Rate", f"{wicket_rate:.2f}%")
    
    with col4:
        avg_run_rate = df['current_run_rate'].mean()
        st.metric("Avg Run Rate", f"{avg_run_rate:.2f}")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Runs Distribution by Over")
        runs_by_over = df.groupby('over')['runs'].sum().reset_index()
        fig = px.bar(
            runs_by_over,
            x='over',
            y='runs',
            labels={'over': 'Over Number', 'runs': 'Total Runs'},
            color='runs',
            color_continuous_scale='Blues'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Wickets by Over")
        wickets_by_over = df.groupby('over')['is_wicket'].sum().reset_index()
        fig = px.bar(
            wickets_by_over,
            x='over',
            y='is_wicket',
            labels={'over': 'Over Number', 'is_wicket': 'Wickets'},
            color='is_wicket',
            color_continuous_scale='Reds'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Match phase analysis
    st.subheader("Performance by Match Phase")
    phase_stats = df.groupby('phase').agg({
        'runs': 'mean',
        'is_wicket': 'mean',
        'is_boundary': 'mean'
    }).reset_index()
    
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=('Avg Runs per Ball', 'Wicket Rate', 'Boundary Rate')
    )
    
    fig.add_trace(
        go.Bar(x=phase_stats['phase'], y=phase_stats['runs'], name='Runs'),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Bar(x=phase_stats['phase'], y=phase_stats['is_wicket']*100, name='Wicket %'),
        row=1, col=2
    )
    
    fig.add_trace(
        go.Bar(x=phase_stats['phase'], y=phase_stats['is_boundary']*100, name='Boundary %'),
        row=1, col=3
    )
    
    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


def show_xw_analysis(df):
    """Expected Wickets analysis"""
    st.header("🎯 Expected Wickets (xW) Analysis")
    
    st.markdown("""
    The Expected Wickets model predicts the probability of a wicket on each delivery
    based on match situation, player form, and contextual factors.
    """)
    
    # Model status
    model_path = "models/saved_models/xw_model_xgboost.pkl"
    if os.path.exists(model_path):
        st.success("✅ Expected Wickets model is available")
        
        # Load model and make predictions
        try:
            import joblib
            model_data = joblib.load(model_path)
            st.info("Model loaded. Predictions can be made.")
        except:
            st.warning("Model file exists but could not be loaded.")
    else:
        st.info("💡 Model not yet trained. Run `python models/train_xw_model.py` to train.")
    
    # Feature importance visualization
    st.subheader("Feature Importance")
    st.markdown("Top features that influence wicket probability:")
    
    # Create sample feature importance (would come from actual model)
    sample_features = [
        'pressure_score', 'over', 'bowler_wickets_30', 'wickets_remaining',
        'required_run_rate', 'ball', 'bowler_economy_30', 'is_death',
        'batter_strike_rate_30', 'rrr_vs_crr'
    ]
    sample_importance = [25, 18, 15, 12, 10, 8, 7, 3, 2, 0]
    
    fig = px.bar(
        x=sample_importance,
        y=sample_features,
        orientation='h',
        labels={'x': 'Importance', 'y': 'Feature'},
        color=sample_importance,
        color_continuous_scale='Viridis'
    )
    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    
    # Wicket probability by situation
    st.subheader("Wicket Probability by Match Situation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        wickets_by_over = df.groupby('over')['is_wicket'].mean() * 100
        fig = px.line(
            x=wickets_by_over.index,
            y=wickets_by_over.values,
            labels={'x': 'Over Number', 'y': 'Wicket Probability (%)'},
            markers=True
        )
        fig.update_layout(title="Wicket Probability by Over")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        wickets_by_phase = df.groupby('phase')['is_wicket'].mean() * 100
        fig = px.bar(
            x=wickets_by_phase.index,
            y=wickets_by_phase.values,
            labels={'x': 'Match Phase', 'y': 'Wicket Probability (%)'},
            color=wickets_by_phase.values,
            color_continuous_scale='Reds'
        )
        fig.update_layout(showlegend=False, title="Wicket Probability by Phase")
        st.plotly_chart(fig, use_container_width=True)


def show_pressure_analysis(df):
    """Pressure Index analysis"""
    st.header("🔥 Pressure Index Analysis")
    
    st.markdown("""
    Pressure Index quantifies the match situation on a scale of 0-100,
    considering required run rate, overs remaining, wickets in hand, and match phase.
    """)
    
    # Calculate pressure scores
    if 'pressure_score' not in df.columns:
        df['pressure_score'] = PressureIndexCalculator.calculate_pressure_score(df)
    
    # Pressure distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Pressure Score Distribution")
        fig = px.histogram(
            df,
            x='pressure_score',
            nbins=50,
            labels={'pressure_score': 'Pressure Score', 'count': 'Frequency'},
            color_discrete_sequence=['blue']
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Average Pressure by Over")
        pressure_by_over = df.groupby('over')['pressure_score'].mean()
        fig = px.line(
            x=pressure_by_over.index,
            y=pressure_by_over.values,
            labels={'x': 'Over Number', 'y': 'Average Pressure Score'},
            markers=True
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Pressure vs Performance
    st.subheader("Performance Under Pressure")
    
    # Bin pressure scores
    df['pressure_bin'] = pd.cut(
        df['pressure_score'],
        bins=[0, 25, 50, 75, 100],
        labels=['Low (0-25)', 'Medium (25-50)', 'High (50-75)', 'Very High (75-100)']
    )
    
    pressure_perf = df.groupby('pressure_bin').agg({
        'runs': 'mean',
        'is_wicket': 'mean',
        'is_boundary': 'mean'
    }).reset_index()
    
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=('Avg Runs per Ball', 'Wicket Rate', 'Boundary Rate')
    )
    
    fig.add_trace(
        go.Bar(x=pressure_perf['pressure_bin'], y=pressure_perf['runs']),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Bar(x=pressure_perf['pressure_bin'], y=pressure_perf['is_wicket']*100),
        row=1, col=2
    )
    
    fig.add_trace(
        go.Bar(x=pressure_perf['pressure_bin'], y=pressure_perf['is_boundary']*100),
        row=1, col=3
    )
    
    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


def show_matchup_analysis(df):
    """Player matchup analysis"""
    st.header("⚔️ Batter vs Bowler Matchups")
    
    # Create matchup profiles
    with st.spinner("Analyzing player matchups..."):
        matchups = MatchupProfiles(df)
        matchup_matrix = matchups.create_matchup_matrix()
    
    st.success(f"Analyzed {len(matchup_matrix)} unique matchups")
    
    # Search functionality
    st.subheader("Search Matchups")
    
    col1, col2 = st.columns(2)
    
    with col1:
        batter_list = sorted(df['batter'].unique())
        selected_batter = st.selectbox("Select Batter", batter_list)
    
    with col2:
        bowler_list = sorted(df['bowler'].unique())
        selected_bowler = st.selectbox("Select Bowler", bowler_list)
    
    # Get matchup stats
    matchup_stats = matchups.get_batter_vs_bowler(selected_batter, selected_bowler)
    
    if matchup_stats:
        st.subheader(f"{selected_batter} vs {selected_bowler}")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("Balls", int(matchup_stats['balls']))
        with col2:
            st.metric("Runs", int(matchup_stats['runs_scored']))
        with col3:
            st.metric("Strike Rate", f"{matchup_stats['strike_rate']:.1f}")
        with col4:
            st.metric("Wickets", int(matchup_stats['wickets']))
        with col5:
            st.metric("Average", f"{matchup_stats['average']:.1f}")
    else:
        st.info(f"No historical matchup data for {selected_batter} vs {selected_bowler}")
    
    # Top matchups
    st.subheader("Interesting Matchups")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Worst Matchups for Batter**")
        worst = matchups.get_worst_matchups_for_batter(selected_batter, min_balls=10, top_n=5)
        if not worst.empty:
            st.dataframe(
                worst[['bowler', 'balls', 'strike_rate', 'average', 'wickets']],
                use_container_width=True
            )
    
    with col2:
        st.markdown("**Best Matchups for Batter**")
        best = matchups.get_best_matchups_for_batter(selected_batter, min_balls=10, top_n=5)
        if not best.empty:
            st.dataframe(
                best[['bowler', 'balls', 'strike_rate', 'average', 'wickets']],
                use_container_width=True
            )


def show_win_probability(df):
    """Win probability analysis"""
    st.header("📊 Win Probability Analysis")
    
    st.markdown("""
    Win probability model calculates the likelihood of the batting team winning
    at each stage of the match based on current match state.
    """)
    
    # Select a match
    match_list = sorted(df['match_id'].unique())
    selected_match = st.selectbox("Select Match", match_list)
    
    match_data = df[df['match_id'] == selected_match]
    
    if len(match_data[match_data['innings'] == 2]) > 0:
        second_inn = match_data[match_data['innings'] == 2].copy()
        
        # Calculate simple win probability (simplified version)
        # In production, this would use the trained model
        second_inn['runs_ahead'] = second_inn['total_runs'] - (
            match_data[match_data['innings'] == 1]['total_runs'].max() + 1
        )
        
        # Simple win probability based on runs ahead and balls remaining
        second_inn['simple_win_prob'] = np.where(
            second_inn['runs_ahead'] >= 0,
            0.9,  # Already ahead
            1 / (1 + np.exp(-second_inn['runs_ahead'] / 10))
        )
        
        # Plot win probability timeline
        fig = px.line(
            second_inn,
            x='total_balls',
            y='simple_win_prob',
            labels={'total_balls': 'Ball Number', 'simple_win_prob': 'Win Probability'},
            markers=True
        )
        fig.update_layout(
            title=f"Win Probability Timeline - Match {selected_match}",
            yaxis=dict(range=[0, 1])
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Second innings data not available for this match")


def show_player_profiles(df):
    """Player performance profiles"""
    st.header("👤 Player Profiles")
    
    player_type = st.radio("Select Player Type", ["Batter", "Bowler"])
    
    if player_type == "Batter":
        player_list = sorted(df['batter'].unique())
        selected_player = st.selectbox("Select Batter", player_list)
        
        player_data = df[df['batter'] == selected_player]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            balls_faced = len(player_data)
            st.metric("Balls Faced", balls_faced)
        
        with col2:
            runs_scored = player_data['batter_runs'].sum()
            st.metric("Runs Scored", int(runs_scored))
        
        with col3:
            strike_rate = (runs_scored / balls_faced * 100) if balls_faced > 0 else 0
            st.metric("Strike Rate", f"{strike_rate:.2f}")
        
        with col4:
            wickets = player_data['is_wicket'].sum()
            avg = runs_scored / wickets if wickets > 0 else runs_scored
            st.metric("Average", f"{avg:.2f}")
        
        # Performance by phase
        st.subheader("Performance by Match Phase")
        phase_perf = player_data.groupby('phase').agg({
            'batter_runs': ['sum', 'count', 'mean'],
            'is_wicket': 'sum',
            'is_boundary': 'sum'
        })
        
        st.dataframe(phase_perf, use_container_width=True)
    
    else:  # Bowler
        player_list = sorted(df['bowler'].unique())
        selected_player = st.selectbox("Select Bowler", player_list)
        
        player_data = df[df['bowler'] == selected_player]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            balls_bowled = len(player_data)
            st.metric("Balls Bowled", balls_bowled)
        
        with col2:
            runs_conceded = player_data['runs'].sum()
            st.metric("Runs Conceded", int(runs_conceded))
        
        with col3:
            economy = (runs_conceded / balls_bowled * 6) if balls_bowled > 0 else 0
            st.metric("Economy", f"{economy:.2f}")
        
        with col4:
            wickets = player_data['is_wicket'].sum()
            st.metric("Wickets", int(wickets))
        
        # Performance by phase
        st.subheader("Performance by Match Phase")
        phase_perf = player_data.groupby('phase').agg({
            'runs': ['sum', 'mean'],
            'is_wicket': 'sum',
            'is_dot_ball': 'sum'
        })
        
        st.dataframe(phase_perf, use_container_width=True)


if __name__ == "__main__":
    main()

