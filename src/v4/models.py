"""SQLAlchemy ORM models for SMOP V4/V5 Application & Identity Layer."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
)
from sqlalchemy.orm import relationship
from src.v4.database import Base


def utc_now():
    """Return timezone-aware current UTC time."""
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    # Relationships
    datasets = relationship("Dataset", back_populates="owner", cascade="all, delete-orphan")
    prediction_runs = relationship("PredictionRun", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User id={self.id} email='{self.email}'>"


class DatasetStatus:
    UPLOADED = "UPLOADED"
    UNDERSTANDING = "UNDERSTANDING"
    ADAPTING = "ADAPTING"
    READY = "READY"
    INCOMPATIBLE = "INCOMPATIBLE"
    FAILED = "FAILED"


class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_hash = Column(String(64), nullable=False)  # SHA-256
    status = Column(String(50), default=DatasetStatus.READY, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    storage_path = Column(String(512), nullable=True)  # File persistence path on disk
    row_count = Column(Integer, nullable=True)
    column_count = Column(Integer, nullable=True)
    uploaded_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    # Relationships
    owner = relationship("User", back_populates="datasets")
    processing_runs = relationship("ProcessingRun", back_populates="dataset", cascade="all, delete-orphan")
    prediction_runs = relationship("PredictionRun", back_populates="dataset")

    def __repr__(self):
        return f"<Dataset id='{self.id}' filename='{self.filename}' user_id={self.user_id} active={self.is_active}>"


class ProcessingRun(Base):
    __tablename__ = "processing_runs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    dataset_id = Column(String(36), ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(50), nullable=False)
    stage = Column(String(50), nullable=True)
    progress_pct = Column(Integer, default=0, nullable=False)
    details = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    # Relationships
    dataset = relationship("Dataset", back_populates="processing_runs")


class PredictionRun(Base):
    __tablename__ = "prediction_runs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    dataset_id = Column(String(36), ForeignKey("datasets.id", ondelete="SET NULL"), nullable=True)
    model_id = Column(String(100), nullable=True)
    location = Column(String(100), nullable=False)
    temperature = Column(Float, nullable=True)
    rainfall = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    previous_cases = Column(Float, nullable=True)
    predicted_cases = Column(Float, nullable=False)
    risk_category = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    # Relationships
    user = relationship("User", back_populates="prediction_runs")
    dataset = relationship("Dataset", back_populates="prediction_runs")
