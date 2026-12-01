"""
services.py

Business logic layer for the Fraud Detection API.
"""

import math

from ml.predict import score_transaction

from database.crud import (
    create_transaction,
    get_all_transactions,
    get_transaction_by_id,
    get_fraud_stats,
    get_recent_transactions,
)

from utils.logger import logger


# ==========================================================
# Score + Save (shared by the API and the live simulator)
# ==========================================================

def score_and_store(
    features,
    db,
    source="manual",
    actual_label=None,
    explain_mode="always"
):
    """
    Score one transaction (list of 30 raw features), save it,
    and return the scoring result.

    The feature order is: Time, V1..V28, Amount.
    """

    result = score_transaction(features, explain_mode=explain_mode)

    create_transaction(

        db=db,

        transaction_time=features[0],

        amount=features[-1],

        prediction=result["prediction"],

        fraud_probability=result["probability"],

        decision=result["decision"],

        reasons=result["reasons"],

        source=source,

        actual_label=actual_label

    )

    return result


# ==========================================================
# Predict Transaction
# ==========================================================

def predict_transaction(request, db):

    logger.info("Starting Prediction Service")

    features = request.to_feature_list()

    result = score_and_store(features, db, source="manual")

    logger.info(
        f"Decision={result['decision']} "
        f"Probability={result['probability']:.6f}"
    )

    return {

        "prediction": result["prediction"],

        "fraud_probability": round(result["probability"], 6),

        "label": "Fraud" if result["prediction"] == 1 else "Genuine",

        "decision": result["decision"],

        "reasons": result["reasons"],

    }


# ==========================================================
# Get Transactions (Paginated)
# ==========================================================

def get_transactions_service(db, page: int = 1, page_size: int = 20):

    logger.info(f"Fetching Transactions Page={page}")

    skip = (page - 1) * page_size

    transactions, total = get_all_transactions(
        db=db,
        skip=skip,
        limit=page_size
    )

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return {
        "transactions": transactions,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


# ==========================================================
# Get Transaction By ID
# ==========================================================

def get_transaction_service(db, transaction_id: int):

    logger.info(f"Fetching Transaction ID={transaction_id}")

    transaction = get_transaction_by_id(
        db=db,
        transaction_id=transaction_id
    )

    return transaction


# ==========================================================
# Get Dashboard Stats
# ==========================================================

def get_stats_service(db):

    logger.info("Generating Dashboard Statistics")

    stats = get_fraud_stats(db=db)

    recent = get_recent_transactions(db=db, limit=10)

    stats["recent_transactions"] = recent

    logger.info("Dashboard Statistics Generated")

    return stats
