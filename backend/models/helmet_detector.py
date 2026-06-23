"""
TrafficVision AI — Helmet Detector
Wraps the helmet detection YOLO model.
Classes: {0: 'helmet', 1: 'no_helmet'}
"""
import numpy as np
from ultralytics import YOLO
from backend.config import (
    HELMET_MODEL_PATH, HELMET_CONF_THRESHOLD,
    YOLO_IMG_SIZE, YOLO_DEVICE, YOLO_MAX_DET
)


class HelmetDetector:
    """Detects helmet / no_helmet on rider crops or full images."""

    def __init__(self, model_path: str = None, conf_threshold: float = None):
        self.model_path = model_path or HELMET_MODEL_PATH
        self.conf_threshold = conf_threshold or HELMET_CONF_THRESHOLD
        self.model = None
        self.loaded = False

    def load(self):
        """Load the YOLO model."""
        try:
            self.model = YOLO(self.model_path)
            self.loaded = True
            print(f"[HelmetDetector] Loaded model from {self.model_path}")
            print(f"[HelmetDetector] Classes: {self.model.names}")
        except Exception as e:
            print(f"[HelmetDetector] Failed to load model: {e}")
            self.loaded = False

    def detect(self, image: np.ndarray) -> list[dict]:
        """
        Run helmet detection on an image or crop.

        Returns:
            List of dicts with:
                - bbox: [x1, y1, x2, y2]
                - confidence: float
                - class_name: 'helmet' or 'no_helmet'
                - has_helmet: bool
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

                detections.append({
                    "bbox": [int(x1), int(y1), int(x2), int(y2)],
                    "confidence": round(conf, 4),
                    "class_name": cls_name,
                    "has_helmet": cls_name == "helmet",
                })

        detections.sort(key=lambda d: d["confidence"], reverse=True)
        return detections

    def check_helmet_status(self, image: np.ndarray) -> dict:
        """
        Convenience method: checks if a helmet is present in the image.

        Returns:
            dict with:
                - helmet_detected: bool
                - no_helmet_detected: bool
                - helmet_count: int
                - no_helmet_count: int
                - max_confidence: float
                - detections: list
        """
        detections = self.detect(image)
        helmet_dets = [d for d in detections if d["has_helmet"]]
        no_helmet_dets = [d for d in detections if not d["has_helmet"]]

        return {
            "helmet_detected": len(helmet_dets) > 0,
            "no_helmet_detected": len(no_helmet_dets) > 0,
            "helmet_count": len(helmet_dets),
            "no_helmet_count": len(no_helmet_dets),
            "max_confidence": max((d["confidence"] for d in detections), default=0.0),
            "detections": detections,
        }

    def health_check(self) -> dict:
        return {
            "name": "HelmetDetector",
            "loaded": self.loaded,
            "model_path": self.model_path,
            "classes": {"0": "helmet", "1": "no_helmet"},
            "confidence_threshold": self.conf_threshold,
        }
