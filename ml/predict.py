"""
predict.py

Production prediction module for the Real-Time Financial Fraud Detection Project.

This module is responsible for:
1. Loading the trained XGBoost model.
2. Validating incoming transaction data.
3. Scoring a transaction (fraud probability).
4. Turning the probability into a decision: APPROVE / REVIEW / BLOCK.
5. Explaining the score with SHAP (top reasons).

Author: Vipul Soni
"""

import json

import joblib
import numpy as np

from utils.logger import logger

from ml.config import XGBOOST_MODEL_PATH, THRESHOLD_PATH
from ml.inference import preprocess_transaction


# ==========================================================
# Feature Names (same order as the training data)
# ==========================================================

FEATURE_NAMES = (
    ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount"]
)


# ==========================================================
# Load Trained Model
# ==========================================================

MODEL_PATH = XGBOOST_MODEL_PATH

logger.info("Loading XGBoost Model...")

try:
    model = joblib.load(MODEL_PATH)
    logger.info("XGBoost Model Loaded Successfully")

except Exception as e:
    logger.exception("Failed To Load XGBoost Model")
    raise RuntimeError(f"Failed to load model: {e}")


# ==========================================================
# Model Information
# ==========================================================

EXPECTED_FEATURES = model.n_features_in_


# ==========================================================
# Decision Thresholds (created by: python -m ml.threshold)
# ==========================================================

DEFAULT_REVIEW_THRESHOLD = 0.5
DEFAULT_BLOCK_THRESHOLD = 0.5


def load_thresholds():
    """
    Load review / block thresholds. Falls back to 0.5 / 0.5
    (the usual model default) if threshold.json does not exist.
    """

    try:
        with open(THRESHOLD_PATH) as f:
            data = json.load(f)

        return (
            float(data["review_threshold"]),
            float(data["block_threshold"]),
            data,
        )

    except Exception:
        logger.warning(
            "threshold.json not found. Using default thresholds 0.5 / 0.5. "
            "Run: python -m ml.threshold"
        )

        return DEFAULT_REVIEW_THRESHOLD, DEFAULT_BLOCK_THRESHOLD, {}


REVIEW_THRESHOLD, BLOCK_THRESHOLD, THRESHOLD_INFO = load_thresholds()

logger.info(
    f"Thresholds -> review: {REVIEW_THRESHOLD}, block: {BLOCK_THRESHOLD}"
)


def decide(probability):
    """
    Convert a fraud probability into a business decision.

        probability <  review_threshold  -> APPROVE
        review <= probability < block    -> REVIEW
        probability >= block_threshold   -> BLOCK
    """

    if probability >= BLOCK_THRESHOLD:
        return "BLOCK"

    if probability >= REVIEW_THRESHOLD:
        return "REVIEW"

    return "APPROVE"


# ==========================================================
# Helper Function
# ==========================================================

def _validate_transaction(transaction):
    """
    Validate transaction input before prediction.

    Parameters
    ----------
    transaction : list or numpy array

    Returns
    -------
    numpy.ndarray
    """

    logger.info("Validating Transaction Input")

    if transaction is None:
        logger.error("Transaction data is None")
        raise ValueError("Transaction data cannot be None.")

    if len(transaction) != EXPECTED_FEATURES:
        logger.error(
            f"Expected {EXPECTED_FEATURES} features but received {len(transaction)}."
        )
        raise ValueError(
            f"Expected {EXPECTED_FEATURES} features but received {len(transaction)}."
        )

    logger.info("Transaction Validation Successful")

    return np.array(transaction).reshape(1, -1)


def _prepare(transaction):
    """
    Validate and scale one raw transaction.
    Returns a (1, n_features) array ready for the model.
    """

    transaction = _validate_transaction(transaction)

    processed = preprocess_transaction(transaction.flatten().tolist())

    return np.array(processed).reshape(1, -1)


# ==========================================================
# Fraud Probability Function
# ==========================================================

def predict_probability(transaction):
    """
    Predict fraud probability (0.0 to 1.0).
    """

    try:

        logger.info("Calculating Fraud Probability")

        probability = float(model.predict_proba(_prepare(transaction))[0][1])

        logger.info(f"Fraud Probability Calculated : {probability}")

        return probability

    except Exception as e:

        logger.exception("Fraud Probability Calculation Failed")

        raise RuntimeError(
            f"Probability prediction failed: {e}"
        )


# ==========================================================
# Prediction Function
# ==========================================================

def predict(transaction):
    """
    Predict 1 (Fraud) or 0 (Genuine).

    A transaction is Fraud (1) only when the decision is BLOCK.
    """

    try:

        logger.info("Starting Model Prediction")

        probability = predict_probability(transaction)

        prediction = 1 if decide(probability) == "BLOCK" else 0

        logger.info(f"Prediction Completed Successfully : {prediction}")

        return prediction

    except Exception as e:

        logger.exception("Prediction Failed")

        raise RuntimeError(
            f"Prediction failed: {e}"
        )


# ==========================================================
# SHAP Explanation
# ==========================================================

_explainer = None


def _get_explainer():
    """
    Build the SHAP explainer on first use (importing SHAP is slow,
    so it is not loaded at startup).
    """

    global _explainer

    if _explainer is None:

        import shap

        _explainer = shap.TreeExplainer(model)

    return _explainer


def explain(transaction, top_k=5):
    """
    Explain one prediction with SHAP.

    Returns the top_k features that moved the score the most:

        [{"feature": "V14", "value": -6.48, "impact": 2.31,
          "direction": "increases fraud risk"}, ...]

    impact > 0 pushes the score towards fraud,
    impact < 0 pushes it towards genuine.
    Returns [] if SHAP is unavailable, so a prediction never fails
    just because the explanation failed.
    """

    try:

        raw = np.array(_validate_transaction(transaction)).flatten()

        scaled = _prepare(transaction)

        shap_values = np.array(_get_explainer().shap_values(scaled))

        shap_values = shap_values.reshape(-1)[: len(FEATURE_NAMES)]

        order = np.argsort(np.abs(shap_values))[::-1][:top_k]

        return [
            {
                "feature": FEATURE_NAMES[i],
                "value": round(float(raw[i]), 4),
                "impact": round(float(shap_values[i]), 4),
                "direction": (
                    "increases fraud risk"
                    if shap_values[i] > 0
                    else "decreases fraud risk"
                ),
            }
            for i in order
        ]

    except Exception:

        logger.exception("SHAP explanation failed")

        return []


# ==========================================================
# Full Scoring (one model call, used by the API)
# ==========================================================

def score_transaction(transaction, explain_mode="always"):
    """
    Score one transaction and return everything the API needs.

    explain_mode:
        "always"  - explain every transaction (manual predictions)
        "flagged" - explain only REVIEW / BLOCK (live simulator, saves time)
        "never"   - skip SHAP

    {
        "probability": 0.93,
        "prediction": 1,
        "decision": "BLOCK",
        "reasons": [...]
    }
    """

    probability = predict_probability(transaction)

    decision = decide(probability)

    reasons = []

    if explain_mode == "always" or (
        explain_mode == "flagged" and decision != "APPROVE"
    ):
        reasons = explain(transaction)

    return {
        "probability": probability,
        "prediction": 1 if decision == "BLOCK" else 0,
        "decision": decision,
        "reasons": reasons,
    }
