"""
app/app.py  —  Streamlit entry point.
Run with:  streamlit run app/app.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

st.set_page_config(
    page_title="Nifty 50 AI Prediction",
    page_icon="📈",
    layout="wide",
)

from app.pages.watchlist_page    import render_watchlist_page
from app.pages.single_stock_page import render_single_stock_page

st.title("📈 Nifty 50 Stock Prediction System")
st.caption(
    "XGBoost (calibrated, 3-class) + LSTM + Ensemble Meta-Learner · "
    "Explainable AI · UP / FLAT / DOWN"
)

page = st.sidebar.radio("Navigation", ["📋 Watchlist", "🔍 Single Stock"])
if page == "📋 Watchlist":
    render_watchlist_page()
else:
    render_single_stock_page()
