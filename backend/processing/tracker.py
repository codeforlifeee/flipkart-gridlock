"""
TrafficVision AI — Object Tracker
Simple ByteTrack-inspired tracker for vehicle/person ID persistence.
"""
import numpy as np
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional
import time


@dataclass
class TrackedObject:
    """Represents a tracked object across frames."""
    track_id: int
    bbox: list
    class_name: str
    confidence: float
    positions: list = field(default_factory=list)  # History of center positions
    timestamps: list = field(default_factory=list)
    first_seen: float = 0.0
    last_seen: float = 0.0
    is_stationary: bool = False
    velocity: tuple = (0.0, 0.0)
    direction_angle: float = 0.0  # Movement direction in degrees

    @property
    def center(self):
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)

    @property
    def duration(self):
        return self.last_seen - self.first_seen

    def update(self, bbox, confidence):
        now = time.time()
        self.bbox = bbox
        self.confidence = confidence
        self.last_seen = now
        center = self.center
        self.positions.append(center)
        self.timestamps.append(now)

        # Keep last 100 positions
        if len(self.positions) > 100:
            self.positions = self.positions[-100:]
            self.timestamps = self.timestamps[-100:]

        # Calculate velocity and direction
        if len(self.positions) >= 2:
            dx = self.positions[-1][0] - self.positions[-2][0]
            dy = self.positions[-1][1] - self.positions[-2][1]
            dt = self.timestamps[-1] - self.timestamps[-2]
            if dt > 0:
                self.velocity = (dx / dt, dy / dt)
                self.direction_angle = np.degrees(np.arctan2(dy, dx)) % 360

            # Check if stationary (very low movement over time)
            if len(self.positions) >= 10:
                recent = self.positions[-10:]
                max_dist = max(
                    np.sqrt((p[0] - recent[0][0])**2 + (p[1] - recent[0][1])**2)
                    for p in recent
                )
                self.is_stationary = max_dist < 15  # pixels


class SimpleTracker:
    """
    Simple IoU-based tracker (ByteTrack-inspired).
    Maintains object IDs across frames for trajectory analysis.
    """

    def __init__(self, iou_threshold: float = 0.3, max_lost: int = 30):
        self.iou_threshold = iou_threshold
        self.max_lost = max_lost
        self.tracks: dict[int, TrackedObject] = {}
        self.next_id = 1
        self.lost_count: dict[int, int] = defaultdict(int)

    def update(self, detections: list[dict]) -> list[TrackedObject]:
        """
        Update tracker with new detections.

        Args:
            detections: list of dicts with 'bbox', 'confidence', 'class_name'/'vehicle_type'

        Returns:
            List of active TrackedObjects with assigned IDs
        """
        now = time.time()

        if not detections:
            # Increment lost counter for all tracks
            for tid in list(self.tracks.keys()):
                self.lost_count[tid] += 1
                if self.lost_count[tid] > self.max_lost:
                    del self.tracks[tid]
                    del self.lost_count[tid]
            return list(self.tracks.values())

        # Calculate IoU matrix between existing tracks and new detections
        track_ids = list(self.tracks.keys())
        det_bboxes = [d["bbox"] for d in detections]

        if track_ids:
            track_bboxes = [self.tracks[tid].bbox for tid in track_ids]
            iou_matrix = self._compute_iou_matrix(track_bboxes, det_bboxes)

            # Greedy matching
            matched_tracks = set()
            matched_dets = set()

            # Sort by IoU descending
            pairs = []
            for i in range(len(track_ids)):
                for j in range(len(detections)):
                    if iou_matrix[i][j] > self.iou_threshold:
                        pairs.append((iou_matrix[i][j], i, j))
            pairs.sort(reverse=True)

            for iou_val, ti, dj in pairs:
                if ti in matched_tracks or dj in matched_dets:
                    continue
                tid = track_ids[ti]
                det = detections[dj]
                self.tracks[tid].update(det["bbox"], det.get("confidence", 0))
                self.lost_count[tid] = 0
                matched_tracks.add(ti)
                matched_dets.add(dj)

            # Handle lost tracks
            for i, tid in enumerate(track_ids):
                if i not in matched_tracks:
                    self.lost_count[tid] += 1
                    if self.lost_count[tid] > self.max_lost:
                        del self.tracks[tid]
                        del self.lost_count[tid]

            # Create new tracks for unmatched detections
            for j, det in enumerate(detections):
                if j not in matched_dets:
                    self._create_track(det, now)
        else:
            # No existing tracks, create all new
            for det in detections:
                self._create_track(det, now)

        return list(self.tracks.values())

    def _create_track(self, detection: dict, now: float):
        """Create a new tracked object."""
        tid = self.next_id
        self.next_id += 1
        cls = detection.get("vehicle_type", detection.get("canonical_class", detection.get("class_name", "unknown")))
        track = TrackedObject(
            track_id=tid,
            bbox=detection["bbox"],
            class_name=cls,
            confidence=detection.get("confidence", 0),
            positions=[],
            timestamps=[],
            first_seen=now,
            last_seen=now,
        )
        track.update(detection["bbox"], detection.get("confidence", 0))
        self.tracks[tid] = track
        self.lost_count[tid] = 0

    def _compute_iou_matrix(self, bboxes_a, bboxes_b) -> np.ndarray:
        """Compute IoU matrix between two lists of bboxes."""
        n = len(bboxes_a)
        m = len(bboxes_b)
        iou_matrix = np.zeros((n, m))

        for i, a in enumerate(bboxes_a):
            for j, b in enumerate(bboxes_b):
                iou_matrix[i][j] = self._iou(a, b)

        return iou_matrix

    @staticmethod
    def _iou(box_a, box_b) -> float:
        """Calculate IoU between two bboxes [x1, y1, x2, y2]."""
        x1 = max(box_a[0], box_b[0])
        y1 = max(box_a[1], box_b[1])
        x2 = min(box_a[2], box_b[2])
        y2 = min(box_a[3], box_b[3])

        if x1 >= x2 or y1 >= y2:
            return 0.0

        inter = (x2 - x1) * (y2 - y1)
        area_a = (box_a[2] - box_a[0]) * (box_a[3] - box_a[1])
        area_b = (box_b[2] - box_b[0]) * (box_b[3] - box_b[1])
        union = area_a + area_b - inter

        return inter / max(union, 1e-6)

    def get_stationary_vehicles(self, min_duration: float = 120.0) -> list[TrackedObject]:
        """Get vehicles that have been stationary longer than min_duration seconds."""
        return [
            t for t in self.tracks.values()
            if t.is_stationary and t.duration >= min_duration
        ]

    def get_trajectory(self, track_id: int) -> Optional[list]:
        """Get position history for a specific track."""
        track = self.tracks.get(track_id)
        return track.positions if track else None

    def reset(self):
        """Reset all tracks."""
        self.tracks.clear()
        self.lost_count.clear()
        self.next_id = 1
