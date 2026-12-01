"""
crud.py

Database CRUD operations for transactions.
"""

import json

from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from database.models import Transaction

from utils.logger import logger


# ==========================================================
# Create Transaction
# ==========================================================

def create_transaction(
    db,
    transaction_time,
    amount,
    prediction,
    fraud_probability,
    decision=None,
    reasons=None,
    source="manual",
    actual_label=None
):

    logger.info("Creating Transaction Object")

    transaction = Transaction(

        transaction_time=transaction_time,

        amount=amount,

        prediction=prediction,

        fraud_probability=fraud_probability,

        decision=decision,

        reasons=json.dumps(reasons) if reasons else None,

        source=source,

        actual_label=actual_label

    )

    logger.info("Adding Transaction To Database Session")

    db.add(transaction)

    logger.info("Committing Transaction")

    db.commit()

    logger.info("Refreshing Database Object")

    db.refresh(transaction)

    logger.info(
        f"Transaction Saved Successfully (ID={transaction.id})"
    )

    return transaction


# ==========================================================
# Get All Transactions (Paginated)
# ==========================================================

def get_all_transactions(db: Session, skip: int = 0, limit: int = 20):
    """
    Retrieve paginated list of transactions,
    ordered by most recent first.
    """

    logger.info(f"Fetching Transactions (skip={skip}, limit={limit})")

    transactions = (
        db.query(Transaction)
        .order_by(desc(Transaction.id))
        .offset(skip)
        .limit(limit)
        .all()
    )

    total = db.query(func.count(Transaction.id)).scalar()

    logger.info(f"Fetched {len(transactions)} transactions (total={total})")

    return transactions, total


# ==========================================================
# Get Transaction By ID
# ==========================================================

def get_transaction_by_id(db: Session, transaction_id: int):
    """
    Retrieve a single transaction by its ID.
    """

    logger.info(f"Fetching Transaction ID={transaction_id}")

    transaction = (
        db.query(Transaction)
        .filter(Transaction.id == transaction_id)
        .first()
    )

    if transaction:
        logger.info(f"Transaction ID={transaction_id} Found")
    else:
        logger.warning(f"Transaction ID={transaction_id} Not Found")

    return transaction


# ==========================================================
# Get Fraud Statistics
# ==========================================================

def get_fraud_stats(db: Session):
    """
    Calculate aggregate fraud statistics.
    """

    logger.info("Calculating Fraud Statistics")

    total = db.query(func.count(Transaction.id)).scalar() or 0

    fraud_count = (
        db.query(func.count(Transaction.id))
        .filter(Transaction.prediction == 1)
        .scalar()
    ) or 0

    genuine_count = total - fraud_count

    fraud_rate = round((fraud_count / total * 100), 2) if total > 0 else 0.0

    avg_fraud_probability = (
        db.query(func.avg(Transaction.fraud_probability))
        .filter(Transaction.prediction == 1)
        .scalar()
    )

    avg_fraud_probability = (
        round(float(avg_fraud_probability), 4)
        if avg_fraud_probability else 0.0
    )

    avg_amount = (
        db.query(func.avg(Transaction.amount)).scalar()
    )

    avg_amount = round(float(avg_amount), 2) if avg_amount else 0.0

    avg_fraud_amount = (
        db.query(func.avg(Transaction.amount))
        .filter(Transaction.prediction == 1)
        .scalar()
    )

    avg_fraud_amount = (
        round(float(avg_fraud_amount), 2)
        if avg_fraud_amount else 0.0
    )

    def count_decision(name):
        return (
            db.query(func.count(Transaction.id))
            .filter(Transaction.decision == name)
            .scalar()
        ) or 0

    stats = {
        "review_count": count_decision("REVIEW"),
        "block_count": count_decision("BLOCK"),
        "approve_count": count_decision("APPROVE"),
        "total_transactions": total,
        "fraud_count": fraud_count,
        "genuine_count": genuine_count,
        "fraud_rate": fraud_rate,
        "avg_fraud_probability": avg_fraud_probability,
        "avg_transaction_amount": avg_amount,
        "avg_fraud_amount": avg_fraud_amount,
    }

    logger.info(f"Fraud Stats Calculated: {stats}")

    return stats


# ==========================================================
# Get Recent Transactions
# ==========================================================

def get_recent_transactions(db: Session, limit: int = 10):
    """
    Retrieve most recent transactions.
    """

    logger.info(f"Fetching {limit} Recent Transactions")

    transactions = (
        db.query(Transaction)
        .order_by(desc(Transaction.id))
        .limit(limit)
        .all()
    )

    logger.info(f"Fetched {len(transactions)} Recent Transactions")

    return transactions