"""
TrafficVision AI — Violation Types
Enum definitions and violation data structures.
"""
from enum import Enum
from dataclasses import dataclass
from typing import Optional


class ViolationType(str, Enum):
    HELMET_VIOLATION = "helmet_violation"
    SEATBELT_VIOLATION = "seatbelt_violation"
    TRIPLE_RIDING = "triple_riding"
    WRONG_SIDE_DRIVING = "wrong_side_driving"
    STOP_LINE_VIOLATION = "stop_line_violation"
    RED_LIGHT_VIOLATION = "red_light_violation"
    ILLEGAL_PARKING = "illegal_parking"


# Human-readable descriptions
VIOLATION_DESCRIPTIONS = {
    ViolationType.HELMET_VIOLATION: "Rider detected without helmet on a two-wheeler",
    ViolationType.SEATBELT_VIOLATION: "Driver/passenger detected without seatbelt in a four-wheeler",
    ViolationType.TRIPLE_RIDING: "More than two riders detected on a two-wheeler",
    ViolationType.WRONG_SIDE_DRIVING: "Vehicle traveling against the permitted lane direction",
    ViolationType.STOP_LINE_VIOLATION: "Vehicle crossed the stop line while signal was red",
    ViolationType.RED_LIGHT_VIOLATION: "Vehicle entered the intersection while signal was red",
    ViolationType.ILLEGAL_PARKING: "Vehicle parked in a restricted zone beyond the allowed duration",
}

# Severity levels
VIOLATION_SEVERITY = {
    ViolationType.HELMET_VIOLATION: "high",
    ViolationType.SEATBELT_VIOLATION: "high",
    ViolationType.TRIPLE_RIDING: "critical",
    ViolationType.WRONG_SIDE_DRIVING: "critical",
    ViolationType.STOP_LINE_VIOLATION: "medium",
    ViolationType.RED_LIGHT_VIOLATION: "critical",
    ViolationType.ILLEGAL_PARKING: "low",
}

# Fine amounts (INR)
VIOLATION_FINES = {
    ViolationType.HELMET_VIOLATION: 1000,
    ViolationType.SEATBELT_VIOLATION: 1000,
    ViolationType.TRIPLE_RIDING: 2000,
    ViolationType.WRONG_SIDE_DRIVING: 5000,
    ViolationType.STOP_LINE_VIOLATION: 2000,
    ViolationType.RED_LIGHT_VIOLATION: 5000,
    ViolationType.ILLEGAL_PARKING: 500,
}


@dataclass
class ViolationResult:
    """Structured result from a violation check."""
    violation: bool
    type: ViolationType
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
    metadata: Optional[dict] = None

    def to_dict(self) -> dict:
        return {
            "violation": self.violation,
            "type": self.type.value if isinstance(self.type, ViolationType) else self.type,
            "confidence": self.confidence,
            "reason": self.reason,
            "timestamp": self.timestamp,
            "vehicle_id": self.vehicle_id,
            "vehicle_type": self.vehicle_type,
            "plate_number": self.plate_number,
            "severity": self.severity,
            "fine_amount": self.fine_amount,
            "bbox": self.bbox,
            "rider_count": self.rider_count,
            "metadata": self.metadata,
        }
