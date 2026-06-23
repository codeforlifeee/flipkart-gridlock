import cv2
import sys
import numpy as np
from ocr_pipeline.detector import PlateDetector
from ocr_pipeline.enhancement import PlateEnhancer
from ocr_pipeline.recognizer import PlateRecognizer
from ocr_pipeline.validator import PlateValidator

def main():
    if len(sys.argv) < 2:
        print("Usage: python test_ocr.py <path_to_vehicle_crop>")
        sys.exit(1)
        
    image_path = sys.argv[1]
    
    # 1. Load image
    print(f"Loading image from {image_path}...")
    vehicle_crop = cv2.imread(image_path)
    if vehicle_crop is None:
        print(f"Failed to load image: {image_path}")
        sys.exit(1)

    # Initialize pipeline modules
    print("Initializing OCR Pipeline Modules...")
    # NOTE: In a real scenario, you'd provide the path to your fine-tuned YOLO model.
    # Passing a dummy path means our fallback logic will trigger if the model isn't found.
    detector = PlateDetector(model_path='dummy_plate_model.pt', conf_threshold=0.5)
    enhancer = PlateEnhancer()
    recognizer = PlateRecognizer(use_gpu=False)
    validator = PlateValidator()
    
    # Simulate a stream of frames by just using the same image multiple times (for testing fusion)
    # In practice, you would pass cropped vehicles from consecutive video frames
    frame_sequence = [vehicle_crop, vehicle_crop, vehicle_crop]
    
    plate_crops_over_time = []
    
    for i, frame in enumerate(frame_sequence):
        # 2. Cascade Plate Detection
        plates = detector.detect_plate(frame)
        if not plates:
            print(f"Frame {i}: No plates detected.")
            continue
            
        # Assuming the highest confidence plate is the target
        best_plate_bbox = plates[0]['bbox']
        plate_crop = detector.get_plate_crop(frame, best_plate_bbox)
        plate_crops_over_time.append(plate_crop)
        
    if not plate_crops_over_time:
        print("No plate crops found across frames. Exiting.")
        sys.exit(0)

    # 3. Multi-Frame Temporal Fusion (Sharpness Scoring)
    # We select the top K sharpest frames to run OCR on.
    best_crops = enhancer.select_best_frames(plate_crops_over_time, top_k=2)
    
    candidate_reads = []
    
    for idx, raw_crop in enumerate(best_crops):
        # 4. Super Resolution and Deskew
        enhanced_crop = enhancer.deskew_and_enhance(raw_crop)
        
        # 5. OCR Recognition
        ocr_results = recognizer.recognize_text(enhanced_crop)
        raw_text = recognizer.get_full_plate_string(ocr_results)
        
        if raw_text:
            candidate_reads.append(raw_text)
            print(f"Read from sharp crop {idx+1}: {raw_text}")
            
    # 6. Fusion and Validation
    if candidate_reads:
        fused_plate = validator.fuse_multiple_reads(candidate_reads)
        is_valid = validator.is_valid_plate(fused_plate)
        
        print("\n--- FINAL RESULTS ---")
        print(f"Fused License Plate: {fused_plate}")
        print(f"Format Valid (Indian Standard/BH): {is_valid}")
    else:
        print("Failed to read text from the detected plates.")

if __name__ == "__main__":
    main()
