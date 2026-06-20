"""
TrafficVision AI — Image Preprocessor
Handles image enhancement for robust detection under various conditions.
"""
import cv2
import numpy as np


class ImagePreprocessor:
    """
    Applies preprocessing pipeline for traffic images:
    - Brightness normalization
    - CLAHE contrast enhancement
    - Low-light handling
    - Rain/shadow robustness
    - Motion blur mitigation
    """

    def __init__(self):
        self.clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """Full preprocessing pipeline."""
        if image is None or image.size == 0:
            return image

        # 1. Brightness normalization
        img = self._normalize_brightness(image)

        # 2. Contrast enhancement (CLAHE)
        img = self._apply_clahe(img)

        # 3. Low-light boost if needed
        if self._is_low_light(img):
            img = self._boost_low_light(img)

        # 4. Denoise (helps with rain/shadow)
        img = self._denoise(img)

        return img

    def _normalize_brightness(self, image: np.ndarray) -> np.ndarray:
        """Normalize brightness to target mean."""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)

        mean_brightness = np.mean(v)
        target_brightness = 130

        if mean_brightness < 50 or mean_brightness > 200:
            factor = target_brightness / max(mean_brightness, 1)
            factor = np.clip(factor, 0.5, 2.5)
            v = np.clip(v * factor, 0, 255).astype(np.uint8)
            hsv = cv2.merge([h, s, v])
            return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

        return image

    def _apply_clahe(self, image: np.ndarray) -> np.ndarray:
        """Apply CLAHE to the luminance channel."""
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l_enhanced = self.clahe.apply(l)
        lab_enhanced = cv2.merge([l_enhanced, a, b])
        return cv2.cvtColor(lab_enhanced, cv2.COLOR_LAB2BGR)

    def _is_low_light(self, image: np.ndarray) -> bool:
        """Check if image is low-light."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return np.mean(gray) < 70

    def _boost_low_light(self, image: np.ndarray) -> np.ndarray:
        """Gamma correction for low-light images."""
        gamma = 1.8
        inv_gamma = 1.0 / gamma
        table = np.array([((i / 255.0) ** inv_gamma) * 255
                          for i in np.arange(0, 256)]).astype("uint8")
        return cv2.LUT(image, table)

    def _denoise(self, image: np.ndarray) -> np.ndarray:
        """Light denoising for rain/shadow artifacts."""
        return cv2.fastNlMeansDenoisingColored(image, None, 5, 5, 7, 21)

    def detect_motion_blur(self, image: np.ndarray) -> float:
        """Estimate motion blur level (lower = more blur)."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.Laplacian(gray, cv2.CV_64F).var()

    def sharpen(self, image: np.ndarray) -> np.ndarray:
        """Apply unsharp masking for motion blur."""
        gaussian = cv2.GaussianBlur(image, (0, 0), 3)
        return cv2.addWeighted(image, 1.5, gaussian, -0.5, 0)
