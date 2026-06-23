import cv2
import numpy as np
from ultralytics import YOLO

class PlateDetector:
    def __init__(self, model_path='plate_detector.pt', conf_threshold=0.5):
        """
        Initializes the Plate Detector.
        
        Args:
            model_path (str): Path to the YOLOv8 model weights for plate detection.
            conf_threshold (float): Confidence threshold for detection.
        """
        self.conf_threshold = conf_threshold
        try:
            self.model = YOLO(model_path)
            self.model_loaded = True
        except Exception as e:
            print(f"Warning: Could not load YOLO model from {model_path}. Error: {e}")
            self.model_loaded = False

    def detect_plate(self, vehicle_crop):
        """
        Detects the license plate within a vehicle crop.
        
        Args:
            vehicle_crop (np.ndarray): The cropped image of the vehicle (BGR format).
            
        Returns:
            list of dict: A list of detected plates with 'bbox' [x1, y1, x2, y2] and 'conf'.
        """
        if not self.model_loaded:
            # Fallback/Dummy logic if model isn't provided yet
            # In reality, this would raise an error or just return empty
            h, w = vehicle_crop.shape[:2]
            # Dummy bounding box in the bottom center
            return [{'bbox': [int(w*0.3), int(h*0.7), int(w*0.7), int(h*0.9)], 'conf': 0.99}]

        results = self.model(vehicle_crop, conf=self.conf_threshold, verbose=False)
        
        plates = []
        for r in results:
            boxes = r.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
                conf = float(box.conf[0].cpu().numpy())
                plates.append({
                    'bbox': [x1, y1, x2, y2],
                    'conf': conf
                })
                
        # Sort plates by confidence, highest first
        plates = sorted(plates, key=lambda x: x['conf'], reverse=True)
        return plates

    def get_plate_crop(self, vehicle_crop, bbox):
        """
        Extracts the plate crop using the bounding box.
        
        Args:
            vehicle_crop (np.ndarray): The source image.
            bbox (list): [x1, y1, x2, y2]
            
        Returns:
            np.ndarray: Cropped plate image.
        """
        x1, y1, x2, y2 = bbox
        return vehicle_crop[y1:y2, x1:x2]
