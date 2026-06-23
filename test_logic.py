import numpy as np
import cv2
import traceback
from backend.violations.detector import ViolationDetector
from backend.processing.evidence import EvidenceGenerator

def test_evidence():
    image = np.zeros((1080, 1920, 3), dtype=np.uint8)
    image[:, :] = (100, 100, 100)

    vehicle_detections = [
        {"bbox": [100, 100, 400, 400], "vehicle_type": "motorcycle", "confidence": 0.9, "track_id": 1},
        {"bbox": [500, 500, 900, 900], "vehicle_type": "car", "confidence": 0.9, "track_id": 2}
    ]
    people_detections = [
        {"bbox": [150, 50, 300, 300], "canonical_class": "person", "confidence": 0.8, "is_person": True, "is_rider": True},
        {"bbox": [550, 550, 700, 700], "canonical_class": "person", "confidence": 0.8, "is_person": True}
    ]
    helmet_detections = [
        {"bbox": [160, 60, 220, 120], "has_helmet": False, "confidence": 0.85, "class_name": "no_helmet"}
    ]
    seatbelt_detections = [
        {"bbox": [560, 560, 650, 650], "has_seatbelt": False, "confidence": 0.85, "class_name": "no_seatbelt"}
    ]

    print("Running detector...")
    vd = ViolationDetector()
    try:
        violations = vd.detect_all_violations(
            vehicle_detections=vehicle_detections,
            people_detections=people_detections,
            helmet_detections=helmet_detections,
            seatbelt_detections=seatbelt_detections
        )
        print(f"Detected {len(violations)} violations.")
    except Exception as e:
        print("Crash in detector!")
        traceback.print_exc()
        return

    print("Generating evidence...")
    eg = EvidenceGenerator()
    for v in violations:
        try:
            ev = eg.generate_evidence_card(
                original_image=image,
                violation_data=v,
                vehicle_detections=vehicle_detections,
                people_detections=people_detections,
                helmet_detections=helmet_detections,
                seatbelt_detections=seatbelt_detections
            )
            print("Successfully generated evidence for", v["type"])
        except Exception as e:
            print("Crash in evidence generator for", v["type"])
            traceback.print_exc()

if __name__ == "__main__":
    test_evidence()
