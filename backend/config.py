"""
TrafficVision AI — Configuration
All model paths, thresholds, and system parameters.
"""
import os
from pathlib import Path

# ─── Base Paths ───────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent

# ─── Model Paths ──────────────────────────────────────────────
VEHICLE_MODEL_PATH = str(BASE_DIR / "traffic-vehicle-detection" / "weights" / "best.pt")
PEOPLE_MODEL_PATH = str(BASE_DIR / "traffic-people-detection" / "weights" / "best.pt")
HELMET_MODEL_PATH = str(BASE_DIR / "helmet-detection" / "helmet_best.pt")
SEATBELT_MODEL_PATH = str(BASE_DIR / "Seatbelt-detection" / "seatbelt_best.pt")

# ─── Confidence Thresholds ────────────────────────────────────
VEHICLE_CONF_THRESHOLD = 0.25
PEOPLE_CONF_THRESHOLD = 0.25
HELMET_CONF_THRESHOLD = 0.30
SEATBELT_CONF_THRESHOLD = 0.25
PLATE_CONF_THRESHOLD = 0.35

# ─── Vehicle Class Mapping (numeric names → semantic) ─────────
# The vehicle model was trained with numeric class names.
# Mapping inferred from instance counts + visual analysis.
VEHICLE_CLASS_MAP = {
    "0": "car",
    "1": "bus",
    "2": "truck",
    "3": "motorcycle",
    "4": "auto_rickshaw",
    "5": "van",
    "6": "bicycle",
    "7": "emergency_vehicle",
}

# Reverse map
VEHICLE_SEMANTIC_TO_ID = {v: k for k, v in VEHICLE_CLASS_MAP.items()}

# ─── People Model — Canonical Class Mapping ───────────────────
# The people model has 53 classes with massive duplication.
# We map all person-like classes to canonical labels.
PEOPLE_CANONICAL_MAP = {
    # Person variants → person
    "person": "person",
    "persons": "person",
    "people": "person",
    "Persona": "person",
    "Pessoa": "person",
    "berdiri": "person",       # Indonesian: standing
    "jatuh": "person",         # Indonesian: fallen
    "dianzhuan": "person",     # Chinese: turning
    "0": "person",             # Likely person from dataset merge
    "1": "person",
    "2": "person",
    # Pedestrian variants → pedestrian
    "Pedestrian": "pedestrian",
    "Pedestrians": "pedestrian",
    # Cyclist variants → cyclist
    "Cyclist": "cyclist",
    "cyclist": "cyclist",
    # Vehicle types (from COCO overlap)
    "Car": "car",
    "car": "car",
    "bus": "bus",
    "train": "train",
    "motorbike": "motorbike",
    "Bike": "motorbike",
    "Bicycle": "bicycle",
    "bicycle": "bicycle",
    # Body part detections (useful for violation logic)
    "face": "face",
    "head": "head",
    "helmet": "helmet",
    # Other traffic-relevant
    "Signboard": "signboard",
    "Stopper": "stopper",
    "bag": "bag",
    "handbag": "handbag",
    # Density indicators
    "high": "density_high",
    "medium": "density_medium",
    "low": "density_low",
    # Non-traffic (ignore in violation logic)
    "forklift": "forklift",
    "aeroplane": "ignore",
    "bird": "ignore",
    "boat": "ignore",
    "bottle": "ignore",
    "cat": "ignore",
    "chair": "ignore",
    "cow": "ignore",
    "diningtable": "ignore",
    "dog": "ignore",
    "horse": "ignore",
    "laptop": "ignore",
    "pottedplant": "ignore",
    "refrigerator": "ignore",
    "sheep": "ignore",
    "sofa": "ignore",
    "teddy bear": "ignore",
    "tv": "ignore",
    "tvmonitor": "ignore",
    "vase": "ignore",
}

# Classes that count as "person/rider" for violation detection
PERSON_CLASSES = {"person", "pedestrian", "cyclist"}
RIDER_CLASSES = {"person", "cyclist"}

# ─── Two-wheeler types (for helmet/triple-riding logic) ───────
TWO_WHEELER_TYPES = {"motorcycle", "bicycle"}
FOUR_WHEELER_TYPES = {"car", "bus", "truck", "van", "auto_rickshaw", "emergency_vehicle"}

# ─── Violation Parameters ─────────────────────────────────────
TRIPLE_RIDING_THRESHOLD = 2  # More than 2 riders = violation
ILLEGAL_PARKING_DURATION_SEC = 120  # 2 minutes stationary
WRONG_SIDE_ANGLE_THRESHOLD = 90  # Degrees deviation from allowed

# ─── Database ─────────────────────────────────────────────────
DATABASE_URL = f"sqlite:///{BACKEND_DIR / 'trafficvision.db'}"

# ─── Evidence ─────────────────────────────────────────────────
EVIDENCE_DIR = BACKEND_DIR / "evidence_store"
EVIDENCE_DIR.mkdir(exist_ok=True)

# ─── YOLO Inference Settings ─────────────────────────────────
YOLO_IMG_SIZE = 640
YOLO_DEVICE = "cpu"  # Change to "0" for GPU
YOLO_MAX_DET = 100

# ─── API Settings ─────────────────────────────────────────────
API_HOST = "0.0.0.0"
API_PORT = 8000
CORS_ORIGINS = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]
