"""
Setup script for cricket analytics project
"""

from setuptools import setup, find_packages

setup(
    name="cricket-analytics",
    version="1.0.0",
    description="Advanced Match State Analytics & Expected Wickets Modelling in T20 Cricket",
    author="Cricket Analytics Team",
    packages=find_packages(),
    install_requires=[
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "scikit-learn>=1.3.0",
        "xgboost>=2.0.0",
        "lightgbm>=4.0.0",
        "matplotlib>=3.7.0",
        "seaborn>=0.12.0",
        "plotly>=5.17.0",
        "streamlit>=1.28.0",
        "python-dateutil>=2.8.2",
        "scipy>=1.11.0",
        "joblib>=1.3.0",
        "tqdm>=4.66.0",
    ],
    python_requires=">=3.8",
)

