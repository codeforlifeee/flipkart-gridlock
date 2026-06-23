"""
TrafficVision AI — Vehicle Detector
Wraps the traffic-vehicle-detection YOLO11n model.
"""
import numpy as np
from ultralytics import YOLO
from backend.config import (
    VEHICLE_MODEL_PATH, VEHICLE_CONF_THRESHOLD,
    VEHICLE_CLASS_MAP, YOLO_IMG_SIZE, YOLO_DEVICE, YOLO_MAX_DET
)


class VehicleDetector:
    """Detects vehicles using the custom YOLO11n model (8 classes)."""

    def __init__(self, model_path: str = None, conf_threshold: float = None):
        self.model_path = model_path or VEHICLE_MODEL_PATH
        self.conf_threshold = conf_threshold or VEHICLE_CONF_THRESHOLD
        self.model = None
        self.loaded = False

    def load(self):
        """Load the YOLO model."""
        try:
            self.model = YOLO(self.model_path)
            self.loaded = True
            print(f"[VehicleDetector] Loaded model from {self.model_path}")
            print(f"[VehicleDetector] Raw classes: {self.model.names}")
        except Exception as e:
            print(f"[VehicleDetector] Failed to load model: {e}")
            self.loaded = False

    def detect(self, image: np.ndarray) -> list[dict]:
        """
        Run vehicle detection on an image.

        Args:
            image: BGR numpy array

        Returns:
            List of detection dicts with keys:
                - bbox: [x1, y1, x2, y2]
                - confidence: float
                - class_id: int
                - class_name: str (raw model name)
                - vehicle_type: str (semantic mapped name)
                - crop: np.ndarray (vehicle crop)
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
                cls_name = self.model.names.get(cls_id, str(cls_id))

                # Map numeric class name to semantic type
                vehicle_type = VEHICLE_CLASS_MAP.get(cls_name, cls_name)

                # Extract crop
                h, w = image.shape[:2]
                cx1, cy1 = max(0, x1), max(0, y1)
                cx2, cy2 = min(w, x2), min(h, y2)
                crop = image[cy1:cy2, cx1:cx2].copy()

                detections.append({
                    "bbox": [int(x1), int(y1), int(x2), int(y2)],
                    "confidence": round(conf, 4),
                    "class_id": cls_id,
                    "class_name": cls_name,
                    "vehicle_type": vehicle_type,
                    "crop": crop,
                })

        # Sort by confidence descending
        detections.sort(key=lambda d: d["confidence"], reverse=True)
        return detections

    def health_check(self) -> dict:
        """Return model health status."""
        return {
            "name": "VehicleDetector",
            "loaded": self.loaded,
            "model_path": self.model_path,
            "classes": dict(VEHICLE_CLASS_MAP),
            "num_classes": len(VEHICLE_CLASS_MAP),
            "confidence_threshold": self.conf_threshold,
        }
