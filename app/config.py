"""
app/config.py

API configuration constants.
"""


# ==========================================
# API Settings
# ==========================================

API_VERSION = "1.0.0"

API_TITLE = "Real-Time Financial Fraud Detection API"

API_DESCRIPTION = """
Production-level Fraud Detection System using XGBoost.

## Features
- **Real-time fraud prediction** on transaction data
- **Decision layer**: APPROVE / REVIEW / BLOCK using cost-based thresholds
- **Per-transaction explanations** (top SHAP reasons)
- **Live simulator** that streams test transactions through the model
- **Transaction history** with pagination
- **Dashboard statistics** (fraud rate, counts, trends)
- **Model explainability** via SHAP

## Model
- **Algorithm**: XGBoost
- **Precision**: 0.9259
- **Recall**: 0.7895
- **F1 Score**: 0.8523
- **ROC-AUC**: 0.9703
"""


# ==========================================
# Pagination Defaults
# ==========================================

DEFAULT_PAGE_SIZE = 20

MAX_PAGE_SIZE = 100


# ==========================================
# CORS Origins
# ==========================================

CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]
