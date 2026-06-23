"""
TrafficVision AI — API Schemas
Pydantic models for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ─── Response Models ──────────────────────────────────────────

class DetectionResult(BaseModel):
    bbox: list[int] = Field(..., description="Bounding box [x1,y1,x2,y2]")
    confidence: float
    class_name: str
    vehicle_type: Optional[str] = None


class ViolationResponse(BaseModel):
    violation: bool
    type: str
    confidence: float
    reason: str
    timestamp: str
    vehicle_id: str = ""
    vehicle_type: str = ""
    plate_number: str = ""
    severity: str = ""
    fine_amount: int = 0
    bbox: Optional[list] = None
    rider_count: int = 0


class AnalysisResponse(BaseModel):
    success: bool
    image_id: str
    timestamp: str
    processing_time_ms: float
    vehicles_detected: int
    people_detected: int
    violations_found: int
    vehicle_detections: list[dict]
    people_detections: list[dict]
    helmet_detections: list[dict]
    seatbelt_detections: list[dict]
    violations: list[dict]
    evidence: Optional[dict] = None
    plate_numbers: list[str] = []


class ViolationListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    violations: list[dict]


class AnalyticsResponse(BaseModel):
    total_violations: int
    today_violations: int
    violation_distribution: dict
    vehicle_distribution: dict
    confidence_stats: dict
    recent_violations: list[dict]
    hourly_trend: list[dict]
    daily_trend: list[dict]


class ModelHealthResponse(BaseModel):
    initialized: bool
    models: dict
    load_times: dict


class EvidenceResponse(BaseModel):
    evidence_id: str
    timestamp: str
    violation_type: str
    vehicle_type: str
    plate_number: str
    confidence: float
    annotated_image_url: str
    card_image_url: str


class SystemStatusResponse(BaseModel):
    status: str
    uptime_seconds: float
    models_loaded: bool
    database_connected: bool
    total_violations: int
    total_evidence: int
    disk_usage_mb: float
