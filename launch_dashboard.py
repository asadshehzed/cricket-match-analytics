"""
Launch script for Streamlit dashboard
"""

import subprocess
import sys
import os

print("=" * 60)
print("LAUNCHING CRICKET ANALYTICS DASHBOARD")
print("=" * 60)
print("\nStarting Streamlit server...")
print("Dashboard will be available at: http://localhost:8501")
print("\nPress Ctrl+C to stop the server")
print("=" * 60 + "\n")

try:
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Launch Streamlit
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        "dashboard/app.py",
        "--server.port", "8501",
        "--server.headless", "true"
    ])
except KeyboardInterrupt:
    print("\n\nDashboard stopped.")
except Exception as e:
    print(f"\nError launching dashboard: {e}")
    print("\nTrying alternative method...")
    try:
        import streamlit.web.cli as stcli
        sys.argv = ["streamlit", "run", "dashboard/app.py", "--server.port", "8501"]
        stcli.main()
    except Exception as e2:
        print(f"Alternative method also failed: {e2}")

