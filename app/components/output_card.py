"""
app/components/output_card.py
==============================
Render a prediction card.  Colour-codes BUY/SELL/HOLD/OBSERVE correctly,
including the new HOLD state for FLAT predictions.
"""

import html
import streamlit as st


def render_card(result: dict):
    colour = {
        "BUY":     "#d4edda",
        "SELL":    "#f8d7da",
        "HOLD":    "#fff3cd",
        "OBSERVE": "#e2e3e5",
    }
    rec = str(result.get("Recommendation", ""))
    bg  = colour.get(rec, "#ffffff")

    stock      = html.escape(str(result.get("Stock", "")))
    prediction = html.escape(str(result.get("Prediction", "")))
    expected   = html.escape(str(result.get("Expected_Movement", "")))
    confidence = html.escape(str(result.get("Confidence", "")))
    conf_level = html.escape(str(result.get("Confidence_Level", "")))
    recommend  = html.escape(rec)
    last_close = html.escape(str(result.get("Last_Close", "")))
    last_date  = html.escape(str(result.get("Last_Date", "")))

    # Direction badge colour
    dir_colour = {"UP": "#28a745", "DOWN": "#dc3545", "FLAT": "#fd7e14"}
    badge_bg   = dir_colour.get(str(result.get("Prediction", "")), "#6c757d")

    st.markdown(
        f"""
        <div style="background:{bg};padding:16px;border-radius:10px;
                    border:1px solid #ccc;margin-bottom:12px;">
            <h3 style="margin:0 0 6px 0">
                {stock}
                <span style="background:{badge_bg};color:white;padding:2px 10px;
                             border-radius:4px;font-size:14px;margin-left:8px;">
                    {prediction}
                </span>
                <span style="font-size:13px;color:#555;margin-left:6px;">
                    {expected}
                </span>
            </h3>
            <p style="margin:4px 0">
                <b>Confidence:</b> {confidence} &nbsp;|&nbsp;
                <b>Signal:</b> {conf_level} &nbsp;|&nbsp;
                <b>Recommendation:</b> <b>{recommend}</b>
            </p>
            <p style="margin:4px 0;font-size:13px;color:#555;">
                Close: {last_close} &nbsp;|&nbsp; Date: {last_date}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    factors = result.get("XAI_Factors", []) or []
    if factors:
        with st.expander("🔍 Key Factors (XAI)"):
            for b in factors:
                st.markdown(f"- {b}")
