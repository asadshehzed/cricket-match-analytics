# Quick Start Guide

## 🚀 Getting Started

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Verify Data

Ensure your cricket data JSON files are in the `data/` directory. The project expects Cricsheet format JSON files.

### Step 3: Explore the Data

Run the data exploration script to understand the dataset:

```bash
python notebooks/01_data_exploration.py
```

### Step 4: Train Models

#### Expected Wickets (xW) Model

```bash
python models/train_xw_model.py --data-dir data --limit 100
```

This will train:
- Logistic Regression (baseline)
- XGBoost (main model)
- LightGBM (alternative)

Models are saved to `models/saved_models/`

#### Win Probability Model

```bash
python models/train_win_probability.py --data-dir data --limit 100
```

### Step 5: Launch Dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will be available at `http://localhost:8501`

### Step 6: Generate Report

```bash
python generate_report.py --data-dir data --limit 200
```

This generates a comprehensive text report in the `report/` directory.

## 📊 Dashboard Features

The interactive dashboard includes:

1. **Overview**: Key statistics and match phase analysis
2. **Expected Wickets (xW)**: Feature importance and wicket probability analysis
3. **Pressure Index**: Pressure score distribution and performance under pressure
4. **Player Matchups**: Head-to-head batter vs bowler analysis
5. **Win Probability**: Match win probability timelines
6. **Player Profiles**: Individual player performance breakdowns

## 🔧 Project Structure

```
cricket-analytics/
├── data/              # Raw match JSON files
├── features/          # Feature engineering modules
│   ├── data_loader.py
│   ├── feature_engineering.py
│   ├── matchup_profiles.py
│   └── pressure_index.py
├── models/            # Model training scripts
│   ├── train_xw_model.py
│   └── win_probability.py
├── dashboard/         # Streamlit dashboard
│   └── app.py
├── notebooks/         # Exploration notebooks
├── report/            # Generated reports
└── README.md
```

## 📝 Usage Examples

### Load and Process Data

```python
from features.data_loader import load_cricket_data
from features.feature_engineering import engineer_features

# Load data
df = load_cricket_data(data_dir="data", match_type='T20', limit=100)

# Engineer features
df_features = engineer_features(df)
```

### Create Matchup Profiles

```python
from features.matchup_profiles import MatchupProfiles

matchups = MatchupProfiles(df_features)
matrix = matchups.create_matchup_matrix()

# Get specific matchup
stats = matchups.get_batter_vs_bowler("Virat Kohli", "Jasprit Bumrah")
```

### Calculate Pressure Index

```python
from features.pressure_index import PressureIndexCalculator

pressure_scores = PressureIndexCalculator.calculate_pressure_score(df_features)
```

## 🎯 Next Steps

1. Train models with more data for better accuracy
2. Customize feature engineering based on your needs
3. Deploy dashboard to Streamlit Cloud or other platforms
4. Extend analysis with additional metrics

## 📚 Documentation

See `README.md` for comprehensive project documentation.

