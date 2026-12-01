"""
threshold.py

Cost-based threshold selection for the fraud model.

A model outputs a fraud probability. We must pick a cutoff to turn it into
a decision. The default cutoff of 0.5 ignores the fact that the two kinds
of mistakes cost very different amounts:

    False Negative (missed fraud)  -> bank loses the money     (expensive)
    False Positive (false alarm)   -> analyst reviews it       (cheap)

This script scans many cutoffs on the held-out test set and picks:

    REVIEW threshold : the cutoff with the lowest total cost. Reviewing is
                       cheap, so we accept some false alarms to catch more fraud.
    BLOCK  threshold : the lowest cutoff where at least MIN_BLOCK_PRECISION
                       of the flagged transactions are really fraud. Blocking
                       hurts genuine customers, so we only do it when sure.

Resulting decision rule:

    probability <  review  -> APPROVE
    review <= p <  block   -> REVIEW  (manual check by an analyst)
    probability >= block   -> BLOCK

Usage:
    python -m ml.threshold
"""

import json

import joblib
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import precision_recall_curve, average_precision_score

from ml.config import ARTIFACTS_DIR, XGBOOST_MODEL_PATH, THRESHOLD_PATH
from ml.data_loader import load_train_test_data

# ------------------------------------------------------------------
# Business assumptions (change these to match your scenario)
# ------------------------------------------------------------------

COST_MISSED_FRAUD = 500.0     # average money lost per undetected fraud
COST_FALSE_ALARM = 5.0        # cost of an analyst reviewing a genuine one
MIN_BLOCK_PRECISION = 0.90    # auto-block only if >= 90% of blocks are real fraud


def total_cost(y_true, y_prob, threshold):
    """Total business cost if we block everything >= threshold."""

    y_pred = y_prob >= threshold

    false_negatives = int(((y_pred == 0) & (y_true == 1)).sum())
    false_positives = int(((y_pred == 1) & (y_true == 0)).sum())

    return (
        false_negatives * COST_MISSED_FRAUD
        + false_positives * COST_FALSE_ALARM
    )


def metrics_at(y_true, y_prob, threshold):
    """Precision / recall / confusion counts at one threshold."""

    y_pred = y_prob >= threshold

    tp = int(((y_pred == 1) & (y_true == 1)).sum())
    fp = int(((y_pred == 1) & (y_true == 0)).sum())
    fn = int(((y_pred == 0) & (y_true == 1)).sum())
    tn = int(((y_pred == 0) & (y_true == 0)).sum())

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0

    return {
        "threshold": round(float(threshold), 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "TP": tp, "FP": fp, "FN": fn, "TN": tn,
        "total_cost": total_cost(y_true, y_prob, threshold),
    }


def main():

    model = joblib.load(XGBOOST_MODEL_PATH)

    _, X_test, _, y_test = load_train_test_data()

    y_true = np.asarray(y_test).ravel()
    y_prob = model.predict_proba(X_test)[:, 1]

    # ---- Search cutoffs on a log scale ----
    # XGBoost probabilities are very sharp (many near 0 or 1), so a log
    # scale gives enough resolution at both ends.
    candidates = np.unique(np.round(np.logspace(-4, -0.001, 400), 4))

    costs = [total_cost(y_true, y_prob, t) for t in candidates]

    # ---- REVIEW threshold: lowest total cost ----
    review_threshold = float(candidates[int(np.argmin(costs))])

    # ---- BLOCK threshold: first cutoff with enough precision ----
    block_threshold = 0.5

    for t in candidates:
        if t < review_threshold:
            continue
        m = metrics_at(y_true, y_prob, t)
        if m["precision"] >= MIN_BLOCK_PRECISION and m["recall"] > 0:
            block_threshold = float(t)
            break

    block_threshold = max(block_threshold, review_threshold)

    result = {
        "block_threshold": block_threshold,
        "review_threshold": review_threshold,
        "assumptions": {
            "cost_missed_fraud": COST_MISSED_FRAUD,
            "cost_false_alarm": COST_FALSE_ALARM,
            "min_block_precision": MIN_BLOCK_PRECISION,
        },
        "average_precision": round(
            float(average_precision_score(y_true, y_prob)), 4
        ),
        "at_default_0.5": metrics_at(y_true, y_prob, 0.5),
        "at_block_threshold": metrics_at(y_true, y_prob, block_threshold),
        "at_review_threshold": metrics_at(y_true, y_prob, review_threshold),
    }

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(THRESHOLD_PATH, "w") as f:
        json.dump(result, f, indent=4)

    # ---- Plot: precision-recall curve + cost curve ----
    precision, recall, _ = precision_recall_curve(y_true, y_prob)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    axes[0].plot(recall, precision, color="#6366f1")
    axes[0].scatter(
        [result["at_block_threshold"]["recall"]],
        [result["at_block_threshold"]["precision"]],
        color="#ef4444", zorder=3, label=f"BLOCK @ {block_threshold}",
    )
    axes[0].scatter(
        [result["at_review_threshold"]["recall"]],
        [result["at_review_threshold"]["precision"]],
        color="#6366f1", zorder=3, label=f"REVIEW @ {review_threshold}",
    )
    axes[0].scatter(
        [result["at_default_0.5"]["recall"]],
        [result["at_default_0.5"]["precision"]],
        color="#f59e0b", zorder=3, label="Default 0.5",
    )
    axes[0].set_xlabel("Recall")
    axes[0].set_ylabel("Precision")
    axes[0].set_title("Precision-Recall Curve")
    axes[0].legend()

    axes[1].plot(candidates, costs, color="#10b981")
    axes[1].axvline(review_threshold, color="#6366f1", linestyle="--",
                    label=f"Lowest cost @ {review_threshold}")
    axes[1].set_xscale("log")
    axes[1].set_xlabel("Threshold")
    axes[1].set_ylabel("Total cost")
    axes[1].set_title("Total Business Cost vs Threshold")
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(ARTIFACTS_DIR / "threshold_analysis.png", dpi=120)

    print(json.dumps(result, indent=4))
    print(f"\nSaved: {THRESHOLD_PATH}")


if __name__ == "__main__":
    main()
