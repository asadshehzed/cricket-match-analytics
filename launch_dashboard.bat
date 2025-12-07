@echo off
echo ============================================================
echo LAUNCHING CRICKET ANALYTICS DASHBOARD
echo ============================================================
echo.
echo Starting Streamlit server...
echo Dashboard will open at: http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo ============================================================
echo.

python -m streamlit run dashboard/app.py --server.port 8501

pause

