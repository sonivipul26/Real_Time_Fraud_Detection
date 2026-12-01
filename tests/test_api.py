"""
test_api.py

Integration tests for the FastAPI endpoints.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from database.connection import Base, engine


# ==========================================
# Test Client Setup
# ==========================================

@pytest.fixture(autouse=True)
def setup_db():
    """Create tables before each test, drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


# ==========================================
# Sample Transaction Payload
# ==========================================

SAMPLE_TRANSACTION = {
    "Time": 0.0,
    "V1": -1.359807,
    "V2": -0.072781,
    "V3": 2.536347,
    "V4": 1.378155,
    "V5": -0.338321,
    "V6": 0.462388,
    "V7": 0.239599,
    "V8": 0.098698,
    "V9": 0.363787,
    "V10": 0.090794,
    "V11": -0.551600,
    "V12": -0.617801,
    "V13": -0.991390,
    "V14": -0.311169,
    "V15": 1.468177,
    "V16": -0.470401,
    "V17": 0.207971,
    "V18": 0.025791,
    "V19": 0.403993,
    "V20": 0.251412,
    "V21": -0.018307,
    "V22": 0.277838,
    "V23": -0.110474,
    "V24": 0.066928,
    "V25": 0.128539,
    "V26": -0.189115,
    "V27": 0.133558,
    "V28": -0.021053,
    "Amount": 149.62,
}


# ==========================================
# Tests: System Endpoints
# ==========================================

class TestSystemEndpoints:

    def test_home(self):
        """GET / should return welcome message."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["status"] == "Running"

    def test_health(self):
        """GET /health should return healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["model"] == "XGBoost"


# ==========================================
# Tests: Prediction Endpoint
# ==========================================

class TestPredictionEndpoint:

    def test_predict_returns_result(self):
        """POST /predict should return prediction and probability."""
        response = client.post("/predict", json=SAMPLE_TRANSACTION)
        assert response.status_code == 200
        data = response.json()
        assert "prediction" in data
        assert "fraud_probability" in data
        assert "label" in data
        assert data["prediction"] in [0, 1]
        assert 0.0 <= data["fraud_probability"] <= 1.0
        assert data["label"] in ["Fraud", "Genuine"]

    def test_predict_missing_fields(self):
        """POST /predict with incomplete data should return 422."""
        response = client.post("/predict", json={"Time": 0.0})
        assert response.status_code == 422


# ==========================================
# Tests: Transaction History Endpoints
# ==========================================

class TestTransactionEndpoints:

    def test_transactions_empty(self):
        """GET /transactions should return empty list initially."""
        response = client.get("/transactions")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["transactions"] == []

    def test_transactions_after_prediction(self):
        """After a prediction, transaction history should contain it."""
        # Make a prediction first
        client.post("/predict", json=SAMPLE_TRANSACTION)

        # Check history
        response = client.get("/transactions")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["transactions"]) == 1
        assert data["transactions"][0]["amount"] == 149.62

    def test_transaction_by_id(self):
        """GET /transactions/{id} should return specific transaction."""
        client.post("/predict", json=SAMPLE_TRANSACTION)

        response = client.get("/transactions/1")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 1

    def test_transaction_not_found(self):
        """GET /transactions/{id} with invalid ID returns 404."""
        response = client.get("/transactions/9999")
        assert response.status_code == 404

    def test_pagination(self):
        """Pagination should work correctly."""
        response = client.get("/transactions?page=1&page_size=5")
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 5


# ==========================================
# Tests: Stats Endpoint
# ==========================================

class TestStatsEndpoint:

    def test_stats_empty(self):
        """GET /stats should work with no data."""
        response = client.get("/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["total_transactions"] == 0
        assert data["fraud_rate"] == 0.0

    def test_stats_after_predictions(self):
        """GET /stats should reflect predictions."""
        # Make a prediction
        client.post("/predict", json=SAMPLE_TRANSACTION)

        response = client.get("/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["total_transactions"] == 1
        assert "fraud_count" in data
        assert "genuine_count" in data
        assert "recent_transactions" in data


# ==========================================
# Tests: Swagger Documentation
# ==========================================

class TestDocumentation:

    def test_swagger_ui(self):
        """Swagger docs should be accessible."""
        response = client.get("/docs")
        assert response.status_code == 200

    def test_openapi_json(self):
        """OpenAPI spec should be accessible."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "paths" in data
