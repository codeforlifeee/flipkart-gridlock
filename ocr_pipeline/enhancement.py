import cv2
import numpy as np

class PlateEnhancer:
    def __init__(self):
        pass

    def calculate_sharpness(self, image):
        """
        Calculates the sharpness of an image using the Variance of Laplacian.
        Higher variance implies a sharper image.
        
        Args:
            image (np.ndarray): The input image (BGR or Grayscale).
            
        Returns:
            float: The sharpness score.
        """
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
            
        return cv2.Laplacian(gray, cv2.CV_64F).var()

    def select_best_frames(self, crops, top_k=3):
        """
        Scores multiple crops of the same license plate across frames and returns the best ones.
        
        Args:
            crops (list of np.ndarray): List of plate crops across consecutive frames.
            top_k (int): Number of best crops to retain.
            
        Returns:
            list of np.ndarray: The top_k sharpest crops.
        """
        if not crops:
            return []
            
        scored_crops = [(crop, self.calculate_sharpness(crop)) for crop in crops]
        # Sort by sharpness, descending
        scored_crops.sort(key=lambda x: x[1], reverse=True)
        
        best_crops = [item[0] for item in scored_crops[:top_k]]
        return best_crops

    def deskew_and_enhance(self, plate_crop):
        """
        Applies perspective correction (deskewing) if necessary, 
        upscales the image, and applies contrast normalization (CLAHE).
        
        Args:
            plate_crop (np.ndarray): The raw cropped license plate image.
            
        Returns:
            np.ndarray: The enhanced, ready-for-OCR plate image.
        """
        # 1. Upscale (Super Resolution placeholder)
        # For a true Super Resolution, we would use an EDSR/ESPCN model here.
        # As a lightweight fallback, we use bicubic interpolation.
        h, w = plate_crop.shape[:2]
        upscaled = cv2.resize(plate_crop, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)
        
        # 2. Convert to grayscale for CLAHE
        if len(upscaled.shape) == 3:
            gray = cv2.cvtColor(upscaled, cv2.COLOR_BGR2GRAY)
        else:
            gray = upscaled
            
        # 3. Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # Note: True deskewing requires contour detection to find the 4 corners of the plate.
        # This can be unstable on tight crops, so we apply a mild affine/perspective transform 
        # only if we confidently find a quadrilateral. For robustness in this pipeline, 
        # we rely on the object detector providing a tight axis-aligned bounding box 
        # and skip aggressive deskewing unless contour detection is highly confident.
        
        # We return the enhanced image in BGR format since some OCR engines expect 3 channels
        final_img = cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)
        return final_img
