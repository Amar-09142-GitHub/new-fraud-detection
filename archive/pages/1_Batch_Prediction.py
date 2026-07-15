import streamlit as st
import pandas as pd

from utils import FEATURE_COLUMNS, get_model, predict_transactions

st.set_page_config(page_title="Batch Prediction", page_icon="📄", layout="wide")
st.title("📄 Batch Transaction Scoring")
st.write("Upload a CSV containing the required transaction columns to score many transactions at once.")
st.code(", ".join(FEATURE_COLUMNS), language=None)

threshold = st.slider("Fraud alert threshold", 0.05, 0.95, 0.50, 0.05)
uploaded_file = st.file_uploader("Transaction CSV", type="csv")

if uploaded_file:
    transactions = pd.read_csv(uploaded_file)
    missing_columns = [column for column in FEATURE_COLUMNS if column not in transactions.columns]
    if missing_columns:
        st.error("Missing required columns: " + ", ".join(missing_columns))
    else:
        scored = predict_transactions(get_model(), transactions, threshold)
        total = len(scored)
        alerts = int(scored["fraud_alert"].sum())
        amount_at_risk = scored.loc[scored["fraud_alert"], "amount"].sum()
        first, second, third = st.columns(3)
        first.metric("Transactions scored", f"{total:,}")
        second.metric("Fraud alerts", f"{alerts:,}", f"{alerts / total:.1%}" if total else "0%")
        third.metric("Amount at risk", f"{amount_at_risk:,.2f}")
        st.subheader("Highest-risk transactions")
        st.dataframe(scored.sort_values("fraud_probability", ascending=False), use_container_width=True)
        st.download_button(
            "Download scored CSV",
            scored.to_csv(index=False).encode("utf-8"),
            "scored_transactions.csv",
            "text/csv",
        )
