"""
simulator.py

Live transaction simulator.

Replays real, held-out test transactions (the model never saw them during
training) into the scoring pipeline at a fixed rate, like a payment system
sending a stream of transactions.

How it works:
    1. A background thread wakes up every 1/rate seconds.
    2. It picks a random transaction from the test set
       (fraud with probability `fraud_ratio`, otherwise genuine).
    3. It scores it, saves it to the database, and updates the counters.
    4. The dashboard polls /stats and shows the new rows.

Because the true label is known, the simulator can also report how many
frauds the system caught and how many it missed.
"""

import random
import threading

from database.connection import SessionLocal
from utils.logger import logger


class TransactionSimulator:

    def __init__(self):

        self._thread = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()

        self._fraud_rows = None
        self._genuine_rows = None

        self.rate_per_second = 2.0
        self.fraud_ratio = 0.1

        self.processed = 0
        self.caught = 0
        self.missed = 0
        self.last_error = None

    # ------------------------------------------------------
    # Data
    # ------------------------------------------------------

    def _load_data(self):
        """
        Load the raw test split (same split used for training).
        Done once, the first time the simulator starts.
        """

        if self._fraud_rows is not None:
            return

        logger.info("Simulator: loading test transactions...")

        from ml.data_loader import load_raw_data
        from ml.preprocessing import (
            remove_duplicates,
            split_features_target,
            split_train_test,
        )

        df = remove_duplicates(load_raw_data())

        X, y = split_features_target(df)

        _, X_test, _, y_test = split_train_test(X, y)

        rows = X_test.values.tolist()
        labels = y_test.values.tolist()

        self._fraud_rows = [r for r, l in zip(rows, labels) if l == 1]
        self._genuine_rows = [r for r, l in zip(rows, labels) if l == 0]

        logger.info(
            f"Simulator ready: {len(self._fraud_rows)} fraud, "
            f"{len(self._genuine_rows)} genuine test transactions"
        )

    # ------------------------------------------------------
    # Background loop
    # ------------------------------------------------------

    def _run(self):

        # Imported here to avoid a circular import with services.
        from app.services import score_and_store

        while not self._stop_event.is_set():

            try:

                is_fraud = random.random() < self.fraud_ratio

                pool = self._fraud_rows if is_fraud else self._genuine_rows

                features = random.choice(pool)

                db = SessionLocal()

                try:
                    result = score_and_store(
                        features,
                        db,
                        source="simulator",
                        actual_label=1 if is_fraud else 0,
                        explain_mode="flagged",
                    )
                finally:
                    db.close()

                with self._lock:

                    self.processed += 1

                    if is_fraud:
                        if result["decision"] == "APPROVE":
                            self.missed += 1
                        else:
                            self.caught += 1

                self.last_error = None

            except Exception as e:

                logger.exception("Simulator error")
                self.last_error = str(e)

            self._stop_event.wait(1.0 / self.rate_per_second)

    # ------------------------------------------------------
    # Public controls
    # ------------------------------------------------------

    def start(self, rate_per_second=2.0, fraud_ratio=0.1):

        if self.running:
            return

        self._load_data()

        self.rate_per_second = rate_per_second
        self.fraud_ratio = fraud_ratio

        self.processed = 0
        self.caught = 0
        self.missed = 0
        self.last_error = None

        self._stop_event.clear()

        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

        logger.info(
            f"Simulator started (rate={rate_per_second}/s, "
            f"fraud_ratio={fraud_ratio})"
        )

    def stop(self):

        self._stop_event.set()

        if self._thread is not None:
            self._thread.join(timeout=5)

        self._thread = None

        logger.info("Simulator stopped")

    @property
    def running(self):

        return self._thread is not None and self._thread.is_alive()

    def status(self):

        with self._lock:
            return {
                "running": self.running,
                "rate_per_second": self.rate_per_second,
                "fraud_ratio": self.fraud_ratio,
                "processed": self.processed,
                "caught": self.caught,
                "missed": self.missed,
                "last_error": self.last_error,
            }


simulator = TransactionSimulator()
