"""
test_prediction.py

Unit tests for the ML prediction pipeline.
"""

import pytest
import numpy as np


class TestValidation:
    """Tests for input validation logic."""

    def test_valid_transaction_has_30_features(self):
        """Transaction must have exactly 30 features (Time + V1-V28 + Amount)."""

        from ml.predict import _validate_transaction

        # Valid: 30 features
        features = [0.0] * 30
        result = _validate_transaction(features)

        assert result.shape == (1, 30)

    def test_invalid_transaction_wrong_feature_count(self):
        """Raise ValueError if feature count is wrong."""

        from ml.predict import _validate_transaction

        features = [0.0] * 10

        with pytest.raises(ValueError, match="Expected"):
            _validate_transaction(features)

    def test_invalid_transaction_none(self):
        """Raise ValueError if transaction is None."""

        from ml.predict import _validate_transaction

        with pytest.raises(ValueError, match="None"):
            _validate_transaction(None)


class TestPrediction:
    """Tests for model prediction."""

    def test_predict_returns_int(self):
        """predict() should return 0 or 1."""

        from ml.predict import predict

        features = [0.0] * 30
        result = predict(features)

        assert isinstance(result, int)
        assert result in [0, 1]

    def test_predict_probability_returns_float(self):
        """predict_probability() should return a float between 0 and 1."""

        from ml.predict import predict_probability

        features = [0.0] * 30
        result = predict_probability(features)

        assert isinstance(result, float)
        assert 0.0 <= result <= 1.0

    def test_genuine_transaction_low_probability(self):
        """
        A transaction with all zeros should have low fraud probability.
        (All PCA features at mean = normal behavior)
        """

        from ml.predict import predict_probability

        features = [0.0] * 30
        probability = predict_probability(features)

        # Expect low fraud probability for normal features
        assert probability < 0.5


class TestPreprocessing:
    """Tests for inference preprocessing."""

    def test_preprocess_transaction_scales_time_and_amount(self):
        """preprocess_transaction should modify first and last elements."""

        from ml.inference import preprocess_transaction

        features = [1000.0] + [0.0] * 28 + [150.0]
        processed = preprocess_transaction(features)

        # Time (index 0) and Amount (index -1) should be scaled
        assert processed[0] != 1000.0
        assert processed[-1] != 150.0

        # V1-V28 should remain unchanged
        for i in range(1, 29):
            assert processed[i] == 0.0
