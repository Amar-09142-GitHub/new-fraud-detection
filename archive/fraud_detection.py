import streamlit as st
import pandas as pd

from utils import FEATURE_COLUMNS, add_audit_record, get_model, predict_transactions, risk_signals

st.set_page_config(page_title="Fraud Risk Monitor", page_icon="🛡️", layout="wide")
st.title("🛡️ Fraud Risk Monitor")
st.caption("Score a transaction, review risk signals, and keep an auditable prediction history.")

with st.sidebar:
    st.header("Decision settings")
    threshold = st.slider("Fraud alert threshold", 0.05, 0.95, 0.50, 0.05)
    st.caption("Lower thresholds catch more suspected fraud but create more false alerts.")

with st.form("single_prediction"):
    first, second = st.columns(2)
    with first:
        transaction_type = st.selectbox("Transaction type", ["PAYMENT", "TRANSFER", "CASH_OUT", "DEPOSIT", "CASH_IN"])
        amount = st.number_input("Amount", min_value=0.0, value=1000.0, step=100.0)
        oldbalance_org = st.number_input("Old balance (sender)", min_value=0.0, value=10000.0, step=100.0)
    with second:
        newbalance_orig = st.number_input("New balance (sender)", min_value=0.0, value=9000.0, step=100.0)
        oldbalance_dest = st.number_input("Old balance (receiver)", min_value=0.0, value=0.0, step=100.0)
        newbalance_dest = st.number_input("New balance (receiver)", min_value=0.0, value=0.0, step=100.0)
    submitted = st.form_submit_button("Assess fraud risk", type="primary")

if submitted:
    transaction = {
        "type": transaction_type,
        "amount": amount,
        "oldbalanceOrg": oldbalance_org,
        "newbalanceOrig": newbalance_orig,
        "oldbalanceDest": oldbalance_dest,
        "newbalanceDest": newbalance_dest,
    }
    signals = risk_signals(transaction)
    invalid = [signal for signal in signals if signal.startswith("Data check:")]
    if invalid:
        st.error("Correct the following input checks before scoring: " + " ".join(invalid))
    else:
        scored = predict_transactions(get_model(), pd.DataFrame([transaction]), threshold)
        result = scored.iloc[0]
        probability = float(result["fraud_probability"])
        risk_level = result["risk_level"]
        left, middle, right = st.columns(3)
        left.metric("Fraud probability", f"{probability:.1%}")
        middle.metric("Risk level", risk_level)
        right.metric("Decision", "Review transaction" if result["fraud_alert"] else "No alert")
        if result["fraud_alert"]:
            st.error("This transaction should be reviewed by a fraud analyst.")
        else:
            st.success("No fraud alert at the selected threshold.")
        st.subheader("Risk signals")
        if signals:
            for signal in signals:
                st.warning(signal)
        else:
            st.info("No rule-based risk signals were detected.")
        add_audit_record(transaction, probability, risk_level, bool(result["fraud_alert"]))
        st.caption("This prediction was saved to the local audit log.")

st.divider()
st.caption(f"Model input features: {', '.join(FEATURE_COLUMNS)}")
