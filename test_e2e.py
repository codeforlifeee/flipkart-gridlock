"""
TrafficVision AI — End-to-End Integration Test
Tests the full detection pipeline on a real traffic image.
"""
import sys
import os
import cv2
import json
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.models.model_manager import ModelManager
from backend.violations.detector import ViolationDetector
from backend.processing.preprocessor import ImagePreprocessor
from backend.processing.evidence import EvidenceGenerator

def run_e2e_test():
    print("=" * 60)
    print("  TrafficVision AI — End-to-End Test")
    print("=" * 60)

    # 1. Load models
    print("\n[1/6] Loading models...")
    t = time.time()
    mm = ModelManager()
    mm.load_all()
    print(f"  Models loaded in {time.time()-t:.2f}s")
    assert mm.all_loaded, "Not all models loaded!"

    # 2. Load test image (use one of the training batch images)
    print("\n[2/6] Loading test image...")
    test_img_path = "traffic-vehicle-detection/val_batch0_pred.jpg"
    image = cv2.imread(test_img_path)
    assert image is not None, f"Failed to load {test_img_path}"
    print(f"  Image loaded: {image.shape}")

    # 3. Preprocess
    print("\n[3/6] Preprocessing...")
    pp = ImagePreprocessor()
    processed = pp.preprocess(image)
    print(f"  Preprocessed: {processed.shape}")

    # 4. Run detections
    print("\n[4/6] Running detections...")

    t = time.time()
    vehicle_dets = mm.vehicle_detector.detect(processed)
    vt = time.time() - t
    print(f"  Vehicles: {len(vehicle_dets)} detections ({vt*1000:.0f}ms)")
    for d in vehicle_dets[:3]:
        print(f"    - {d['vehicle_type']} ({d['confidence']:.2f}) @ {d['bbox']}")

    t = time.time()
    people_dets = mm.people_detector.detect(processed, filter_persons_only=True)
    pt = time.time() - t
    print(f"  People: {len(people_dets)} detections ({pt*1000:.0f}ms)")
    for d in people_dets[:3]:
        print(f"    - {d['canonical_class']} ({d['confidence']:.2f})")

    t = time.time()
    helmet_dets = mm.helmet_detector.detect(processed)
    ht = time.time() - t
    print(f"  Helmet: {len(helmet_dets)} detections ({ht*1000:.0f}ms)")
    for d in helmet_dets[:3]:
        print(f"    - {d['class_name']} ({d['confidence']:.2f})")

    t = time.time()
    seatbelt_dets = mm.seatbelt_detector.detect(processed)
    st = time.time() - t
    print(f"  Seatbelt: {len(seatbelt_dets)} detections ({st*1000:.0f}ms)")
    for d in seatbelt_dets[:3]:
        print(f"    - {d['class_name']} ({d['confidence']:.2f})")

    # 5. Violation detection
    print("\n[5/6] Running violation engine...")
    vd = ViolationDetector()
    violations = vd.detect_all_violations(
        vehicle_detections=vehicle_dets,
        people_detections=people_dets,
        helmet_detections=helmet_dets,
        seatbelt_detections=seatbelt_dets,
    )
    print(f"  Violations found: {len(violations)}")
    for v in violations:
        print(f"    - {v['type']}: {v['reason']} ({v['confidence']:.2f})")

    # 6. Evidence generation
    print("\n[6/6] Generating evidence...")
    eg = EvidenceGenerator()
    if violations:
        evidence = eg.generate_evidence_card(
            original_image=image,
            violation_data=violations[0],
            vehicle_detections=vehicle_dets,
            people_detections=people_dets,
            helmet_detections=helmet_dets,
            seatbelt_detections=seatbelt_dets,
        )
        print(f"  Evidence card: {evidence['card_filename']}")
        print(f"  Annotated: {evidence['annotated_filename']}")
    else:
        # Generate evidence card for the analysis anyway
        evidence = eg.generate_evidence_card(
            original_image=image,
            violation_data={"type": "analysis_complete", "confidence": 1.0,
                           "reason": "No violations detected", "vehicle_type": "mixed"},
            vehicle_detections=vehicle_dets,
            people_detections=people_dets,
        )
        print(f"  Evidence card (no violations): {evidence['card_filename']}")

    # Summary
    total_time = vt + pt + ht + st
    print("\n" + "=" * 60)
    print(f"  TEST PASSED ✅")
    print(f"  Total inference: {total_time*1000:.0f}ms")
    print(f"  Vehicles: {len(vehicle_dets)}")
    print(f"  People: {len(people_dets)}")
    print(f"  Helmet dets: {len(helmet_dets)}")
    print(f"  Seatbelt dets: {len(seatbelt_dets)}")
    print(f"  Violations: {len(violations)}")
    print("=" * 60)

if __name__ == "__main__":
    run_e2e_test()
