# Advanced Match State Analytics & Expected Wickets Modelling in T20 Cricket

A comprehensive cricket analytics project that demonstrates advanced ball-by-ball analysis, predictive modelling, and tactical insights for T20 cricket matches.

## 🎯 Project Overview

This project implements professional-grade cricket analytics including:

- **Expected Wickets (xW) Model**: Predictive model to estimate wicket probability for each delivery
- **Pressure Index**: Quantified pressure metric (0-100) based on match situation
- **Batter vs Bowler Matchup Profiles**: Head-to-head analysis and performance predictions
- **Win Probability Model**: Real-time match win probability calculations
- **Interactive Dashboard**: Streamlit-based visualization tool for coaches and analysts
- **Executive Insights Report**: Tactical recommendations and performance insights

## 📊 Project Architecture

```
Data Ingestion → Feature Engineering → Predictive Models → 
Cricket-Specific Metrics → Visual Analytics Dashboard → Tactical Insights Report
```

## 🏗️ Project Structure

```
/cricket-analytics
│
├── data/              # Raw match data (JSON files)
├── notebooks/         # Jupyter notebooks for analysis
├── features/          # Feature engineering modules
├── models/            # Trained models and model training scripts
├── dashboard/         # Streamlit dashboard application
├── report/            # Generated reports and insights
└── README.md
```

## 🚀 Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Data Setup

The project uses Cricsheet format JSON files. Place your match data in the `data/` directory.

### Running the Dashboard

```bash
streamlit run dashboard/app.py
```

### Training Models

```bash
python models/train_xw_model.py
python models/train_win_probability.py
```

## 📈 Key Features

### 1. Ball-by-Ball Feature Engineering
- Match state variables (over, ball, wickets, run rate)
- Contextual pressure variables
- Batter & bowler form metrics
- Rolling statistics (last 30 balls, last 2 overs)

### 2. Expected Wickets (xW) Model
- Logistic Regression baseline
- XGBoost/LightGBM ensemble models
- Feature importance analysis
- Wicket-taking threat profiles

### 3. Pressure Index
- Normalized 0-100 pressure score
- Context-aware calculations
- Phase-specific analysis (Powerplay/Middle/Death)

### 4. Matchup Analysis
- Head-to-head matrices
- Expected runs vs specific bowlers
- Dismissal risk predictions
- Selection decision support

### 5. Win Probability Model
- Real-time probability calculations
- Momentum swing detection
- Tactical turning point identification

## 📊 Model Results

### Expected Wickets (xW) Model
- **Target**: Binary classification (wicket = 1, no wicket = 0)
- **Models**: Logistic Regression, XGBoost, LightGBM
- **Evaluation Results**:
  - **Logistic Regression**: AUC-ROC = 92.49% | Precision = 0.41 | Recall = 0.78
  - **XGBoost**: AUC-ROC = **98.72%** | Precision = 1.00 | Recall = 0.56 | Accuracy = 97%
- **Top Features** (by importance):
  1. `is_dot_ball` (29.8%)
  2. `wickets_remaining` (8.8%)
  3. `matchup_avg` (8.3%)
  4. `bowler_wickets_30` (6.9%)
  5. `matchup_strike_rate` (5.7%)

### Win Probability Model
- **Target**: Match outcome probability (0-1)
- **Model**: XGBoost Classifier
- **Performance**: AUC-ROC = **100%** (perfect score on test data)
- **Features**: Runs needed, balls remaining, wickets in hand, current/required run rate, pressure score

## 🎯 Key Tactical Insights

### Match Phase Analysis
- **Powerplay (0-5)**: High boundary rate, moderate wicket risk
- **Middle Overs (6-14)**: Building phase, focus on partnerships
- **Death Overs (15-19)**: Highest pressure, critical for finishers

### Pressure Performance
- Players perform differently under pressure
- Finishers show improved strike rate in high-pressure situations
- Pressure index correlates with wicket probability

### Matchup Strategy
- Significant performance differentials exist in batter-bowler matchups
- Historical matchup data can inform selection decisions
- Some matchups show consistent patterns across matches

## 📖 Documentation

- **`QUICKSTART.md`**: Detailed setup and usage instructions
- **`PROJECT_SUMMARY.md`**: Comprehensive project overview and architecture
- **`DASHBOARD_LAUNCH_INSTRUCTIONS.md`**: Dashboard setup and troubleshooting
- **`EXECUTION_SUMMARY.md`**: Actual execution results and model performance

## 🔧 Development

### Running Tests

```bash
python notebooks/01_data_exploration.py
```

### Generating Reports

```bash
python generate_report.py --data-dir data --limit 200
```

## 📸 Dashboard Features

The interactive dashboard provides:
- Real-time match statistics
- Expected wickets predictions
- Pressure index visualization
- Player matchup analysis
- Win probability tracking
- Individual player profiles

## 🔗 Deployment

### Local Deployment

To run the dashboard locally:
1. Install dependencies: `pip install -r requirements.txt`
2. Launch dashboard:
   - **Windows**: Double-click `launch_dashboard.bat`
   - **Command Line**: `python -m streamlit run dashboard/app.py --server.port 8501`
3. Access at: `http://localhost:8501`

### Cloud Deployment

For cloud deployment options:
- **Streamlit Cloud**: Connect your GitHub repo directly
- **Heroku**: Use Procfile with Streamlit
- **AWS/GCP**: Deploy as containerized application

See `DASHBOARD_LAUNCH_INSTRUCTIONS.md` for detailed setup guide.

## 📝 Dataset

The project uses **Cricsheet format** JSON files containing ball-by-ball T20 cricket match data. The dataset includes:
- 20,000+ match files available
- Complete ball-by-ball delivery information
- Player names, teams, venues, dates
- Wicket details and dismissal types

**Note**: Data files are excluded from the repository due to size. Users should obtain data separately or use the provided data loading scripts.

## 🔬 Testing

Run the setup verification script:

```bash
python test_setup.py
```

This will verify:
- All dependencies are installed
- Project structure is correct
- All modules can be imported
- Data directory exists

## 📝 License

This project is for educational and portfolio purposes.

## 👤 Author

Built as a portfolio project demonstrating cricket analytics capabilities.

## 🙏 Acknowledgments

- Cricsheet for providing cricket match data
- Open-source libraries: pandas, scikit-learn, XGBoost, Streamlit, Plotly

