# How to Launch the Dashboard

## Option 1: Using Batch File (Easiest for Windows)

1. Double-click `launch_dashboard.bat` in the project root folder
2. Wait for the browser to open automatically (or manually go to http://localhost:8501)
3. The dashboard will be available in your browser

## Option 2: Using Command Line

Open PowerShell or Command Prompt in the project directory and run:

```bash
python -m streamlit run dashboard/app.py --server.port 8501
```

Or:

```bash
streamlit run dashboard/app.py --server.port 8501
```

## Option 3: Using Python Script

```bash
python launch_dashboard.py
```

## What to Expect

1. Streamlit will start loading
2. You'll see messages in the terminal about the server starting
3. Your browser should automatically open to `http://localhost:8501`
4. If it doesn't open automatically, manually navigate to: **http://localhost:8501**

## Troubleshooting

### If you see "streamlit is not recognized":
- Make sure Streamlit is installed: `python -m pip install streamlit`
- Try using: `python -m streamlit run dashboard/app.py`

### If port 8501 is already in use:
- The dashboard might already be running! Check your browser at http://localhost:8501
- Or use a different port: `python -m streamlit run dashboard/app.py --server.port 8502`

### If the dashboard loads but shows errors:
- Make sure you've trained the models first (they're optional but recommended)
- Check that data files are in the `data/` directory
- The dashboard will work with cached data even if models aren't trained

## Dashboard Features

Once loaded, you'll see:
- **Overview**: Key statistics and charts
- **Expected Wickets (xW)**: Model analysis and predictions
- **Pressure Index**: Pressure score visualizations
- **Player Matchups**: Head-to-head analysis
- **Win Probability**: Match outcome predictions
- **Player Profiles**: Individual player statistics

Enjoy exploring the cricket analytics!

