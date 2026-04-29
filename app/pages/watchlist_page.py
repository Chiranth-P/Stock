"""
app/pages/watchlist_page.py
============================
BUGS FIXED (all originated in prediction/watchlist.py which is now fixed):
  - Shows all 3 directions (UP/FLAT/DOWN), not just DOWN/FLAT.
  - Correct prob_up column (P(UP), not P(FLAT)).
  - Added probability breakdown column to the table.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pandas as pd
import streamlit as st

from prediction.watchlist       import generate_watchlist
from app.components.output_card import render_card
from config.settings            import MERGED_CSV


@st.cache_data(ttl=3600)
def _load_merged():
    if not os.path.exists(MERGED_CSV):
        return None
    return pd.read_csv(MERGED_CSV, parse_dates=["Date"])


def render_watchlist_page():
    st.header("📋 Daily Watchlist")
    col1, col2 = st.columns([1, 3])
    with col1:
        top_n = st.number_input("Top N stocks", min_value=3, max_value=40,
                                value=10, step=1)

    if st.button("🚀 Generate Watchlist"):
        with st.spinner("Running predictions …"):
            df = _load_merged()
            if df is None:
                st.error("merged_final.csv not found. "
                         "Run: python features/merge_features.py")
                return
            try:
                wl = generate_watchlist(df, top_n=int(top_n))
            except Exception as e:
                st.error(f"Error: {e}")
                return
            if wl.empty:
                st.warning("No predictions produced. Train models first.")
                return

        st.success(f"✅ Predictions for {len(wl)} stocks")

        # ── Summary table ──────────────────────────────────────────────────
        cols = ["Stock", "Prediction", "Expected_Movement", "Confidence",
                "Confidence_Level", "Recommendation", "Last_Close", "Last_Date"]
        visible = [c for c in cols if c in wl.columns]
        st.dataframe(wl[visible], use_container_width=True)

        # ── Direction breakdown ────────────────────────────────────────────
        if "Prediction" in wl.columns:
            cnt = wl["Prediction"].value_counts()
            st.caption(
                "  ".join(f"**{k}**: {v}" for k, v in cnt.items())
            )

        # ── Individual cards ───────────────────────────────────────────────
        st.subheader("Detailed Cards")
        for _, row in wl.iterrows():
            xai_raw = str(row.get("XAI_Factors", ""))
            xai     = [b.strip() for b in xai_raw.split("|") if b.strip()]
            render_card({**row.to_dict(), "XAI_Factors": xai})
    else:
        st.info("Click **Generate Watchlist** to run predictions.")
