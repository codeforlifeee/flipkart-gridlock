"""
TrafficVision AI — Seatbelt Detector
Wraps the seatbelt detection YOLO model.
Classes: {0: 'seatbelt', 1: 'no_seatbelt'}
"""
import numpy as np
from ultralytics import YOLO
from backend.config import (
    SEATBELT_MODEL_PATH, SEATBELT_CONF_THRESHOLD,
    YOLO_IMG_SIZE, YOLO_DEVICE, YOLO_MAX_DET
)


class SeatbeltDetector:
    """Detects seatbelt / no_seatbelt on driver crops or full images."""

    def __init__(self, model_path: str = None, conf_threshold: float = None):
        self.model_path = model_path or SEATBELT_MODEL_PATH
        self.conf_threshold = conf_threshold or SEATBELT_CONF_THRESHOLD
        self.model = None
        self.loaded = False

    def load(self):
        """Load the YOLO model."""
        try:
            self.model = YOLO(self.model_path)
            self.loaded = True
            print(f"[SeatbeltDetector] Loaded model from {self.model_path}")
            print(f"[SeatbeltDetector] Classes: {self.model.names}")
        except Exception as e:
            print(f"[SeatbeltDetector] Failed to load model: {e}")
            self.loaded = False

    def detect(self, image: np.ndarray) -> list[dict]:
        """
        Run seatbelt detection on an image or crop.

        Returns:
            List of dicts with:
                - bbox: [x1, y1, x2, y2]
                - confidence: float
                - class_name: 'seatbelt' or 'no_seatbelt'
                - has_seatbelt: bool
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
                    "has_seatbelt": cls_name == "seatbelt",
                })

        detections.sort(key=lambda d: d["confidence"], reverse=True)
        return detections

    def check_seatbelt_status(self, image: np.ndarray) -> dict:
        """
        Convenience method: checks seatbelt presence in image.

        Returns:
            dict with seatbelt status info
        """
        detections = self.detect(image)
        seatbelt_dets = [d for d in detections if d["has_seatbelt"]]
        no_seatbelt_dets = [d for d in detections if not d["has_seatbelt"]]

        return {
            "seatbelt_detected": len(seatbelt_dets) > 0,
            "no_seatbelt_detected": len(no_seatbelt_dets) > 0,
            "seatbelt_count": len(seatbelt_dets),
            "no_seatbelt_count": len(no_seatbelt_dets),
            "max_confidence": max((d["confidence"] for d in detections), default=0.0),
            "detections": detections,
        }

    def health_check(self) -> dict:
        return {
            "name": "SeatbeltDetector",
            "loaded": self.loaded,
            "model_path": self.model_path,
            "classes": {"0": "seatbelt", "1": "no_seatbelt"},
            "confidence_threshold": self.conf_threshold,
        }
