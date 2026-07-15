# Fraud Detection Analysis

A Streamlit fraud-risk application that scores individual transactions and CSV batches with a trained machine-learning model.

## Features

- Fraud probability, risk level, and configurable alert threshold
- Input consistency checks and rule-based risk signals
- Batch CSV scoring and download of scored results
- Local SQLite prediction audit log and dashboard
- Model card documenting operating guidance and limitations

## Run locally

```powershell
cd archive
& "C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe" -m streamlit run fraud_detection.py
```

The batch uploader requires these CSV columns:

```text
type, amount, oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest
```

## Notes

The original dataset is not included because it exceeds GitHub's file-size limit. The local model was saved with scikit-learn 1.2.2; retrain and save it with the deployment version of scikit-learn before production use.
