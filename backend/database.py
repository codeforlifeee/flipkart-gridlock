"""
TrafficVision AI — Database Layer
SQLAlchemy ORM models + SQLite engine.
Designed for easy migration to PostgreSQL.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    create_engine, Column, String, Float, Integer, Boolean,
    DateTime, Text, JSON, ForeignKey, Index
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from backend.config import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency for database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_uuid():
    return str(uuid.uuid4())


class Vehicle(Base):
    """Detected vehicle records."""
    __tablename__ = "vehicles"

    id = Column(String, primary_key=True, default=generate_uuid)
    vehicle_type = Column(String(50), nullable=False)
    plate_number = Column(String(20), nullable=True)
    plate_confidence = Column(Float, nullable=True)
    first_seen = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_seen = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    bbox = Column(JSON, nullable=True)  # [x1, y1, x2, y2]
    track_id = Column(Integer, nullable=True)
    metadata_json = Column(JSON, nullable=True)

    violations = relationship("Violation", back_populates="vehicle")

    __table_args__ = (
        Index("idx_vehicle_plate", "plate_number"),
        Index("idx_vehicle_type", "vehicle_type"),
    )


class Violation(Base):
    """Detected violations."""
    __tablename__ = "violations"

    id = Column(String, primary_key=True, default=generate_uuid)
    violation_type = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)
    reason = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    vehicle_id = Column(String, ForeignKey("vehicles.id"), nullable=True)
    vehicle_type = Column(String(50), nullable=True)
    plate_number = Column(String(20), nullable=True)
    location = Column(String(200), nullable=True)
    image_path = Column(String(500), nullable=True)
    evidence_id = Column(String, ForeignKey("evidence.id"), nullable=True)
    bbox = Column(JSON, nullable=True)
    metadata_json = Column(JSON, nullable=True)

    vehicle = relationship("Vehicle", back_populates="violations")
    evidence = relationship("Evidence", back_populates="violation")

    __table_args__ = (
        Index("idx_violation_type", "violation_type"),
        Index("idx_violation_timestamp", "timestamp"),
        Index("idx_violation_plate", "plate_number"),
    )


class Evidence(Base):
    """Generated evidence cards."""
    __tablename__ = "evidence"

    id = Column(String, primary_key=True, default=generate_uuid)
    violation_id = Column(String, nullable=True)
    image_path = Column(String(500), nullable=False)
    annotated_image_path = Column(String(500), nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    violation_type = Column(String(50), nullable=True)
    vehicle_type = Column(String(50), nullable=True)
    plate_number = Column(String(20), nullable=True)
    confidence = Column(Float, nullable=True)
    detections_json = Column(JSON, nullable=True)
    metadata_json = Column(JSON, nullable=True)

    violation = relationship("Violation", back_populates="evidence")


class AnalyticsSnapshot(Base):
    """Cached analytics computations."""
    __tablename__ = "analytics_snapshots"

    id = Column(String, primary_key=True, default=generate_uuid)
    snapshot_type = Column(String(50), nullable=False)  # daily, weekly, monthly
    computed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    data_json = Column(JSON, nullable=False)
    period_start = Column(DateTime, nullable=True)
    period_end = Column(DateTime, nullable=True)


def init_db():
    """Create all tables."""
    Base.metadata.create_all(bind=engine)


def drop_db():
    """Drop all tables (for testing)."""
    Base.metadata.drop_all(bind=engine)
