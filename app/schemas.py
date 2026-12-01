"""
schemas.py

Pydantic schemas for request validation and response serialization.
"""

import json

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime


# ==========================================
# Health Response
# ==========================================

class HealthResponse(BaseModel):
    status: str
    model: str
    version: str


# ==========================================
# Prediction Request
# ==========================================

class PredictionRequest(BaseModel):

    Time: float

    V1: float
    V2: float
    V3: float
    V4: float
    V5: float
    V6: float
    V7: float
    V8: float
    V9: float
    V10: float
    V11: float
    V12: float
    V13: float
    V14: float
    V15: float
    V16: float
    V17: float
    V18: float
    V19: float
    V20: float
    V21: float
    V22: float
    V23: float
    V24: float
    V25: float
    V26: float
    V27: float
    V28: float

    Amount: float

    def to_feature_list(self):

        return [

            self.Time,

            self.V1,
            self.V2,
            self.V3,
            self.V4,
            self.V5,
            self.V6,
            self.V7,
            self.V8,
            self.V9,
            self.V10,
            self.V11,
            self.V12,
            self.V13,
            self.V14,
            self.V15,
            self.V16,
            self.V17,
            self.V18,
            self.V19,
            self.V20,
            self.V21,
            self.V22,
            self.V23,
            self.V24,
            self.V25,
            self.V26,
            self.V27,
            self.V28,

            self.Amount

        ]


# ==========================================
# Prediction Response
# ==========================================

class Reason(BaseModel):
    """One SHAP reason: a feature that moved the fraud score."""

    feature: str
    value: float
    impact: float
    direction: str


class PredictionResponse(BaseModel):

    prediction: int

    fraud_probability: float

    label: str

    decision: str = "APPROVE"

    reasons: List[Reason] = []


# ==========================================
# Transaction Out (for history)
# ==========================================

class TransactionOut(BaseModel):

    id: int
    transaction_time: float
    amount: float
    prediction: int
    fraud_probability: float
    decision: Optional[str] = None
    source: Optional[str] = None
    actual_label: Optional[int] = None
    reasons: List[Reason] = []
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

    @field_validator("reasons", mode="before")
    @classmethod
    def parse_reasons(cls, value):
        """The database stores reasons as JSON text."""

        if value is None or value == "":
            return []

        if isinstance(value, str):
            return json.loads(value)

        return value


# ==========================================
# Paginated Transaction Response
# ==========================================

class PaginatedTransactionResponse(BaseModel):

    transactions: List[TransactionOut]
    total: int
    page: int
    page_size: int
    total_pages: int


# ==========================================
# Stats Response
# ==========================================

class StatsResponse(BaseModel):

    total_transactions: int
    approve_count: int = 0
    review_count: int = 0
    block_count: int = 0
    fraud_count: int
    genuine_count: int
    fraud_rate: float
    avg_fraud_probability: float
    avg_transaction_amount: float
    avg_fraud_amount: float
    recent_transactions: List[TransactionOut]


# ==========================================
# Live Simulator
# ==========================================

class SimulatorStartRequest(BaseModel):

    rate_per_second: float = Field(default=2.0, gt=0, le=20)

    fraud_ratio: float = Field(default=0.1, ge=0, le=1)


class SimulatorStatus(BaseModel):

    running: bool
    rate_per_second: float
    fraud_ratio: float
    processed: int
    caught: int
    missed: int
    last_error: Optional[str] = None


# ==========================================
# Model Information
# ==========================================

class ModelInfoResponse(BaseModel):

    model: str
    review_threshold: float
    block_threshold: float
    assumptions: dict = {}
    at_default_threshold: dict = {}
    at_review_threshold: dict = {}
    at_block_threshold: dict = {}
