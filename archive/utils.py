"""Shared helpers for the Streamlit fraud-risk application."""

from datetime import datetime, timezone
from pathlib import Path
import sqlite3

import joblib
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "fraud_detection_pipeline.pkl"
AUDIT_DB_PATH = BASE_DIR / "fraud_audit.db"
FEATURE_COLUMNS = ["type", "amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest"]


@st.cache_resource
def get_model():
    return joblib.load(MODEL_PATH)


def risk_level(probability: float) -> str:
    if probability >= 0.70:
        return "High"
    if probability >= 0.30:
        return "Medium"
    return "Low"


def predict_transactions(model, transactions: pd.DataFrame, threshold: float) -> pd.DataFrame:
    frame = transactions.loc[:, FEATURE_COLUMNS].copy()
    probabilities = model.predict_proba(frame)[:, 1]
    frame["fraud_probability"] = probabilities
    frame["risk_level"] = [risk_level(probability) for probability in probabilities]
    frame["fraud_alert"] = probabilities >= threshold
    return frame


def risk_signals(transaction: dict) -> list[str]:
    signals = []
    amount = transaction["amount"]
    old_sender = transaction["oldbalanceOrg"]
    new_sender = transaction["newbalanceOrig"]
    transaction_type = transaction["type"]

    if transaction_type in {"TRANSFER", "CASH_OUT"}:
        signals.append(f"Higher-risk transaction type: {transaction_type}.")
    if old_sender > 0 and amount / old_sender >= 0.80:
        signals.append("Transaction uses at least 80% of the sender's available balance.")
    if amount >= 100_000:
        signals.append("Large transaction amount (at least 100,000).")
    expected_sender_balance = old_sender - amount
    if transaction_type in {"PAYMENT", "TRANSFER", "CASH_OUT"} and amount > old_sender:
        signals.append("Data check: transaction amount exceeds the sender's old balance.")
    if transaction_type in {"PAYMENT", "TRANSFER", "CASH_OUT"} and abs(new_sender - expected_sender_balance) > 0.01:
        signals.append("Data check: new sender balance does not equal old balance minus amount.")
    return signals


def add_audit_record(transaction: dict, probability: float, level: str, alert: bool) -> None:
    with sqlite3.connect(AUDIT_DB_PATH) as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS predictions (
                predicted_at TEXT, transaction_type TEXT, amount REAL,
                oldbalance_org REAL, newbalance_orig REAL,
                oldbalance_dest REAL, newbalance_dest REAL,
                fraud_probability REAL, risk_level TEXT, fraud_alert INTEGER
            )"""
        )
        connection.execute(
            "INSERT INTO predictions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                datetime.now(timezone.utc).isoformat(), transaction["type"], transaction["amount"],
                transaction["oldbalanceOrg"], transaction["newbalanceOrig"], transaction["oldbalanceDest"],
                transaction["newbalanceDest"], probability, level, int(alert),
            ),
        )


def load_audit_log() -> pd.DataFrame:
    if not AUDIT_DB_PATH.exists():
        return pd.DataFrame()
    with sqlite3.connect(AUDIT_DB_PATH) as connection:
        return pd.read_sql_query("SELECT * FROM predictions ORDER BY predicted_at DESC", connection)
