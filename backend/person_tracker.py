"""
Person Tracking Module using Centroid Tracking Algorithm
Maintains consistent person IDs across video frames
"""
from scipy.spatial import distance as dist
from collections import OrderedDict
import numpy as np
from typing import List, Tuple, Dict
import logging

logger = logging.getLogger(__name__)


class CentroidTracker:
    """
    Track people across frames using centroid distance matching
    
    Algorithm:
    1. Compute centroid of each detected bounding box
    2. Match new centroids to existing tracked objects
    3. Register new objects or deregister disappeared objects
    """
    
    def __init__(self, max_disappeared=50, max_distance=100):
        """
        Initialize centroid tracker
        
        Args:
            max_disappeared: Maximum frames an object can be missing before deregistering
            max_distance: Maximum distance for matching centroids (pixels)
        """
        self.next_object_id = 0
        self.objects = OrderedDict()  # {object_id: (cx, cy)}
        self.disappeared = OrderedDict()  # {object_id: num_frames_disappeared}
        self.max_disappeared = max_disappeared
        self.max_distance = max_distance
        
        logger.info(f"CentroidTracker initialized with max_disappeared={max_disappeared}, max_distance={max_distance}")
    
    def register(self, centroid: Tuple[float, float]) -> int:
        """
        Register a new object with next available ID
        
        Args:
            centroid: (cx, cy) coordinates
            
        Returns:
            Assigned object ID
        """
        self.objects[self.next_object_id] = centroid
        self.disappeared[self.next_object_id] = 0
        logger.debug(f"Registered new object ID {self.next_object_id} at {centroid}")
        self.next_object_id += 1
        return self.next_object_id - 1
    
    def deregister(self, object_id: int):
        """
        Remove an object from tracking
        
        Args:
            object_id: ID to remove
        """
        logger.debug(f"Deregistered object ID {object_id}")
        del self.objects[object_id]
        del self.disappeared[object_id]
    
    def update(self, detections: List[Tuple[float, float]]) -> Dict[int, Tuple[float, float]]:
        """
        Update tracker with new detections
        
        Args:
            detections: List of (cx, cy) centroids from current frame
            
        Returns:
            OrderedDict mapping object_id to centroid
        """
        # If no detections, increment disappeared counter
        if len(detections) == 0:
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1
                
                # Deregister if object disappeared for too long
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
            
            return self.objects.copy()
        
        # If no existing tracked objects, register all detections as new
        if len(self.objects) == 0:
            for centroid in detections:
                self.register(centroid)
        
        else:
            # Match detections to existing tracked objects
            object_ids = list(self.objects.keys())
            object_centroids = list(self.objects.values())
            
            # Compute distance matrix between existing and new centroids
            D = dist.cdist(np.array(object_centroids), np.array(detections))
            
            # Find minimum distance in each row (existing object -> closest detection)
            rows = D.min(axis=1).argsort()
            
            # Find column index of minimum distance
            cols = D.argmin(axis=1)[rows]
            
            # Track which rows and columns we've already used
            used_rows = set()
            used_cols = set()
            
            # Match existing objects to closest detections
            for (row, col) in zip(rows, cols):
                # Skip if already used
                if row in used_rows or col in used_cols:
                    continue
                
                # Skip if distance too large (likely different person)
                if D[row, col] > self.max_distance:
                    continue
                
                # Update existing object with new centroid
                object_id = object_ids[row]
                self.objects[object_id] = detections[col]
                self.disappeared[object_id] = 0
                
                used_rows.add(row)
                used_cols.add(col)
            
            # Check which rows and columns are unused
            unused_rows = set(range(0, D.shape[0])) - used_rows
            unused_cols = set(range(0, D.shape[1])) - used_cols
            
            # Handle disappeared objects
            if D.shape[0] >= D.shape[1]:
                # More existing objects than detections
                for row in unused_rows:
                    object_id = object_ids[row]
                    self.disappeared[object_id] += 1
                    
                    if self.disappeared[object_id] > self.max_disappeared:
                        self.deregister(object_id)
            
            # Register new objects for unmatched detections
            for col in unused_cols:
                self.register(detections[col])
        
        return self.objects.copy()
    
    def get_object_count(self) -> int:
        """Get number of currently tracked objects"""
        return len(self.objects)
    
    def reset(self):
        """Reset tracker (clear all tracked objects)"""
        self.objects.clear()
        self.disappeared.clear()
        self.next_object_id = 0
        logger.info("Tracker reset")


def test_centroid_tracker():
    """Test centroid tracker with simulated detections"""
    tracker = CentroidTracker(max_disappeared=3)
    
    # Simulate frame-by-frame detections
    frames = [
        [(100, 100), (200, 200)],  # Frame 0: 2 people detected
        [(105, 102), (195, 205)],  # Frame 1: Same 2 people, slightly moved
        [(110, 105)],              # Frame 2: Only 1 person detected
        [(115, 107), (205, 210)],  # Frame 3: Both people back
        [(120, 110), (210, 215)],  # Frame 4: Both people still present
    ]
    
    for frame_idx, detections in enumerate(frames):
        print(f"\n=== Frame {frame_idx} ===")
        print(f"Detections: {detections}")
        
        objects = tracker.update(detections)
        
        print(f"Tracked objects: {len(objects)}")
        for obj_id, centroid in objects.items():
            print(f"  ID {obj_id}: {centroid}")
    
    print(f"\n=== Final State ===")
    print(f"Total objects tracked: {tracker.get_object_count()}")


if __name__ == "__main__":
    test_centroid_tracker()


# Alias for easier imports
PersonTracker = CentroidTracker
