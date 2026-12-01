"""
main.py

Entry point of the Real-Time Financial Fraud Detection API.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.routes import router
from app.config import (
    API_TITLE,
    API_DESCRIPTION,
    API_VERSION,
    CORS_ORIGINS,
)

from database.init_db import create_tables
from utils.logger import logger


# ==========================================
# Lifespan (Startup / Shutdown)
# ==========================================

@asynccontextmanager
async def lifespan(app):
    # Startup
    logger.info("=" * 60)
    logger.info("Starting Real-Time Financial Fraud Detection API...")
    logger.info(f"Application Version : {API_VERSION}")

    logger.info("Creating Database Tables...")
    create_tables()
    logger.info("Database Tables Ready")

    logger.info("=" * 60)

    yield

    # Shutdown
    logger.info("Shutting down API...")

    from app.simulator import simulator
    simulator.stop()


# ==========================================
# Create FastAPI Application
# ==========================================

app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ==========================================
# CORS Middleware
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# Global Exception Handler
# ==========================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):

    logger.exception(f"Unhandled Exception: {exc}")

    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": str(exc)
        }
    )


# ==========================================
# Register Routes
# ==========================================

app.include_router(router)

logger.info("All API Routes Registered Successfully.")


# ==========================================
# Home Endpoint
# ==========================================

@app.get("/", tags=["System"])
def home():

    logger.info("Home Endpoint Accessed")

    return {
        "message": "Welcome to Real-Time Financial Fraud Detection API",
        "status": "Running",
        "version": API_VERSION,
        "docs": "/docs",
    }