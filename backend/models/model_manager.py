"""
TrafficVision AI — Model Manager
Unified lifecycle management for all detection models.
"""
import time
from backend.models.vehicle_detector import VehicleDetector
from backend.models.people_detector import PeopleDetector
from backend.models.helmet_detector import HelmetDetector
from backend.models.seatbelt_detector import SeatbeltDetector


class ModelManager:
    """
    Manages loading, health, and access for all detection models.
    Singleton-style usage via FastAPI app state.
    """

    def __init__(self):
        self.vehicle_detector = VehicleDetector()
        self.people_detector = PeopleDetector()
        self.helmet_detector = HelmetDetector()
        self.seatbelt_detector = SeatbeltDetector()
        self._load_times = {}
        self._initialized = False

    def load_all(self):
        """Load all models sequentially."""
        models = [
            ("vehicle", self.vehicle_detector),
            ("people", self.people_detector),
            ("helmet", self.helmet_detector),
            ("seatbelt", self.seatbelt_detector),
        ]

        for name, detector in models:
            start = time.time()
            try:
                detector.load()
                self._load_times[name] = round(time.time() - start, 3)
            except Exception as e:
                print(f"[ModelManager] Error loading {name}: {e}")
                self._load_times[name] = -1

        self._initialized = True
        print(f"[ModelManager] All models loaded. Times: {self._load_times}")

    def health_check(self) -> dict:
        """Return health status for all models."""
        return {
            "initialized": self._initialized,
            "models": {
                "vehicle": self.vehicle_detector.health_check(),
                "people": self.people_detector.health_check(),
                "helmet": self.helmet_detector.health_check(),
                "seatbelt": self.seatbelt_detector.health_check(),
            },
            "load_times": self._load_times,
        }

    @property
    def all_loaded(self) -> bool:
        return (
            self.vehicle_detector.loaded
            and self.people_detector.loaded
            and self.helmet_detector.loaded
            and self.seatbelt_detector.loaded
        )
