"""
TrafficVision AI — People Detector
Wraps the traffic-people-detection YOLO11n model.
Handles canonical class deduplication for the 53-class model.
"""
import numpy as np
from ultralytics import YOLO
from backend.config import (
    PEOPLE_MODEL_PATH, PEOPLE_CONF_THRESHOLD,
    PEOPLE_CANONICAL_MAP, PERSON_CLASSES, RIDER_CLASSES,
    YOLO_IMG_SIZE, YOLO_DEVICE, YOLO_MAX_DET
)


class PeopleDetector:
    """
    Detects people/pedestrians using the custom YOLO11n model (53 classes).
    Applies canonical class deduplication at inference time.
    """

    def __init__(self, model_path: str = None, conf_threshold: float = None):
        self.model_path = model_path or PEOPLE_MODEL_PATH
        self.conf_threshold = conf_threshold or PEOPLE_CONF_THRESHOLD
        self.model = None
        self.loaded = False

    def load(self):
        """Load the YOLO model."""
        try:
            self.model = YOLO(self.model_path)
            self.loaded = True
            print(f"[PeopleDetector] Loaded model from {self.model_path}")
            print(f"[PeopleDetector] Raw class count: {len(self.model.names)}")
        except Exception as e:
            print(f"[PeopleDetector] Failed to load model: {e}")
            self.loaded = False

    def detect(self, image: np.ndarray, filter_persons_only: bool = False) -> list[dict]:
        """
        Run people detection on an image.

        Args:
            image: BGR numpy array
            filter_persons_only: If True, only return person/pedestrian/cyclist

        Returns:
            List of detection dicts with keys:
                - bbox: [x1, y1, x2, y2]
                - confidence: float
                - class_id: int
                - raw_class: str (original model class name)
                - canonical_class: str (deduplicated canonical name)
                - is_person: bool
                - is_rider: bool
                - crop: np.ndarray
        """
        if not self.loaded:
            self.load()

        if not self.loaded:
            return []

        results = self.model(
            image,
            conf=self.conf_threshold,
            imgsz=YOLO_IMG_SIZE,
            device=YOLO_DEVICE,
            max_det=YOLO_MAX_DET,
            verbose=False
        )

        detections = []
        for r in results:
            boxes = r.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
                conf = float(box.conf[0].cpu().numpy())
                cls_id = int(box.cls[0].cpu().numpy())
                raw_class = self.model.names.get(cls_id, str(cls_id))

                # Apply canonical mapping
                canonical = PEOPLE_CANONICAL_MAP.get(raw_class, raw_class)

                # Skip ignored classes
                if canonical == "ignore":
                    continue

                is_person = canonical in PERSON_CLASSES
                is_rider = canonical in RIDER_CLASSES

                if filter_persons_only and not is_person:
                    continue

                # Extract crop
                h, w = image.shape[:2]
                cx1, cy1 = max(0, x1), max(0, y1)
                cx2, cy2 = min(w, x2), min(h, y2)
                crop = image[cy1:cy2, cx1:cx2].copy()

                detections.append({
                    "bbox": [int(x1), int(y1), int(x2), int(y2)],
                    "confidence": round(conf, 4),
                    "class_id": cls_id,
                    "raw_class": raw_class,
                    "canonical_class": canonical,
                    "is_person": is_person,
                    "is_rider": is_rider,
                    "crop": crop,
                })

        detections.sort(key=lambda d: d["confidence"], reverse=True)
        return detections

    def count_persons_in_region(self, detections: list[dict], region_bbox: list[int]) -> int:
        """Count how many person detections overlap with a given region (e.g., a vehicle bbox)."""
        rx1, ry1, rx2, ry2 = region_bbox
        count = 0
        for det in detections:
            if not det["is_person"]:
                continue
            dx1, dy1, dx2, dy2 = det["bbox"]
            # Check overlap (center of person inside region)
            cx = (dx1 + dx2) / 2
            cy = (dy1 + dy2) / 2
            if rx1 <= cx <= rx2 and ry1 <= cy <= ry2:
                count += 1
        return count

    def get_riders_on_vehicle(self, person_detections: list[dict], vehicle_bbox: list[int],
                               iou_threshold: float = 0.1) -> list[dict]:
        """Get all rider detections that overlap with a vehicle bounding box."""
        vx1, vy1, vx2, vy2 = vehicle_bbox
        riders = []
        for det in person_detections:
            if not det["is_rider"]:
                continue
            px1, py1, px2, py2 = det["bbox"]
            # Calculate IoU between person and vehicle
            inter_x1 = max(vx1, px1)
            inter_y1 = max(vy1, py1)
            inter_x2 = min(vx2, px2)
            inter_y2 = min(vy2, py2)

            if inter_x1 < inter_x2 and inter_y1 < inter_y2:
                inter_area = (inter_x2 - inter_x1) * (inter_y2 - inter_y1)
                person_area = (px2 - px1) * (py2 - py1)
                if person_area > 0 and inter_area / person_area > iou_threshold:
                    riders.append(det)
        return riders

    def health_check(self) -> dict:
        """Return model health status."""
        unique_canonical = set(PEOPLE_CANONICAL_MAP.values()) - {"ignore"}
        return {
            "name": "PeopleDetector",
            "loaded": self.loaded,
            "model_path": self.model_path,
            "raw_classes": len(self.model.names) if self.loaded else 0,
            "canonical_classes": list(unique_canonical),
            "confidence_threshold": self.conf_threshold,
        }
