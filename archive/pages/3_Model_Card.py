import streamlit as st

st.set_page_config(page_title="Model Card", page_icon="📋", layout="wide")
st.title("📋 Model Card")
st.write("This page documents how the fraud model should be interpreted and operated.")

st.subheader("Model purpose")
st.write("Estimate the likelihood that a transaction requires a fraud analyst's review. It is a decision-support tool, not an automatic approval or rejection system.")

st.subheader("Input features")
st.table({
    "Feature": ["Transaction type", "Amount", "Sender balances", "Receiver balances"],
    "Use": ["Categorical transaction context", "Transaction value", "Balance movement consistency", "Receiver-side balance context"],
})

st.subheader("Operational guidance")
st.markdown("""
- Review high-probability transactions alongside the displayed rule-based risk signals.
- Set the alert threshold according to the desired balance between fraud capture and false alerts.
- Monitor precision, recall, alert volume, and changes in transaction patterns after deployment.
- Retrain and validate the model when fraud behaviour or data distributions change.
""")

st.subheader("Known limitations")
st.warning("The serialized model was trained with scikit-learn 1.2.2 while the current environment uses a newer version. Retrain and re-save the model in the deployment environment before production use.")
st.info("The app does not use customer identity, device, location, or historical behaviour features. A production fraud system would need those controls plus human review and privacy safeguards.")
