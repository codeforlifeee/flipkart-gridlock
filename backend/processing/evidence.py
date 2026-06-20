"""
TrafficVision AI — Evidence Generator
Creates professional annotated evidence cards for violations.
"""
import cv2
import numpy as np
import os
import uuid
from datetime import datetime, timezone
from backend.config import EVIDENCE_DIR


class EvidenceGenerator:
    """Generates annotated evidence images for traffic violations."""

    # Color scheme for violation types
    VIOLATION_COLORS = {
        "helmet_violation": (0, 0, 255),        # Red
        "seatbelt_violation": (0, 165, 255),     # Orange
        "triple_riding": (0, 255, 255),          # Yellow
        "wrong_side_driving": (255, 0, 255),     # Magenta
        "stop_line_violation": (255, 0, 0),      # Blue
        "red_light_violation": (0, 0, 200),      # Dark Red
        "illegal_parking": (128, 0, 128),        # Purple
    }

    VEHICLE_COLORS = {
        "car": (0, 255, 0),
        "bus": (255, 255, 0),
        "truck": (0, 255, 255),
        "motorcycle": (255, 0, 255),
        "auto_rickshaw": (255, 165, 0),
        "van": (128, 255, 0),
        "bicycle": (0, 128, 255),
        "emergency_vehicle": (0, 0, 255),
    }

    def __init__(self):
        os.makedirs(EVIDENCE_DIR, exist_ok=True)

    def generate_evidence_card(
        self,
        original_image: np.ndarray,
        violation_data: dict,
        vehicle_detections: list = None,
        people_detections: list = None,
        helmet_detections: list = None,
        seatbelt_detections: list = None,
    ) -> dict:
        """
        Generate a professional evidence card.

        Args:
            original_image: Original traffic image (BGR)
            violation_data: Dict with violation info
            vehicle_detections: List of vehicle detection dicts
            people_detections: List of people detection dicts
            helmet_detections: List of helmet detection dicts
            seatbelt_detections: List of seatbelt detection dicts

        Returns:
            dict with evidence info and file paths
        """
        evidence_id = str(uuid.uuid4())[:12]
        timestamp = datetime.now(timezone.utc)
        ts_str = timestamp.strftime("%Y%m%d_%H%M%S")

        # Create annotated image
        annotated = original_image.copy()

        # Draw vehicle bounding boxes
        if vehicle_detections:
            for det in vehicle_detections:
                color = self.VEHICLE_COLORS.get(det.get("vehicle_type", ""), (0, 255, 0))
                self._draw_bbox(annotated, det["bbox"], det.get("vehicle_type", "vehicle"),
                              det.get("confidence", 0), color)

        # Draw people bounding boxes
        if people_detections:
            for det in people_detections:
                self._draw_bbox(annotated, det["bbox"],
                              det.get("canonical_class", "person"),
                              det.get("confidence", 0), (255, 255, 255))

        # Draw helmet detections
        if helmet_detections:
            for det in helmet_detections:
                color = (0, 255, 0) if det.get("has_helmet") else (0, 0, 255)
                label = "HELMET" if det.get("has_helmet") else "NO HELMET"
                self._draw_bbox(annotated, det["bbox"], label, det.get("confidence", 0), color, thickness=3)

        # Draw seatbelt detections
        if seatbelt_detections:
            for det in seatbelt_detections:
                color = (0, 255, 0) if det.get("has_seatbelt") else (0, 0, 255)
                label = "SEATBELT" if det.get("has_seatbelt") else "NO SEATBELT"
                self._draw_bbox(annotated, det["bbox"], label, det.get("confidence", 0), color, thickness=3)

        # Create evidence card layout
        card = self._create_card_layout(
            annotated, violation_data, evidence_id, timestamp
        )

        # Save files
        orig_filename = f"orig_{evidence_id}_{ts_str}.jpg"
        annot_filename = f"annot_{evidence_id}_{ts_str}.jpg"
        card_filename = f"card_{evidence_id}_{ts_str}.jpg"

        orig_path = os.path.join(EVIDENCE_DIR, orig_filename)
        annot_path = os.path.join(EVIDENCE_DIR, annot_filename)
        card_path = os.path.join(EVIDENCE_DIR, card_filename)

        cv2.imwrite(orig_path, original_image)
        cv2.imwrite(annot_path, annotated)
        cv2.imwrite(card_path, card)

        return {
            "evidence_id": evidence_id,
            "timestamp": timestamp.isoformat(),
            "original_image_path": orig_path,
            "annotated_image_path": annot_path,
            "card_image_path": card_path,
            "original_filename": orig_filename,
            "annotated_filename": annot_filename,
            "card_filename": card_filename,
            "violation_data": violation_data,
        }

    def _draw_bbox(self, image, bbox, label, confidence, color, thickness=2):
        """Draw a bounding box with label on the image."""
        x1, y1, x2, y2 = bbox
        cv2.rectangle(image, (x1, y1), (x2, y2), color, thickness)

        text = f"{label} {confidence:.2f}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        text_thickness = 1

        (tw, th), _ = cv2.getTextSize(text, font, font_scale, text_thickness)

        # Background rectangle for text
        cv2.rectangle(image, (x1, y1 - th - 8), (x1 + tw + 4, y1), color, -1)
        cv2.putText(image, text, (x1 + 2, y1 - 4), font, font_scale,
                   (255, 255, 255), text_thickness, cv2.LINE_AA)

    def _create_card_layout(self, annotated_image, violation_data, evidence_id, timestamp):
        """Create a professional evidence card with image and metadata."""
        h, w = annotated_image.shape[:2]

        # Card dimensions
        card_h = max(h + 200, 800)
        card_w = max(w, 600)

        card = np.zeros((card_h, card_w, 3), dtype=np.uint8)
        card[:] = (30, 30, 35)  # Dark background

        # Header bar
        cv2.rectangle(card, (0, 0), (card_w, 60), (0, 100, 200), -1)
        cv2.putText(card, "TRAFFICVISION AI — VIOLATION EVIDENCE",
                   (15, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Place annotated image
        y_offset = 70
        img_h = min(h, card_h - 280)
        img_w = int(w * (img_h / h))
        resized = cv2.resize(annotated_image, (img_w, img_h))
        x_start = (card_w - img_w) // 2
        card[y_offset:y_offset + img_h, x_start:x_start + img_w] = resized

        # Info panel
        info_y = y_offset + img_h + 20
        font = cv2.FONT_HERSHEY_SIMPLEX

        violation_type = violation_data.get("type", "Unknown")
        vcolor = self.VIOLATION_COLORS.get(violation_type, (0, 0, 255))

        # Violation type banner
        cv2.rectangle(card, (10, info_y), (card_w - 10, info_y + 35), vcolor, -1)
        cv2.putText(card, f"VIOLATION: {violation_type.upper().replace('_', ' ')}",
                   (20, info_y + 25), font, 0.65, (255, 255, 255), 2)

        info_y += 50
        details = [
            f"Evidence ID: {evidence_id}",
            f"Timestamp: {timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}",
            f"Confidence: {violation_data.get('confidence', 0):.1%}",
            f"Vehicle: {violation_data.get('vehicle_type', 'N/A')}",
            f"Plate: {violation_data.get('plate_number', 'N/A')}",
            f"Reason: {violation_data.get('reason', 'N/A')}",
        ]

        for i, line in enumerate(details):
            y = info_y + i * 22
            if y + 22 > card_h:
                break
            cv2.putText(card, line, (20, y), font, 0.45, (200, 200, 200), 1, cv2.LINE_AA)

        # Footer
        cv2.rectangle(card, (0, card_h - 25), (card_w, card_h), (50, 50, 55), -1)
        cv2.putText(card, "Generated by TrafficVision AI | Automated Traffic Violation Detection System",
                   (10, card_h - 8), font, 0.32, (120, 120, 120), 1)

        return card
