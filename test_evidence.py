import cv2
import numpy as np
from backend.processing.evidence import EvidenceGenerator
import traceback

def test():
    try:
        eg = EvidenceGenerator()
        image = np.zeros((1080, 1920, 3), dtype=np.uint8)
        
        violation_data = {
            "type": "helmet_violation",
            "confidence": 0.95,
            "reason": "No helmet",
            "vehicle_type": "motorcycle",
            "plate_number": "KA01AB1234",
            "bbox": [100, 100, 300, 300]
        }
        
        vehicle_detections = [{"bbox": [100, 100, 300, 300], "vehicle_type": "motorcycle", "confidence": 0.9}]
        people_detections = [{"bbox": [150, 50, 250, 250], "canonical_class": "person", "confidence": 0.9}]
        helmet_detections = [{"bbox": [150, 50, 200, 100], "has_helmet": False, "confidence": 0.9}]
        seatbelt_detections = []
        
        res = eg.generate_evidence_card(
            original_image=image,
            violation_data=violation_data,
            vehicle_detections=vehicle_detections,
            people_detections=people_detections,
            helmet_detections=helmet_detections,
            seatbelt_detections=seatbelt_detections
        )
        print("Success!", res)
    except Exception as e:
        traceback.print_exc()

if __name__ == "__main__":
    test()
