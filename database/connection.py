import os

from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

from utils.logger import logger

# ==========================================
# Load Environment Variables
# ==========================================

load_dotenv()

# ==========================================
# Database Configuration
# ==========================================

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# ==========================================
# Build Database URL
# ==========================================
# Uses PostgreSQL if all env vars are set,
# otherwise falls back to SQLite for local dev.
# ==========================================

if all([DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD]):

    DATABASE_URL = (
        f"postgresql://{DB_USER}:{DB_PASSWORD}"
        f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )

    logger.info(
        f"Using PostgreSQL database: {DB_NAME}@{DB_HOST}:{DB_PORT}"
    )

else:

    DATABASE_URL = "sqlite:///./fraud_detection.db"

    logger.info(
        "PostgreSQL not configured. Using SQLite: fraud_detection.db"
    )


# ==========================================
# SQLAlchemy Engine
# ==========================================

connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args=connect_args
)

# ==========================================
# Session Factory
# ==========================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# ==========================================
# Database Dependency
# ==========================================

def get_db():
    """
    Create database session for every request.
    """

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()

# ==========================================
# Base Class
# ==========================================

Base = declarative_base()