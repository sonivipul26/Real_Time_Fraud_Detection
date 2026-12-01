from sqlalchemy import inspect, text

from database.connection import engine
from database.models import Base
from utils.logger import logger


# Columns added after the first version of the project.
# create_all() does not alter existing tables, so we add them here.
NEW_COLUMNS = {
    "decision": "VARCHAR(10)",
    "reasons": "TEXT",
    "source": "VARCHAR(20)",
    "actual_label": "INTEGER",
}


def add_missing_columns():
    """
    Lightweight migration: add new columns to an existing
    'transactions' table without losing any data.
    """

    inspector = inspect(engine)

    if "transactions" not in inspector.get_table_names():
        return

    existing = {c["name"] for c in inspector.get_columns("transactions")}

    with engine.begin() as connection:
        for name, sql_type in NEW_COLUMNS.items():
            if name not in existing:
                logger.info(f"Adding column transactions.{name}")
                connection.execute(
                    text(f"ALTER TABLE transactions ADD COLUMN {name} {sql_type}")
                )


def create_tables():
    """
    Create all database tables (and add new columns if needed).
    """

    Base.metadata.create_all(bind=engine)

    add_missing_columns()


if __name__ == "__main__":

    create_tables()

    print("Database tables created successfully.")
