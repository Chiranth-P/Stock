"""
app/pages/single_stock_page.py
===============================
Single stock prediction page — shows probability breakdown for all 3 classes.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pandas as pd
import streamlit as st

from prediction.single_stock    import predict_single
from app.components.output_card import render_card
from config.nifty50_tickers     import get_stocks
from config.settings            import MERGED_CSV


@st.cache_data(ttl=3600)
def _load_merged():
    if not os.path.exists(MERGED_CSV):
        return None
    return pd.read_csv(MERGED_CSV, parse_dates=["Date"])


def render_single_stock_page():
    st.header("🔍 Single Stock Prediction")

    stocks = sorted(get_stocks())
    symbol = st.selectbox("Select stock:", stocks)

    if st.button("⚡ Predict"):
        with st.spinner(f"Predicting {symbol} …"):
            df = _load_merged()
            if df is None:
                st.error("merged_final.csv not found. "
                         "Run: python features/merge_features.py")
                return
            try:
                result = predict_single(symbol, df)
            except Exception as e:
                st.error(f"Unexpected error: {e}")
                return

        if "error" in result:
            st.error(result["error"])
            return

        # ── Main prediction card ───────────────────────────────────────────
        render_card(result)

        # ── Probability bar chart ──────────────────────────────────────────
        if df is not None:
            sdf = df[df["Stock"] == symbol].sort_values("Date")
            if not sdf.empty:
                try:
                    from models.xgboost.predict import load_xgb, predict_proba
                    payload = load_xgb()
                    proba   = predict_proba(sdf.tail(1), payload)
                    if proba.shape == (1, 3):
                        prob_df = pd.DataFrame({
                            "Probability": [float(proba[0, 0]),
                                            float(proba[0, 1]),
                                            float(proba[0, 2])],
                        }, index=["DOWN", "FLAT", "UP"])
                        st.subheader("Probability Breakdown (XGBoost)")
                        st.bar_chart(prob_df)
                except Exception:
                    pass
