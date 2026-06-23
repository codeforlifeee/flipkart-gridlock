import re
from collections import Counter

class PlateValidator:
    def __init__(self):
        # Common OCR character confusions dictionary
        self.correction_dict = {
            '0': 'O', 'O': '0',
            '1': 'I', 'I': '1',
            '8': 'B', 'B': '8',
            '5': 'S', 'S': '5',
            'Z': '2', '2': 'Z'
        }
        
        # Valid Indian state codes
        self.valid_state_codes = [
            "AP", "AR", "AS", "BR", "CG", "GA", "GJ", "HR", "HP", "JH", 
            "KA", "KL", "MP", "MH", "MN", "ML", "MZ", "NL", "OD", "PB", 
            "RJ", "SK", "TN", "TG", "TR", "UP", "UK", "WB", "AN", "CH", 
            "DN", "DD", "DL", "JK", "LA", "LD", "PY", "BH"
        ]

    def _apply_heuristic_correction(self, text, index, expected_type):
        """
        Applies character correction based on expected type ('letter' or 'number').
        """
        char = text[index]
        if expected_type == 'letter' and char.isdigit():
            return self.correction_dict.get(char, char)
        elif expected_type == 'number' and char.isalpha():
            return self.correction_dict.get(char, char)
        return char

    def correct_format(self, text):
        """
        Attempts to correct a 10-character string into the standard Indian format:
        SS DD LL NNNN (State, District, Letters, Numbers)
        e.g., KA 01 AB 1234
        """
        if len(text) < 9 or len(text) > 11:
            return text # Leave as is if it's too short or long to be cleanly mapped
            
        # Standardize to 10 chars for simplicity in this baseline heuristic if possible
        # We assume standard 10 char plate: 0-1 (State), 2-3 (RTO), 4-5 (Series), 6-9 (Number)
        if len(text) == 10:
            corrected = list(text)
            # Positions 0,1 should be letters
            corrected[0] = self._apply_heuristic_correction(text, 0, 'letter')
            corrected[1] = self._apply_heuristic_correction(text, 1, 'letter')
            # Positions 2,3 should be numbers
            corrected[2] = self._apply_heuristic_correction(text, 2, 'number')
            corrected[3] = self._apply_heuristic_correction(text, 3, 'number')
            # Positions 4,5 should be letters
            corrected[4] = self._apply_heuristic_correction(text, 4, 'letter')
            corrected[5] = self._apply_heuristic_correction(text, 5, 'letter')
            # Positions 6-9 should be numbers
            for i in range(6, 10):
                corrected[i] = self._apply_heuristic_correction(text, i, 'number')
            return "".join(corrected)
            
        return text

    def is_valid_plate(self, text):
        """
        Validates the license plate against standard Indian formats using regex.
        Supports standard (KA01AB1234) and BH series (21BH1234A).
        """
        # Strip all whitespace
        text = text.replace(" ", "")
        
        if len(text) < 8:
            return False
            
        state_code = text[:2]
        if state_code not in self.valid_state_codes and "BH" not in text:
            # Maybe the first character is slightly off, but if it doesn't match standard state codes, flag it
            pass

        # Regex for standard plate: 2 letters, 1-2 numbers, 1-3 letters, 4 numbers
        # e.g., MH 12 AB 1234, DL 1 CAC 1234
        standard_pattern = r'^[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{4}$'
        
        # Regex for BH series: 2 numbers (year), BH, 4 numbers, 1-2 letters
        # e.g., 21 BH 1234 AA
        bh_pattern = r'^[0-9]{2}BH[0-9]{4}[A-Z]{1,2}$'

        if re.match(standard_pattern, text) or re.match(bh_pattern, text):
            return True
            
        return False

    def fuse_multiple_reads(self, plate_reads):
        """
        Takes a list of string reads across multiple frames and performs majority voting.
        
        Args:
            plate_reads (list of str): OCR outputs from multiple frames.
            
        Returns:
            str: The fused license plate string.
        """
        if not plate_reads:
            return ""
            
        # Advanced fusion involves character-level edit distance alignment.
        # For this baseline, we use full-string majority voting.
        # Strings are stripped of whitespace for voting.
        clean_reads = [r.replace(" ", "") for r in plate_reads if len(r) > 5]
        
        if not clean_reads:
            return ""
            
        # Count occurrences
        counts = Counter(clean_reads)
        most_common_read = counts.most_common(1)[0][0]
        
        # Apply dictionary corrections to the winning string
        corrected_read = self.correct_format(most_common_read)
        
        return corrected_read
