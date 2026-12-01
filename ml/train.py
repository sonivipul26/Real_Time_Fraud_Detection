"""
train.py

Standalone ML training script for the Fraud Detection project.

This script replicates the notebook pipeline as production code:
1. Load raw data
2. Preprocess (remove duplicates, split, scale)
3. Train XGBoost model
4. Evaluate model
5. Save model, scaler, and metrics

Usage:
    python -m ml.train

Author: Vipul Soni
"""

import json
import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
)

from xgboost import XGBClassifier

from ml.config import (
    RAW_DATA_PATH,
    PROCESSED_DATA_DIR,
    MODELS_DIR,
    ARTIFACTS_DIR,
    SCALER_PATH,
    XGBOOST_MODEL_PATH,
)

from ml.data_loader import load_raw_data
from ml.preprocessing import (
    remove_duplicates,
    split_features_target,
    split_train_test,
    scale_features,
    save_scaler,
)

from utils.logger import logger


def train():
    """
    Full training pipeline.
    """

    logger.info("=" * 60)
    logger.info("STARTING ML TRAINING PIPELINE")
    logger.info("=" * 60)

    # ==========================================
    # Step 1: Load Data
    # ==========================================

    logger.info("Step 1: Loading Raw Data...")

    df = load_raw_data()

    logger.info(f"Dataset Shape: {df.shape}")
    logger.info(f"Class Distribution:\n{df['Class'].value_counts()}")

    # ==========================================
    # Step 2: Remove Duplicates
    # ==========================================

    logger.info("Step 2: Removing Duplicates...")

    df = remove_duplicates(df)

    # ==========================================
    # Step 3: Split Features and Target
    # ==========================================

    logger.info("Step 3: Splitting Features and Target...")

    X, y = split_features_target(df)

    logger.info(f"Features Shape: {X.shape}")
    logger.info(f"Target Shape: {y.shape}")

    # ==========================================
    # Step 4: Train-Test Split
    # ==========================================

    logger.info("Step 4: Train-Test Split (80/20, stratified)...")

    X_train, X_test, y_train, y_test = split_train_test(X, y)

    logger.info(f"X_train: {X_train.shape}")
    logger.info(f"X_test:  {X_test.shape}")

    # ==========================================
    # Step 5: Scale Features
    # ==========================================

    logger.info("Step 5: Scaling Time and Amount...")

    X_train, X_test, scaler = scale_features(X_train, X_test)

    save_scaler(scaler)

    logger.info("Scaler Saved")

    # ==========================================
    # Step 6: Save Processed Data
    # ==========================================

    logger.info("Step 6: Saving Processed Data...")

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    X_train.to_csv(PROCESSED_DATA_DIR / "X_train.csv", index=False)
    X_test.to_csv(PROCESSED_DATA_DIR / "X_test.csv", index=False)
    y_train.to_csv(PROCESSED_DATA_DIR / "y_train.csv", index=False)
    y_test.to_csv(PROCESSED_DATA_DIR / "y_test.csv", index=False)

    logger.info("Processed Data Saved")

    # ==========================================
    # Step 7: Calculate scale_pos_weight
    # ==========================================

    negative_count = (y_train == 0).sum()
    positive_count = (y_train == 1).sum()
    scale_pos_weight = negative_count / positive_count

    logger.info(f"Negative (Genuine): {negative_count}")
    logger.info(f"Positive (Fraud):   {positive_count}")
    logger.info(f"scale_pos_weight:   {scale_pos_weight:.2f}")

    # ==========================================
    # Step 8: Train XGBoost
    # ==========================================

    logger.info("Step 7: Training XGBoost Model...")

    model = XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        scale_pos_weight=scale_pos_weight,
        use_label_encoder=False,
        eval_metric="logloss",
        random_state=42,
    )

    model.fit(X_train, y_train)

    logger.info("XGBoost Model Trained Successfully")

    # ==========================================
    # Step 9: Evaluate Model
    # ==========================================

    logger.info("Step 8: Evaluating Model...")

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_prob)
    cm = confusion_matrix(y_test, y_pred)

    logger.info(f"Accuracy:  {accuracy:.5f}")
    logger.info(f"Precision: {precision:.4f}")
    logger.info(f"Recall:    {recall:.4f}")
    logger.info(f"F1 Score:  {f1:.4f}")
    logger.info(f"ROC-AUC:   {roc_auc:.4f}")
    logger.info(f"Confusion Matrix:\n{cm}")

    report = classification_report(y_test, y_pred)
    logger.info(f"Classification Report:\n{report}")

    # ==========================================
    # Step 10: Save Model
    # ==========================================

    logger.info("Step 9: Saving Model...")

    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, XGBOOST_MODEL_PATH)

    logger.info(f"Model Saved: {XGBOOST_MODEL_PATH}")

    # ==========================================
    # Step 11: Save Metrics
    # ==========================================

    logger.info("Step 10: Saving Metrics...")

    metrics = {
        "model": "XGBoost",
        "accuracy": round(accuracy, 5),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(roc_auc, 4),
        "confusion_matrix": {
            "TP": int(cm[1][1]),
            "TN": int(cm[0][0]),
            "FP": int(cm[0][1]),
            "FN": int(cm[1][0]),
        },
        "scale_pos_weight": round(scale_pos_weight, 2),
        "n_estimators": 100,
        "max_depth": 6,
        "learning_rate": 0.1,
    }

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    metrics_path = ARTIFACTS_DIR / "metrics.json"

    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=4)

    logger.info(f"Metrics Saved: {metrics_path}")

    # ==========================================
    # Done
    # ==========================================

    logger.info("=" * 60)
    logger.info("ML TRAINING PIPELINE COMPLETED SUCCESSFULLY")
    logger.info("=" * 60)

    return metrics


if __name__ == "__main__":

    train()
