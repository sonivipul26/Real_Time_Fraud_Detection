"""
routes.py

API route definitions for the Fraud Detection API.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from utils.logger import logger

from database.connection import get_db

from app.schemas import (
    HealthResponse,
    PredictionRequest,
    PredictionResponse,
    TransactionOut,
    PaginatedTransactionResponse,
    StatsResponse,
    SimulatorStartRequest,
    SimulatorStatus,
    ModelInfoResponse,
)

from app.simulator import simulator

from ml.predict import REVIEW_THRESHOLD, BLOCK_THRESHOLD, THRESHOLD_INFO

from app.services import (
    predict_transaction,
    get_transactions_service,
    get_transaction_service,
    get_stats_service,
)

from app.config import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE

router = APIRouter()


# ==========================================================
# Health Endpoint
# ==========================================================

@router.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"]
)
def health():

    logger.info("Health Endpoint Called")

    return {
        "status": "healthy",
        "model": "XGBoost",
        "version": "1.0.0"
    }


# ==========================================================
# Prediction Endpoint
# ==========================================================

@router.post(
    "/predict",
    response_model=PredictionResponse,
    tags=["Prediction"]
)
def predict_api(
    request: PredictionRequest,
    db: Session = Depends(get_db)
):

    logger.info("Prediction API Called")

    result = predict_transaction(
        request=request,
        db=db
    )

    logger.info("Prediction Completed Successfully")

    return result


# ==========================================================
# Transaction History (Paginated)
# ==========================================================

@router.get(
    "/transactions",
    response_model=PaginatedTransactionResponse,
    tags=["Transactions"]
)
def get_transactions(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(
        DEFAULT_PAGE_SIZE,
        ge=1,
        le=MAX_PAGE_SIZE,
        description="Items per page"
    ),
    db: Session = Depends(get_db)
):

    logger.info(f"Transaction History API Called (page={page})")

    result = get_transactions_service(
        db=db,
        page=page,
        page_size=page_size
    )

    return result


# ==========================================================
# Single Transaction By ID
# ==========================================================

@router.get(
    "/transactions/{transaction_id}",
    response_model=TransactionOut,
    tags=["Transactions"]
)
def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):

    logger.info(f"Transaction Detail API Called (ID={transaction_id})")

    transaction = get_transaction_service(
        db=db,
        transaction_id=transaction_id
    )

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail=f"Transaction {transaction_id} not found"
        )

    return transaction


# ==========================================================
# Dashboard Statistics
# ==========================================================

@router.get(
    "/stats",
    response_model=StatsResponse,
    tags=["Dashboard"]
)
def get_stats(
    db: Session = Depends(get_db)
):

    logger.info("Dashboard Stats API Called")

    stats = get_stats_service(db=db)

    return stats


# ==========================================================
# Model Information (thresholds and their trade-offs)
# ==========================================================

@router.get(
    "/model/info",
    response_model=ModelInfoResponse,
    tags=["System"]
)
def model_info():

    return {
        "model": "XGBoost",
        "review_threshold": REVIEW_THRESHOLD,
        "block_threshold": BLOCK_THRESHOLD,
        "assumptions": THRESHOLD_INFO.get("assumptions", {}),
        "at_default_threshold": THRESHOLD_INFO.get("at_default_0.5", {}),
        "at_review_threshold": THRESHOLD_INFO.get("at_review_threshold", {}),
        "at_block_threshold": THRESHOLD_INFO.get("at_block_threshold", {}),
    }


# ==========================================================
# Live Simulator
# ==========================================================

@router.post(
    "/simulator/start",
    response_model=SimulatorStatus,
    tags=["Simulator"]
)
def start_simulator(request: SimulatorStartRequest):

    logger.info("Simulator Start Called")

    simulator.start(
        rate_per_second=request.rate_per_second,
        fraud_ratio=request.fraud_ratio
    )

    return simulator.status()


@router.post(
    "/simulator/stop",
    response_model=SimulatorStatus,
    tags=["Simulator"]
)
def stop_simulator():

    logger.info("Simulator Stop Called")

    simulator.stop()

    return simulator.status()


@router.get(
    "/simulator/status",
    response_model=SimulatorStatus,
    tags=["Simulator"]
)
def simulator_status():

    return simulator.status()
