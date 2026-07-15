import streamlit as st

from utils import load_audit_log

st.set_page_config(page_title="Audit Dashboard", page_icon="📊", layout="wide")
st.title("📊 Prediction Audit Dashboard")
audit_log = load_audit_log()

if audit_log.empty:
    st.info("No predictions have been logged yet. Score a transaction on the home page to populate this dashboard.")
else:
    total = len(audit_log)
    alerts = int(audit_log["fraud_alert"].sum())
    first, second, third = st.columns(3)
    first.metric("Predictions logged", f"{total:,}")
    second.metric("Alerts", f"{alerts:,}", f"{alerts / total:.1%}")
    third.metric("Average fraud probability", f"{audit_log['fraud_probability'].mean():.1%}")
    chart_col, table_col = st.columns(2)
    with chart_col:
        st.subheader("Predictions by risk level")
        st.bar_chart(audit_log["risk_level"].value_counts())
    with table_col:
        st.subheader("Most recent predictions")
        st.dataframe(audit_log, use_container_width=True, hide_index=True)
