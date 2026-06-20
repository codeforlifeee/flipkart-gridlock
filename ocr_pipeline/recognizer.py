import easyocr
import numpy as np

class PlateRecognizer:
    def __init__(self, use_gpu=False):
        """
        Initializes the OCR Engine.
        Using EasyOCR for robust scene text recognition.
        
        Args:
            use_gpu (bool): Whether to use GPU for inference.
        """
        print("Initializing EasyOCR...")
        # 'en' represents English characters, which cover Indian license plates
        self.reader = easyocr.Reader(['en'], gpu=use_gpu)

    def recognize_text(self, image):
        """
        Extracts text from the provided license plate crop.
        
        Args:
            image (np.ndarray): Enhanced license plate image.
            
        Returns:
            list of dict: Detected text segments and their confidences.
        """
        # EasyOCR readtext returns a list of tuples: (bbox, text, prob)
        # We enforce alphanumeric characters typically found in license plates
        allowlist = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        
        results = self.reader.readtext(
            image, 
            allowlist=allowlist,
            paragraph=False,     # Don't combine lines aggressively, as we might have 2-line plates
            decoder='beamsearch' # Beamsearch generally provides better accuracy
        )
        
        extracted_data = []
        for (bbox, text, prob) in results:
            # Clean up the text by stripping whitespace and ensuring uppercase
            clean_text = text.strip().upper()
            if len(clean_text) > 0:
                extracted_data.append({
                    'text': clean_text,
                    'conf': prob
                })
                
        return extracted_data

    def get_full_plate_string(self, recognition_results):
        """
        Naively concatenates all recognized text blocks. 
        (More advanced fusion logic handles 2-line plates in the validator).
        
        Args:
            recognition_results (list of dict): Output from recognize_text.
            
        Returns:
            str: Concatenated text.
        """
        if not recognition_results:
            return ""
            
        # Join text pieces. In 2-line plates, EasyOCR usually reads top-to-bottom.
        full_text = "".join([item['text'] for item in recognition_results])
        return full_text
