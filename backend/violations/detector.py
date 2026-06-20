"""
TrafficVision AI — Violation Detection Engine
Core logic for all 7 violation types.
"""
import numpy as np
from datetime import datetime, timezone
from typing import Optional
from backend.violations.types import (
    ViolationType, ViolationResult, VIOLATION_DESCRIPTIONS,
    VIOLATION_SEVERITY, VIOLATION_FINES
)
from backend.config import (
    TWO_WHEELER_TYPES, FOUR_WHEELER_TYPES, TRIPLE_RIDING_THRESHOLD,
    ILLEGAL_PARKING_DURATION_SEC, WRONG_SIDE_ANGLE_THRESHOLD
)


class ViolationDetector:
    """
    Detects all 7 violation types by analyzing detection results
    from vehicle, people, helmet, and seatbelt models.
    """

    def __init__(self):
        self.allowed_direction = None  # Set via config or user input
        self.stop_line_y = None        # Y coordinate of stop line
        self.restricted_zones = []     # List of [x1,y1,x2,y2] restricted parking zones

    def detect_all_violations(
        self,
        vehicle_detections: list,
        people_detections: list,
        helmet_detections: list = None,
        seatbelt_detections: list = None,
        tracked_objects: list = None,
        signal_state: str = None,
    ) -> list[dict]:
        """
        Run all violation checks and return detected violations.

        Args:
            vehicle_detections: From VehicleDetector
            people_detections: From PeopleDetector
            helmet_detections: From HelmetDetector
            seatbelt_detections: From SeatbeltDetector
            tracked_objects: From SimpleTracker
            signal_state: 'red', 'green', 'yellow', or None

        Returns:
            List of violation dicts
        """
        violations = []

        # Check each vehicle for violations
        for v_det in vehicle_detections:
            v_type = v_det.get("vehicle_type", "")
            v_bbox = v_det.get("bbox", [])
            v_id = str(v_det.get("track_id", ""))

            # ── Helmet Violation (two-wheelers) ──
            if v_type in TWO_WHEELER_TYPES and helmet_detections:
                result = self.detect_helmet_violation(
                    v_det, people_detections, helmet_detections
                )
                if result.violation:
                    violations.append(result.to_dict())

            # ── Triple Riding (two-wheelers) ──
            if v_type in TWO_WHEELER_TYPES:
                result = self.detect_triple_riding(
                    v_det, people_detections
                )
                if result.violation:
                    violations.append(result.to_dict())

            # ── Seatbelt Violation (four-wheelers) ──
            if v_type in FOUR_WHEELER_TYPES and seatbelt_detections:
                result = self.detect_seatbelt_violation(
                    v_det, people_detections, seatbelt_detections
                )
                if result.violation:
                    violations.append(result.to_dict())

        # ── Trajectory-based violations (require tracker) ──
        if tracked_objects:
            for track in tracked_objects:
                # Wrong-side driving
                if self.allowed_direction is not None:
                    result = self.detect_wrong_side(track)
                    if result.violation:
                        violations.append(result.to_dict())

                # Stop-line violation
                if self.stop_line_y is not None and signal_state == "red":
                    result = self.detect_stop_line(track, signal_state)
                    if result.violation:
                        violations.append(result.to_dict())

                # Red-light violation
                if signal_state == "red":
                    result = self.detect_red_light(track, signal_state)
                    if result.violation:
                        violations.append(result.to_dict())

                # Illegal parking
                if self.restricted_zones:
                    result = self.detect_illegal_parking(track)
                    if result.violation:
                        violations.append(result.to_dict())

        return violations

    def detect_helmet_violation(
        self,
        vehicle_detection: dict,
        people_detections: list,
        helmet_detections: list,
    ) -> ViolationResult:
        """
        Helmet violation logic:
        Bike detected + Rider detected + No helmet detected → Violation
        """
        now = datetime.now(timezone.utc).isoformat()
        v_bbox = vehicle_detection.get("bbox", [])
        v_type = vehicle_detection.get("vehicle_type", "motorcycle")

        # Find riders on this vehicle
        riders = self._get_overlapping_persons(people_detections, v_bbox)

        # Check for no_helmet detections overlapping with vehicle area
        no_helmets = [h for h in helmet_detections
                      if not h.get("has_helmet", True) and self._bbox_overlap(h["bbox"], v_bbox) > 0.05]

        if not riders and not no_helmets:
            return ViolationResult(
                violation=False, type=ViolationType.HELMET_VIOLATION,
                confidence=0.0, reason="No riders or no_helmet detections found", timestamp=now
            )

        # Also check: if riders detected but NO helmet detections at all in the area
        helmets_in_area = [h for h in helmet_detections if self._bbox_overlap(h["bbox"], v_bbox) > 0.05]
        helmets_found = [h for h in helmets_in_area if h.get("has_helmet", False)]

        if no_helmets or (riders and not helmets_found):
            confidence = max(
                (h.get("confidence", 0.5) for h in no_helmets),
                default=0.6
            )
            confidence = min(confidence * 0.9 + vehicle_detection.get("confidence", 0) * 0.1, 1.0)

            return ViolationResult(
                violation=True,
                type=ViolationType.HELMET_VIOLATION,
                confidence=round(confidence, 4),
                reason=f"Rider on {v_type} detected without helmet. {len(no_helmets)} no-helmet detection(s).",
                timestamp=now,
                vehicle_type=v_type,
                severity=VIOLATION_SEVERITY[ViolationType.HELMET_VIOLATION],
                fine_amount=VIOLATION_FINES[ViolationType.HELMET_VIOLATION],
                bbox=v_bbox,
                rider_count=len(riders),
            )

        return ViolationResult(
            violation=False, type=ViolationType.HELMET_VIOLATION,
            confidence=0.0, reason="Helmet detected on riders", timestamp=now
        )

    def detect_triple_riding(
        self,
        vehicle_detection: dict,
        people_detections: list,
    ) -> ViolationResult:
        """
        Triple riding logic:
        Bike detected + Rider count > 2 → Violation
        """
        now = datetime.now(timezone.utc).isoformat()
        v_bbox = vehicle_detection.get("bbox", [])
        v_type = vehicle_detection.get("vehicle_type", "motorcycle")

        riders = self._get_overlapping_persons(people_detections, v_bbox)
        rider_count = len(riders)

        if rider_count > TRIPLE_RIDING_THRESHOLD:
            avg_conf = np.mean([r.get("confidence", 0.5) for r in riders]) if riders else 0.5
            confidence = min(avg_conf * 0.8 + vehicle_detection.get("confidence", 0) * 0.2, 1.0)

            return ViolationResult(
                violation=True,
                type=ViolationType.TRIPLE_RIDING,
                confidence=round(confidence, 4),
                reason=f"{rider_count} riders detected on {v_type} (max allowed: {TRIPLE_RIDING_THRESHOLD})",
                timestamp=now,
                vehicle_type=v_type,
                severity=VIOLATION_SEVERITY[ViolationType.TRIPLE_RIDING],
                fine_amount=VIOLATION_FINES[ViolationType.TRIPLE_RIDING],
                bbox=v_bbox,
                rider_count=rider_count,
            )

        return ViolationResult(
            violation=False, type=ViolationType.TRIPLE_RIDING,
            confidence=0.0, reason=f"Only {rider_count} rider(s) detected", timestamp=now
        )

    def detect_seatbelt_violation(
        self,
        vehicle_detection: dict,
        people_detections: list,
        seatbelt_detections: list,
    ) -> ViolationResult:
        """
        Seatbelt violation logic:
        Car detected + Driver detected + No seatbelt detected → Violation
        """
        now = datetime.now(timezone.utc).isoformat()
        v_bbox = vehicle_detection.get("bbox", [])
        v_type = vehicle_detection.get("vehicle_type", "car")

        # Find people in the vehicle area
        occupants = self._get_overlapping_persons(people_detections, v_bbox)

        # Check for valid no_seatbelt detections (filter out people standing outside the car)
        valid_no_seatbelts = []
        for s in seatbelt_detections:
            if s.get("has_seatbelt", True):
                continue
                
            s_bbox = s["bbox"]
            if self._bbox_overlap(s_bbox, v_bbox) <= 0.05:
                continue
                
            # Is this no_seatbelt detection on a person standing OUTSIDE the car?
            is_outside_person = False
            for p in people_detections:
                if not p.get("is_person", False) and not p.get("is_rider", False):
                    continue
                p_bbox = p["bbox"]
                if self._bbox_overlap(s_bbox, p_bbox) > 0.3:
                    # Check how much of the person is inside the vehicle
                    inter_area = self._bbox_intersection_area(p_bbox, v_bbox)
                    p_area = max((p_bbox[2] - p_bbox[0]) * (p_bbox[3] - p_bbox[1]), 1)
                    if (inter_area / p_area) < 0.6:
                        # Person is less than 60% inside the vehicle (likely standing outside)
                        is_outside_person = True
                        break
                        
            if not is_outside_person:
                valid_no_seatbelts.append(s)

        if not occupants and not valid_no_seatbelts:
            return ViolationResult(
                violation=False, type=ViolationType.SEATBELT_VIOLATION,
                confidence=0.0, reason="No valid occupants or no_seatbelt detections found", timestamp=now
            )

        if valid_no_seatbelts:
            confidence = max(s.get("confidence", 0.5) for s in valid_no_seatbelts)
            confidence = min(confidence * 0.85 + vehicle_detection.get("confidence", 0) * 0.15, 1.0)

            return ViolationResult(
                violation=True,
                type=ViolationType.SEATBELT_VIOLATION,
                confidence=round(confidence, 4),
                reason=f"Occupant in {v_type} detected without seatbelt",
                timestamp=now,
                vehicle_type=v_type,
                severity=VIOLATION_SEVERITY[ViolationType.SEATBELT_VIOLATION],
                fine_amount=VIOLATION_FINES[ViolationType.SEATBELT_VIOLATION],
                bbox=v_bbox,
            )

        return ViolationResult(
            violation=False, type=ViolationType.SEATBELT_VIOLATION,
            confidence=0.0, reason="Seatbelts detected", timestamp=now
        )

    def detect_wrong_side(self, tracked_object) -> ViolationResult:
        """
        Wrong-side driving logic:
        Vehicle trajectory direction ≠ Allowed lane direction → Violation
        """
        now = datetime.now(timezone.utc).isoformat()

        if len(tracked_object.positions) < 5:
            return ViolationResult(
                violation=False, type=ViolationType.WRONG_SIDE_DRIVING,
                confidence=0.0, reason="Insufficient trajectory data", timestamp=now
            )

        direction = tracked_object.direction_angle
        allowed = self.allowed_direction or 0

        angle_diff = abs(direction - allowed) % 360
        if angle_diff > 180:
            angle_diff = 360 - angle_diff

        if angle_diff > WRONG_SIDE_ANGLE_THRESHOLD:
            confidence = min(angle_diff / 180.0, 0.95)

            return ViolationResult(
                violation=True,
                type=ViolationType.WRONG_SIDE_DRIVING,
                confidence=round(confidence, 4),
                reason=f"Vehicle moving at {direction:.0f}° (allowed: {allowed:.0f}°, deviation: {angle_diff:.0f}°)",
                timestamp=now,
                vehicle_id=str(tracked_object.track_id),
                vehicle_type=tracked_object.class_name,
                severity=VIOLATION_SEVERITY[ViolationType.WRONG_SIDE_DRIVING],
                fine_amount=VIOLATION_FINES[ViolationType.WRONG_SIDE_DRIVING],
                bbox=tracked_object.bbox,
            )

        return ViolationResult(
            violation=False, type=ViolationType.WRONG_SIDE_DRIVING,
            confidence=0.0, reason="Vehicle in correct direction", timestamp=now
        )

    def detect_stop_line(self, tracked_object, signal_state: str) -> ViolationResult:
        """
        Stop-line violation logic:
        Vehicle crosses stop line while red signal active → Violation
        """
        now = datetime.now(timezone.utc).isoformat()

        if signal_state != "red" or self.stop_line_y is None:
            return ViolationResult(
                violation=False, type=ViolationType.STOP_LINE_VIOLATION,
                confidence=0.0, reason="Signal not red or no stop line configured", timestamp=now
            )

        if len(tracked_object.positions) < 2:
            return ViolationResult(
                violation=False, type=ViolationType.STOP_LINE_VIOLATION,
                confidence=0.0, reason="Insufficient data", timestamp=now
            )

        # Check if vehicle crossed the stop line
        prev_y = tracked_object.positions[-2][1]
        curr_y = tracked_object.positions[-1][1]

        crossed = (prev_y < self.stop_line_y <= curr_y) or (prev_y > self.stop_line_y >= curr_y)

        if crossed:
            return ViolationResult(
                violation=True,
                type=ViolationType.STOP_LINE_VIOLATION,
                confidence=0.85,
                reason="Vehicle crossed stop line during red signal",
                timestamp=now,
                vehicle_id=str(tracked_object.track_id),
                vehicle_type=tracked_object.class_name,
                severity=VIOLATION_SEVERITY[ViolationType.STOP_LINE_VIOLATION],
                fine_amount=VIOLATION_FINES[ViolationType.STOP_LINE_VIOLATION],
                bbox=tracked_object.bbox,
            )

        return ViolationResult(
            violation=False, type=ViolationType.STOP_LINE_VIOLATION,
            confidence=0.0, reason="No stop line crossing", timestamp=now
        )

    def detect_red_light(self, tracked_object, signal_state: str) -> ViolationResult:
        """
        Red-light violation:
        Traffic signal = RED AND Vehicle enters intersection → Violation
        """
        now = datetime.now(timezone.utc).isoformat()

        if signal_state != "red":
            return ViolationResult(
                violation=False, type=ViolationType.RED_LIGHT_VIOLATION,
                confidence=0.0, reason="Signal not red", timestamp=now
            )

        # Check if vehicle is moving through intersection during red
        if self.stop_line_y and len(tracked_object.positions) >= 3:
            positions_past_line = [p for p in tracked_object.positions[-5:]
                                  if p[1] > self.stop_line_y + 50]  # 50px past stop line

            if len(positions_past_line) >= 2 and not tracked_object.is_stationary:
                speed = np.sqrt(tracked_object.velocity[0]**2 + tracked_object.velocity[1]**2)
                if speed > 5:  # Moving through intersection
                    return ViolationResult(
                        violation=True,
                        type=ViolationType.RED_LIGHT_VIOLATION,
                        confidence=0.90,
                        reason="Vehicle running red light through intersection",
                        timestamp=now,
                        vehicle_id=str(tracked_object.track_id),
                        vehicle_type=tracked_object.class_name,
                        severity=VIOLATION_SEVERITY[ViolationType.RED_LIGHT_VIOLATION],
                        fine_amount=VIOLATION_FINES[ViolationType.RED_LIGHT_VIOLATION],
                        bbox=tracked_object.bbox,
                    )

        return ViolationResult(
            violation=False, type=ViolationType.RED_LIGHT_VIOLATION,
            confidence=0.0, reason="No red light violation", timestamp=now
        )

    def detect_illegal_parking(self, tracked_object) -> ViolationResult:
        """
        Illegal parking logic:
        Vehicle stationary in restricted zone for threshold duration → Violation
        """
        now = datetime.now(timezone.utc).isoformat()

        if not tracked_object.is_stationary:
            return ViolationResult(
                violation=False, type=ViolationType.ILLEGAL_PARKING,
                confidence=0.0, reason="Vehicle is moving", timestamp=now
            )

        if tracked_object.duration < ILLEGAL_PARKING_DURATION_SEC:
            return ViolationResult(
                violation=False, type=ViolationType.ILLEGAL_PARKING,
                confidence=0.0,
                reason=f"Stationary for {tracked_object.duration:.0f}s (threshold: {ILLEGAL_PARKING_DURATION_SEC}s)",
                timestamp=now
            )

        # Check if in restricted zone
        center = tracked_object.center
        in_restricted = False
        for zone in self.restricted_zones:
            zx1, zy1, zx2, zy2 = zone
            if zx1 <= center[0] <= zx2 and zy1 <= center[1] <= zy2:
                in_restricted = True
                break

        if in_restricted:
            confidence = min(tracked_object.duration / (ILLEGAL_PARKING_DURATION_SEC * 2), 0.95)
            return ViolationResult(
                violation=True,
                type=ViolationType.ILLEGAL_PARKING,
                confidence=round(confidence, 4),
                reason=f"Vehicle parked in restricted zone for {tracked_object.duration:.0f}s",
                timestamp=now,
                vehicle_id=str(tracked_object.track_id),
                vehicle_type=tracked_object.class_name,
                severity=VIOLATION_SEVERITY[ViolationType.ILLEGAL_PARKING],
                fine_amount=VIOLATION_FINES[ViolationType.ILLEGAL_PARKING],
                bbox=tracked_object.bbox,
            )

        return ViolationResult(
            violation=False, type=ViolationType.ILLEGAL_PARKING,
            confidence=0.0, reason="Not in restricted zone", timestamp=now
        )

    # ─── Helper Methods ───────────────────────────────────────

    def _get_overlapping_persons(self, people_detections, vehicle_bbox, min_overlap=0.15):
        """Get person detections that overlap with a vehicle bbox."""
        persons = []
        for det in people_detections:
            if not det.get("is_person", False) and not det.get("is_rider", False):
                continue
            overlap = self._bbox_overlap(det["bbox"], vehicle_bbox)
            if overlap > min_overlap:
                persons.append(det)
        return persons

    @staticmethod
    def _bbox_overlap(bbox_a, bbox_b) -> float:
        """Calculate overlap ratio (intersection / min_area) between two bboxes."""
        inter = ViolationDetector._bbox_intersection_area(bbox_a, bbox_b)
        if inter == 0.0:
            return 0.0

        area_a = max((bbox_a[2] - bbox_a[0]) * (bbox_a[3] - bbox_a[1]), 1)
        area_b = max((bbox_b[2] - bbox_b[0]) * (bbox_b[3] - bbox_b[1]), 1)

        return inter / min(area_a, area_b)
        
    @staticmethod
    def _bbox_intersection_area(bbox_a, bbox_b) -> float:
        """Calculate the raw intersection area between two bboxes."""
        x1 = max(bbox_a[0], bbox_b[0])
        y1 = max(bbox_a[1], bbox_b[1])
        x2 = min(bbox_a[2], bbox_b[2])
        y2 = min(bbox_a[3], bbox_b[3])

        if x1 >= x2 or y1 >= y2:
            return 0.0

        return float((x2 - x1) * (y2 - y1))
