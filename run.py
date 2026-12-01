"""
run.py

Entry point for the Real-Time Financial Fraud Detection API.

Usage:
    python run.py
"""

import uvicorn

from database.init_db import create_tables
from utils.logger import logger


if __name__ == "__main__":

    # ==========================================
    # Create Database Tables
    # ==========================================

    logger.info("Initializing Database Tables...")

    create_tables()

    logger.info("Database Tables Ready")

    # ==========================================
    # Start FastAPI Server
    # ==========================================

    logger.info("Starting Uvicorn Server...")

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
