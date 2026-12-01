from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import Float
from sqlalchemy import String
from sqlalchemy import Text
from sqlalchemy import DateTime
from sqlalchemy import func

from database.connection import Base


class Transaction(Base):
    """
    Transaction table.
    """

    __tablename__ = "transactions"

    # -----------------------------------
    # Primary Key
    # -----------------------------------

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # -----------------------------------
    # Transaction Features
    # -----------------------------------

    transaction_time = Column(
        Float,
        nullable=False
    )

    amount = Column(
        Float,
        nullable=False
    )

    # -----------------------------------
    # Prediction
    # -----------------------------------

    prediction = Column(
        Integer,
        nullable=False
    )

    fraud_probability = Column(
        Float,
        nullable=False
    )

    # -----------------------------------
    # Decision layer (APPROVE / REVIEW / BLOCK)
    # -----------------------------------

    decision = Column(
        String(10),
        nullable=True
    )

    # -----------------------------------
    # Top SHAP reasons, stored as JSON text
    # -----------------------------------

    reasons = Column(
        Text,
        nullable=True
    )

    # -----------------------------------
    # Where it came from: "manual" or "simulator"
    # -----------------------------------

    source = Column(
        String(20),
        nullable=True
    )

    # -----------------------------------
    # True label (only known for simulated transactions)
    # -----------------------------------

    actual_label = Column(
        Integer,
        nullable=True
    )

    # -----------------------------------
    # Timestamp
    # -----------------------------------

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
